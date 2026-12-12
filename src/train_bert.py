"""DistilBERT ince ayarı (fine-tuning) — token sınıflandırma.

python src/train_bert.py [--epochs 3] [--model distilbert-base-uncased]
Alt-kelime (WordPiece) hizalama: her kelimenin yalnızca İLK alt-parçası etiketlenir,
diğerleri kayıpta yok sayılır (-100). Tahminde ilk alt-parçanın etiketi kelimeye atanır.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

import torch
from torch.utils.data import DataLoader
from transformers import AutoModelForTokenClassification, AutoTokenizer, get_linear_schedule_with_warmup

sys.path.insert(0, str(Path(__file__).parent))
from common import MODELS, OUTPUTS, device, load_split, seq_metrics, set_seed  # noqa: E402
from lexicon import LABELS, LABEL2ID  # noqa: E402
from noise import ocr_noise  # noqa: E402
from train_bilstm import fix_bio  # noqa: E402

MAX_LEN = 256


def make_collate(tok, augment=False, p_aug=0.35):
    def collate(batch):
        words_list, labels_list = [], []
        for r in batch:
            toks = r["tokens"]
            if augment and random.random() < p_aug:
                toks = ocr_noise(toks, random, p=random.uniform(0.05, 0.25))
            words_list.append(toks)
            labels_list.append(r["labels"])
        enc = tok(words_list, is_split_into_words=True, truncation=True, max_length=MAX_LEN,
                  padding=True, return_tensors="pt")
        Y = torch.full(enc["input_ids"].shape, -100, dtype=torch.long)
        for i, labels in enumerate(labels_list):
            prev = None
            for j, wid in enumerate(enc.word_ids(i)):
                if wid is not None and wid != prev:
                    Y[i, j] = LABEL2ID[labels[wid]]
                prev = wid
        enc["labels"] = Y
        enc["word_ids"] = [enc.word_ids(i) for i in range(len(batch))]
        enc["n_words"] = [len(w) for w in words_list]
        return enc
    return collate


@torch.no_grad()
def predict(model, tok, rows, dev, bs=64):
    model.eval()
    dl = DataLoader(rows, batch_size=bs, collate_fn=make_collate(tok))
    preds, vloss, n = [], 0.0, 0
    for enc in dl:
        word_ids, n_words = enc.pop("word_ids"), enc.pop("n_words")
        out = model(**{k: v.to(dev) for k, v in enc.items()})
        vloss += out.loss.item() * len(n_words)
        n += len(n_words)
        p = out.logits.argmax(-1).cpu()
        for i in range(len(n_words)):
            lab = ["O"] * n_words[i]  # kesilen (truncation) kelimeler O kalır
            prev = None
            for j, wid in enumerate(word_ids[i]):
                if wid is not None and wid != prev:
                    lab[wid] = LABELS[p[i, j]]
                prev = wid
            preds.append(fix_bio(lab))
    return preds, vloss / n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="distilbert-base-uncased")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--bs", type=int, default=16)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--train_limit", type=int, default=0)
    args = ap.parse_args()
    set_seed(42)
    dev = device()
    train, val = load_split("train"), load_split("val")
    if args.train_limit:
        train = train[: args.train_limit]
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForTokenClassification.from_pretrained(
        args.model, num_labels=len(LABELS), id2label=dict(enumerate(LABELS)), label2id=LABEL2ID).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"params={n_params:,} device={dev}")
    dl = DataLoader(train, batch_size=args.bs, shuffle=True, collate_fn=make_collate(tok, augment=True))
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    total = args.epochs * len(dl)
    sched = get_linear_schedule_with_warmup(opt, int(0.06 * total), total)
    out_dir = MODELS / "distilbert"
    hist, steps_log, best, step = [], [], -1, 0
    val_sub = val[:2000]
    for ep in range(1, args.epochs + 1):
        model.train()
        t0, tot, n = time.time(), 0.0, 0
        for enc in dl:
            enc.pop("word_ids"), enc.pop("n_words")
            out = model(**{k: v.to(dev) for k, v in enc.items()})
            opt.zero_grad()
            out.loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            step += 1
            tot += out.loss.item()
            n += 1
            if step % 100 == 0:
                steps_log.append({"step": step, "loss": tot / n})
                print(f"ep{ep} step {step}/{total} loss {tot / n:.4f}", flush=True)
        preds, vloss = predict(model, tok, val_sub, dev)
        m = seq_metrics([r["labels"] for r in val_sub], preds)
        rec = {"epoch": ep, "train_loss": tot / n, "val_loss": vloss, "val_f1": m["f1"],
               "val_precision": m["precision"], "val_recall": m["recall"], "time": time.time() - t0}
        hist.append(rec)
        print(json.dumps(rec), flush=True)
        if m["f1"] > best:
            best = m["f1"]
            model.save_pretrained(out_dir)
            tok.save_pretrained(out_dir)
    OUTPUTS.mkdir(exist_ok=True)
    json.dump({"history": hist, "steps": steps_log, "params": n_params, "args": vars(args)},
              open(OUTPUTS / "history_bert.json", "w"), indent=1)


if __name__ == "__main__":
    main()
