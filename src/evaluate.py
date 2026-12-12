"""Tüm modelleri temiz ve OCR-gürültülü test kümelerinde değerlendirir, grafik üretir.

python src/evaluate.py
Çıktılar: outputs/results.json, outputs/figures/*.png, outputs/error_analysis.md
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import seaborn as sns  # noqa: E402
import torch  # noqa: E402
from sklearn.metrics import confusion_matrix  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from common import DATA, MODELS, OUTPUTS, device, load_split, seq_metrics  # noqa: E402
from lexicon import ENTITY_TYPES, EU14, LABELS, DictionaryTagger  # noqa: E402
from predictor import resolve, spans_from_bio  # noqa: E402

FIG = OUTPUTS / "figures"
TYPES_TR = {"ALLERGEN": "Alerjen", "RISKY_ADD": "Riskli katkı", "ADDITIVE": "Katkı", "COSMETIC": "Kozmetik"}


def run_dict(rows):
    tg = DictionaryTagger()
    return [tg.tag(r["tokens"])[0] for r in rows]


def run_crf(rows):
    import pickle
    from train_crf import featurize
    crf = pickle.load(open(MODELS / "crf" / "crf.pkl", "rb"))
    return crf.predict([featurize(r["tokens"]) for r in rows])


def run_bilstm(rows):
    from models import BiLSTMAttnTagger
    from train_bilstm import Vocab, predict
    p = MODELS / "bilstm"
    cfg = json.load(open(p / "config.json"))
    vocab = Vocab.load(p / "vocab.json")
    dev = device()
    m = BiLSTMAttnTagger(cfg["n_words"], cfg["n_chars"], cfg["n_labels"]).to(dev)
    m.load_state_dict(torch.load(p / "model.pt", map_location=dev))
    return predict(m, rows, vocab, dev)


def run_bert(rows):
    from transformers import AutoModelForTokenClassification, AutoTokenizer
    from train_bert import predict
    p = MODELS / "distilbert"
    dev = device()
    tok = AutoTokenizer.from_pretrained(p)
    m = AutoModelForTokenClassification.from_pretrained(p).to(dev)
    # Kayan pencere: 256 alt-kelime sınırını aşan uzun listeler kesilmesin diye her ürün
    # 100 kelimelik parçalara bölünür, tahminler birleştirilir (demo ile aynı çıkarım).
    W = 100
    chunks, owner = [], []
    for i, r in enumerate(rows):
        for s in range(0, len(r["tokens"]), W):
            chunks.append({"tokens": r["tokens"][s:s + W], "labels": r["labels"][s:s + W]})
            owner.append(i)
    preds = predict(m, tok, chunks, dev)[0]
    out = [[] for _ in rows]
    for i, p_ in zip(owner, preds):
        out[i] += p_
    from train_bilstm import fix_bio
    return [fix_bio(x) for x in out]


def product_allergens(tokens, labels):
    groups = set()
    for sp in spans_from_bio(tokens, labels):
        if sp["type"] == "ALLERGEN":
            _, meta, _ = resolve(" ".join(tokens[sp["start"]:sp["end"]]), "ALLERGEN")
            if meta.get("allergen"):
                groups.add(meta["allergen"])
    return groups


def product_level(rows, preds):
    """OFF topluluğunun ürün-seviyesi alerjen etiketleri (bağımsız referans) ile karşılaştırma."""
    tp = fp = fn = 0
    n = 0
    for r, p in zip(rows, preds):
        gold = {a for a in r.get("off_allergens", []) if a in EU14}
        if r["domain"] != "food" or not r.get("off_allergens"):
            continue
        n += 1
        pred = product_allergens(r["tokens"], p)
        tp += len(gold & pred)
        fp += len(pred - gold)
        fn += len(gold - pred)
    P = tp / max(tp + fp, 1)
    R = tp / max(tp + fn, 1)
    return {"n_products": n, "precision": P, "recall": R, "f1": 2 * P * R / max(P + R, 1e-9)}


def plot_history():
    FIG.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(16, 4))
    h = json.load(open(OUTPUTS / "history_bilstm.json"))
    ep = [x["epoch"] for x in h]
    axes[0].plot(ep, [x["train_loss"] for x in h], "-o", color="#2a6f97", label="train")
    axes[0].plot(ep, [x["val_loss"] for x in h], "--s", color="#c44536", label="val")
    axes[0].set(title="Bi-LSTM+Attn — kayıp (cross-entropy)", xlabel="Epoch", ylabel="Loss", yscale="log")
    axes[1].plot(ep, [x["val_f1"] for x in h], "-o", color="#2a6f97", label="Bi-LSTM+Attn")
    axes[1].set(title="Doğrulama entity-F1", xlabel="Epoch", ylabel="F1")
    p = OUTPUTS / "history_bert.json"
    if p.exists():
        b = json.load(open(p))
        hist = b.get("history") or []
        if hist:
            axes[1].plot([x["epoch"] for x in hist], [x["val_f1"] for x in hist], "-o", color="#c44536",
                         label="DistilBERT")
        steps = b.get("steps", [])
        # log her epoch başında sıfırlanan kümülatif ortalamadır → epoch sınırları işaretlenir
        axes[2].plot([x["step"] for x in steps], [x["loss"] for x in steps], color="#c44536")
        n_ep = b.get("args", {}).get("epochs") or b.get("epochs")
        if isinstance(n_ep, int) and steps:
            per = steps[-1]["step"] / n_ep
            for k in range(1, n_ep):
                axes[2].axvline(k * per, color="gray", ls=":", lw=1)
        axes[2].set(title="DistilBERT — eğitim kaybı (epoch içi ortalama)", xlabel="Adım",
                    ylabel="Loss", yscale="log")
    for a in axes:
        a.grid(alpha=.3)
    axes[0].legend()
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(FIG / "training_curves.png", dpi=160)
    plt.close()


def plot_data_stats():
    st = json.load(open(DATA / "stats.json"))
    fig, axes = plt.subplots(1, 3, figsize=(14, 3.8))
    ent = st["train"]["entities"]
    axes[0].bar([TYPES_TR[k] for k in ENTITY_TYPES], [ent.get(k, 0) for k in ENTITY_TYPES],
                color=["#e09f3e", "#c44536", "#2a6f97", "#7b2cbf"])
    axes[0].set_title("Eğitim kümesi varlık dağılımı")
    lt = st["train"]["label_tokens"]
    o, ent_tok = lt["O"], sum(v for k, v in lt.items() if k != "O")
    axes[1].pie([o, ent_tok], labels=[f"O ({o:,})", f"Varlık ({ent_tok:,})"], autopct="%1.1f%%",
                colors=["#cccccc", "#2a6f97"])
    axes[1].set_title("Token sınıf dengesizliği")
    axes[2].hist(np.clip(st["len_hist"], 0, 200), bins=40, color="#2a6f97")
    axes[2].set(title="İçerik listesi uzunluğu (token)", xlabel="token", ylabel="ürün")
    plt.tight_layout()
    plt.savefig(FIG / "data_stats.png", dpi=160)
    plt.close()


def plot_comparison(results):
    models = list(results)
    x = np.arange(len(models))
    fig, ax = plt.subplots(figsize=(9, 4))
    w = 0.38
    clean = [results[m]["test"]["f1"] for m in models]
    noisy = [results[m]["test_ocr"]["f1"] for m in models]
    b1 = ax.bar(x - w / 2, clean, w, label="Temiz test", color="#2a6f97")
    b2 = ax.bar(x + w / 2, noisy, w, label="OCR-gürültülü test", color="#e09f3e")
    ax.bar_label(b1, fmt="%.3f", fontsize=8)
    ax.bar_label(b2, fmt="%.3f", fontsize=8)
    ax.set_xticks(x, models)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Entity-level F1")
    ax.set_title("Model karşılaştırması")
    ax.legend(loc="lower left")
    plt.tight_layout()
    plt.savefig(FIG / "model_comparison.png", dpi=160)
    plt.close()

    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    for ax, split in zip(axes, ["test", "test_ocr"]):
        for i, m in enumerate(models):
            rep = results[m][split]["report"]
            vals = [rep[t]["f1-score"] for t in ENTITY_TYPES]
            wd = 0.8 / len(models)
            ax.bar(np.arange(4) + (i - (len(models) - 1) / 2) * wd, vals, wd, label=m)
        ax.set_xticks(range(4), [TYPES_TR[t] for t in ENTITY_TYPES])
        ax.set_title("Temiz test" if split == "test" else "OCR-gürültülü test")
        ax.set_ylim(0, 1.05)
        ax.grid(axis="y", alpha=.3)
    axes[0].set_ylabel("F1")
    axes[0].legend()
    plt.tight_layout()
    plt.savefig(FIG / "per_type_f1.png", dpi=160)
    plt.close()


def plot_confusion(y_true, y_pred, name):
    t = [l[2:] if l != "O" else "O" for s in y_true for l in s]
    p = [l[2:] if l != "O" else "O" for s in y_pred for l in s]
    labs = ["O"] + ENTITY_TYPES
    cm = confusion_matrix(t, p, labels=labs, normalize="true")
    plt.figure(figsize=(5.5, 4.5))
    sns.heatmap(cm, annot=True, fmt=".3f", cmap="Blues", xticklabels=["O"] + [TYPES_TR[x] for x in ENTITY_TYPES],
                yticklabels=["O"] + [TYPES_TR[x] for x in ENTITY_TYPES])
    plt.xlabel("Tahmin")
    plt.ylabel("Gerçek")
    plt.title(f"Token karışıklık matrisi — {name}")
    plt.tight_layout()
    plt.savefig(FIG / f"confusion_{name.replace(' ', '_').replace('+', '')}.png", dpi=160)
    plt.close()


def error_analysis(rows, preds, name, k=25):
    lines = [f"## {name}\n"]
    cnt = Counter()
    shown = 0
    for r, p in zip(rows, preds):
        g = {(s["start"], s["end"], s["type"]) for s in spans_from_bio(r["tokens"], r["labels"])}
        q = {(s["start"], s["end"], s["type"]) for s in spans_from_bio(r["tokens"], p)}
        for s in g - q:
            kind = "kaçırılan (FN)" if not any(a < s[1] and s[0] < b for a, b, _ in q) else "sınır/tip hatası"
            cnt[kind] += 1
            if shown < k:
                pred_lab = [x for x in p[s[0]:s[1]]]
                lines.append(f"- {kind}: `{' '.join(r['tokens'][s[0]:s[1]])}` gerçek={s[2]} tahmin={pred_lab}")
                shown += 1
        for s in q - g:
            if not any(a < s[1] and s[0] < b for a, b, _ in g):
                cnt["yanlış alarm (FP)"] += 1
                if shown < k:
                    lines.append(f"- yanlış alarm (FP): `{' '.join(r['tokens'][s[0]:s[1]])}` tahmin={s[2]}")
                    shown += 1
    lines.insert(1, f"Hata türü sayıları: {dict(cnt)}\n")
    return "\n".join(lines) + "\n"


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    plot_data_stats()
    plot_history()
    runners = {"Sözlük (baseline)": run_dict, "CRF": run_crf, "Bi-LSTM+Attn": run_bilstm, "DistilBERT": run_bert}
    if not (MODELS / "distilbert" / "config.json").exists():
        runners.pop("DistilBERT")
    results, err_md = {}, ["# Hata Analizi\n"]
    for name, fn in runners.items():
        results[name] = {}
        for split in ["test", "test_ocr"]:
            rows = load_split(split)
            t0 = time.time()
            preds = fn(rows)
            dt = time.time() - t0
            m = seq_metrics([r["labels"] for r in rows], preds)
            m["product_level_allergen"] = product_level(rows, preds)
            m["ms_per_product"] = 1000 * dt / len(rows)
            results[name][split] = m
            print(f"{name:20s} {split:9s} P={m['precision']:.4f} R={m['recall']:.4f} F1={m['f1']:.4f} "
                  f"prodAllergenF1={m['product_level_allergen']['f1']:.4f} ({m['ms_per_product']:.1f} ms/ürün)")
            if name not in ("Sözlük (baseline)", "CRF"):
                plot_confusion([r["labels"] for r in rows], preds, f"{name} {split}")
            err_md.append(error_analysis(rows, preds, f"{name} — {split}"))
    json.dump(results, open(OUTPUTS / "results.json", "w"), indent=1, ensure_ascii=False, default=float)
    (OUTPUTS / "error_analysis.md").write_text("\n".join(err_md))
    plot_comparison(results)


if __name__ == "__main__":
    main()
