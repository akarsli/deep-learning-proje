"""Klasik makine öğrenmesi karşılaştırma modeli: Linear-chain CRF (el yapımı özniteliklerle).

python src/train_crf.py
"""
from __future__ import annotations

import json
import pickle
import random
import sys
import time
from pathlib import Path

import sklearn_crfsuite

sys.path.insert(0, str(Path(__file__).parent))
from common import MODELS, load_split, seq_metrics  # noqa: E402
from noise import ocr_noise  # noqa: E402


def word_feats(toks, i):
    w = toks[i]
    lw = w.lower()
    f = {"bias": 1.0, "w": lw, "suf3": lw[-3:], "suf4": lw[-4:], "pre3": lw[:3],
         "isupper": w.isupper(), "istitle": w.istitle(), "isdigit": w.isdigit(),
         "len": min(len(w), 15), "is_e_code": lw.startswith("e") and lw[1:].isdigit()}
    for off in (-2, -1, 1, 2):
        j = i + off
        if 0 <= j < len(toks):
            f[f"{off}:w"] = toks[j].lower()
            f[f"{off}:suf3"] = toks[j].lower()[-3:]
        else:
            f[f"{off}:w"] = "<pad>"
    return f


def featurize(toks):
    return [word_feats(toks, i) for i in range(len(toks))]


def main(n_train=12000):
    random.seed(42)
    train = load_split("train")[:n_train]
    X, Y = [], []
    for r in train:
        toks = r["tokens"]
        if random.random() < 0.35:  # diğer modellerle aynı OCR veri artırma
            toks = ocr_noise(toks, random, p=random.uniform(0.05, 0.25))
        X.append(featurize(toks))
        Y.append(r["labels"])
    crf = sklearn_crfsuite.CRF(algorithm="lbfgs", c1=0.05, c2=0.05, max_iterations=150,
                               all_possible_transitions=True)
    t0 = time.time()
    crf.fit(X, Y)
    print(f"CRF eğitim süresi {time.time() - t0:.0f}s")
    val = load_split("val")[:2000]
    pred = crf.predict([featurize(r["tokens"]) for r in val])
    m = seq_metrics([r["labels"] for r in val], pred)
    print(f"val F1={m['f1']:.4f}")
    (MODELS / "crf").mkdir(parents=True, exist_ok=True)
    pickle.dump(crf, open(MODELS / "crf" / "crf.pkl", "wb"))
    json.dump({"n_train": n_train, "val_f1": m["f1"], "train_time_s": time.time() - t0},
              open(MODELS / "crf" / "info.json", "w"))


if __name__ == "__main__":
    main()
