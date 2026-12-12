"""Bi-LSTM + Self-Attention token sınıflandırıcı eğitimi.

python src/train_bilstm.py [--epochs 12]
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader

sys.path.insert(0, str(Path(__file__).parent))
from common import MODELS, OUTPUTS, device, load_split, seq_metrics, set_seed  # noqa: E402
from lexicon import LABELS, LABEL2ID  # noqa: E402
from models import PAD, UNK, BiLSTMAttnTagger  # noqa: E402
from noise import ocr_noise  # noqa: E402

MAX_CHARS = 20


class Vocab:
    def __init__(self, words, chars):
        self.w2i = {"<pad>": PAD, "<unk>": UNK, **{w: i + 2 for i, w in enumerate(words)}}
        self.c2i = {"<pad>": 0, "<unk>": 1, **{c: i + 2 for i, c in enumerate(chars)}}

    @classmethod
    def build(cls, rows, min_freq=2):
        wc = Counter(t.lower() for r in rows for t in r["tokens"])
        cc = Counter(c for w in wc for c in w)
        cc.update("0123456789")
        return cls([w for w, n in wc.items() if n >= min_freq], [c for c, n in cc.items() if n >= 5])

    def encode(self, tokens):
        w = [self.w2i.get(t.lower(), UNK) for t in tokens]
        c = [[self.c2i.get(ch, 1) for ch in t[:MAX_CHARS]] for t in tokens]  # büyük/küçük harf korunur
        return w, c

    def save(self, path):
        json.dump({"w2i": self.w2i, "c2i": self.c2i}, open(path, "w"))

    @classmethod
    def load(cls, path):
        d = json.load(open(path))
        v = cls([], [])
        v.w2i, v.c2i = d["w2i"], d["c2i"]
        return v


def bucket_batches(rows, bs, seed):
    """Benzer uzunluktaki örnekleri aynı batch'e koy (padding azaltma → ~2-3x hız)."""
    rng = random.Random(seed)
    idx = list(range(len(rows)))
    rng.shuffle(idx)
    batches = []
    for k in range(0, len(idx), bs * 50):
        chunk = sorted(idx[k:k + bs * 50], key=lambda i: len(rows[i]["tokens"]))
        batches += [[rows[i] for i in chunk[j:j + bs]] for j in range(0, len(chunk), bs)]
    rng.shuffle(batches)
    return batches


def make_collate(vocab, augment=False, p_aug=0.35, word_drop=0.05):
    def collate(batch):
        encoded = []
        for r in batch:
            toks = r["tokens"]
            if augment and random.random() < p_aug:
                toks = ocr_noise(toks, random, p=random.uniform(0.05, 0.25))
            w, c = vocab.encode(toks)
            if augment:  # kelime düşürme: modeli karakter bilgisine de güvenmeye zorlar
                w = [UNK if random.random() < word_drop else x for x in w]
            encoded.append((w, c, [LABEL2ID[l] for l in r["labels"]]))
        T = max(len(e[0]) for e in encoded)
        B = len(batch)
        W = torch.zeros(B, T, dtype=torch.long)
        C = torch.zeros(B, T, MAX_CHARS, dtype=torch.long)
        Y = torch.full((B, T), -100, dtype=torch.long)
        M = torch.zeros(B, T, dtype=torch.bool)
        for i, (w, c, y) in enumerate(encoded):
            n = len(w)
            W[i, :n] = torch.tensor(w)
            Y[i, :n] = torch.tensor(y)
            M[i, :n] = True
            for j, cc in enumerate(c):
                C[i, j, :len(cc)] = torch.tensor(cc)
        return W, C, M, Y
    return collate


@torch.no_grad()
def predict(model, rows, vocab, dev, bs=128):
    model.eval()
    order = sorted(range(len(rows)), key=lambda i: len(rows[i]["tokens"]))
    collate = make_collate(vocab)
    preds = [None] * len(rows)
    for k in range(0, len(order), bs):
        ids = order[k:k + bs]
        W, C, M, _ = collate([rows[i] for i in ids])
        p = model(W.to(dev), C.to(dev), M.to(dev)).argmax(-1).cpu()
        for j, i in enumerate(ids):
            preds[i] = fix_bio([LABELS[x] for x in p[j, : M[j].sum()].tolist()])
    return preds


def fix_bio(labels):
    """Geçersiz I- etiketlerini B- olarak düzelt (I-X öncesi O veya farklı tip)."""
    out, prev = [], "O"
    for l in labels:
        if l.startswith("I-") and prev[2:] != l[2:]:
            l = "B-" + l[2:]
        out.append(l)
        prev = l
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--bs", type=int, default=64)
    ap.add_argument("--lr", type=float, default=2e-3)
    args = ap.parse_args()
    set_seed(42)
    dev = device()
    train, val = load_split("train"), load_split("val")
    vocab = Vocab.build(train)
    print(f"vocab={len(vocab.w2i)} chars={len(vocab.c2i)} device={dev}")

    model = BiLSTMAttnTagger(len(vocab.w2i), len(vocab.c2i), len(LABELS)).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"params={n_params:,}")
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    steps = sum(len(bucket_batches(train, args.bs, e)) for e in range(1, args.epochs + 1))
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=args.lr, total_steps=steps, pct_start=0.1)
    loss_fn = nn.CrossEntropyLoss(ignore_index=-100)
    collate_aug = make_collate(vocab, augment=True)
    val_dl = [make_collate(vocab)(b) for b in bucket_batches(val, 128, 0)]

    out_dir = MODELS / "bilstm"
    out_dir.mkdir(parents=True, exist_ok=True)
    vocab.save(out_dir / "vocab.json")
    hist, best = [], -1
    for ep in range(1, args.epochs + 1):
        model.train()
        t0, tot, n = time.time(), 0.0, 0
        for batch in bucket_batches(train, args.bs, ep):
            W, C, M, Y = collate_aug(batch)
            W, C, M, Y = W.to(dev), C.to(dev), M.to(dev), Y.to(dev)
            logits = model(W, C, M)
            loss = loss_fn(logits.reshape(-1, logits.size(-1)), Y.reshape(-1))
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            sched.step()
            tot += loss.item() * len(W)
            n += len(W)
        # doğrulama kaybı + F1
        model.eval()
        vtot, vn = 0.0, 0
        with torch.no_grad():
            for W, C, M, Y in val_dl:
                W, C, M, Y = W.to(dev), C.to(dev), M.to(dev), Y.to(dev)
                logits = model(W, C, M)
                vtot += loss_fn(logits.reshape(-1, logits.size(-1)), Y.reshape(-1)).item() * len(W)
                vn += len(W)
        preds = predict(model, val, vocab, dev)
        m = seq_metrics([r["labels"] for r in val], preds)
        rec = {"epoch": ep, "train_loss": tot / n, "val_loss": vtot / vn, "val_f1": m["f1"],
               "val_precision": m["precision"], "val_recall": m["recall"], "time": time.time() - t0}
        hist.append(rec)
        print(json.dumps(rec))
        if m["f1"] > best:
            best = m["f1"]
            torch.save(model.state_dict(), out_dir / "model.pt")
    cfg = {"n_words": len(vocab.w2i), "n_chars": len(vocab.c2i), "n_labels": len(LABELS),
           "params": n_params, "best_val_f1": best, **vars(args)}
    json.dump(cfg, open(out_dir / "config.json", "w"), indent=1)
    OUTPUTS.mkdir(exist_ok=True)
    json.dump(hist, open(OUTPUTS / "history_bilstm.json", "w"), indent=1)


if __name__ == "__main__":
    main()
