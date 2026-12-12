"""Ham Open Food Facts / Open Beauty Facts verisini temizler, zayıf etiketler,
train/val/test olarak ayırır ve OCR-gürültülü test kümesi üretir.

Çalıştırma:  python src/prepare_data.py
Çıktı:       data/processed/{train,val,test,test_ocr}.jsonl, data/processed/stats.json
"""
from __future__ import annotations

import csv
import html
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from lexicon import DictionaryTagger, tokenize  # noqa: E402
from noise import ocr_noise  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
SEED = 42
N_FOOD, N_COSM = 30000, 12000
MAX_TOKENS = 200

csv.field_size_limit(10**9)


def clean(text: str) -> str:
    text = html.unescape(str(text))
    text = re.sub(r"<[^>]+>", " ", text)          # HTML etiketleri
    text = re.sub(r"_+", "", text)                  # OFF alerjen vurgusu: _milk_
    text = re.sub(r"^\s*ingredients?\s*[:\-]\s*", "", text, flags=re.I)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_english_like(text: str) -> bool:
    if not text:
        return False
    ascii_ratio = sum(c.isascii() for c in text) / len(text)
    letters = re.findall(r"[a-zA-Z]+", text.lower())
    common = {"and", "water", "sugar", "salt", "oil", "acid", "extract", "flour",
              "natural", "sodium", "glycerin", "aqua", "contains", "of", "less", "than"}
    return ascii_ratio > 0.97 and len(letters) >= 3 and any(w in common for w in letters)


def load_food():
    df = pd.read_csv(RAW / "off_food_en.tsv", sep="\t", dtype=str, quoting=csv.QUOTE_NONE,
                     on_bad_lines="skip").fillna("")
    df["text"] = df["ingredients_text"].map(clean)
    df = df[df["text"].map(is_english_like)]
    df = df[df["text"].str.len().between(25, 1500)]
    df = df.drop_duplicates("text")
    df = df.sample(n=min(N_FOOD, len(df)), random_state=SEED)
    return [{"id": r.code, "domain": "food", "text": r.text,
             "off_allergens": [a for a in r.allergens.split(",") if a]}
            for r in df.itertuples()]


def load_cosmetics():
    path = RAW / "obf_full.tsv"
    if not path.exists():  # repoda GitHub boyut sınırı nedeniyle .gz olarak tutulur
        path = RAW / "obf_full.tsv.gz"
    df = pd.read_csv(path, sep="\t", dtype=str, quoting=csv.QUOTE_NONE,
                     on_bad_lines="skip", usecols=["code", "ingredients_text"]).fillna("")
    df["text"] = df["ingredients_text"].map(clean)
    df = df[df["text"].map(is_english_like)]
    df = df[df["text"].str.len().between(25, 2000)]
    df = df.drop_duplicates("text")
    df = df.sample(n=min(N_COSM, len(df)), random_state=SEED)
    return [{"id": r.code, "domain": "cosmetic", "text": r.text, "off_allergens": []}
            for r in df.itertuples()]


def label(records, tagger):
    out = []
    for r in records:
        toks = tokenize(r["text"])[:MAX_TOKENS]
        words = [t for t, _, _ in toks]
        labels, _ = tagger.tag(words)
        r = dict(r, tokens=words, labels=labels)
        out.append(r)
    return out


def main():
    random.seed(SEED)
    OUT.mkdir(parents=True, exist_ok=True)
    tagger = DictionaryTagger()
    food, cosm = load_food(), load_cosmetics()
    print(f"food={len(food)} cosmetic={len(cosm)}")
    data = label(food, tagger) + label(cosm, tagger)
    random.shuffle(data)

    # Domain-stratified 80/10/10 ayrımı
    splits = {"train": [], "val": [], "test": []}
    for dom in ("food", "cosmetic"):
        d = [x for x in data if x["domain"] == dom]
        n = len(d)
        splits["train"] += d[: int(.8 * n)]
        splits["val"] += d[int(.8 * n): int(.9 * n)]
        splits["test"] += d[int(.9 * n):]

    # OCR gürültülü test kümesi: aynı etiketler, bozulmuş yüzey formu
    rng = random.Random(SEED)
    splits["test_ocr"] = [dict(x, tokens=ocr_noise(x["tokens"], rng, p=0.15)) for x in splits["test"]]

    stats = {}
    for name, rows in splits.items():
        random.shuffle(rows)
        with open(OUT / f"{name}.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        ent = Counter(l[2:] for r in rows for l in r["labels"] if l.startswith("B-"))
        stats[name] = {"n": len(rows), "domain": dict(Counter(r["domain"] for r in rows)),
                       "tokens": sum(len(r["tokens"]) for r in rows),
                       "entities": dict(ent),
                       "label_tokens": dict(Counter(l for r in rows for l in r["labels"]))}
    stats["avg_len"] = sum(len(r["tokens"]) for r in data) / len(data)
    stats["len_hist"] = [len(r["tokens"]) for r in data]
    (OUT / "stats.json").write_text(json.dumps(stats))
    print(json.dumps({k: v for k, v in stats.items() if k != "len_hist"}, indent=1))


if __name__ == "__main__":
    main()
