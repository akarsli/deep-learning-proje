"""Uçtan uca çıkarım: ham metin → riskli bileşen span'leri + özet.

Model span'i bulur; span'in "kimliği" (hangi alerjen grubu, hangi E-kodu)
sözlükte tam eşleşme yoksa (ör. OCR hatası "SODIUM LURETH SUFATE") en yakın
sözlük girdisine bulanık (fuzzy) eşleme ile atanır.
"""
from __future__ import annotations

import difflib
import json
import sys
from functools import lru_cache
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).parent))
from common import MODELS, device  # noqa: E402
from lexicon import EU14, LABELS, DictionaryTagger, build_lexicon, norm_tokens, tokenize  # noqa: E402

TYPE_TR = {"ALLERGEN": "Alerjen", "RISKY_ADD": "Riskli katkı maddesi",
           "ADDITIVE": "Katkı maddesi", "COSMETIC": "Kozmetik hassasiyet / tahriş"}


@lru_cache(maxsize=1)
def lexicon_index():
    lex = build_lexicon()
    by_type = {}
    for k, (t, meta) in lex.items():
        if t != "NONE":
            by_type.setdefault(t, {})[" ".join(k)] = meta
    return lex, by_type


def resolve(span_text: str, etype: str):
    """Span'i sözlükteki girdiye eşle (tam → bulanık)."""
    lex, by_type = lexicon_index()
    key = norm_tokens(span_text)
    if key in lex and lex[key][0] == etype:
        return " ".join(key), lex[key][1], 1.0
    cands = by_type.get(etype, {})
    q = " ".join(key)
    best = difflib.get_close_matches(q, list(cands), n=1, cutoff=0.75)
    if best:
        return best[0], cands[best[0]], difflib.SequenceMatcher(None, q, best[0]).ratio()
    # Alerjen: span içindeki bilinen kelimelerden grup bul ("organic whole wheat")
    if etype == "ALLERGEN":
        for w in key:
            if (w,) in lex and lex[(w,)][0] == "ALLERGEN":
                return w, lex[(w,)][1], 0.7
    return q, {}, 0.0


def spans_from_bio(tokens, labels):
    spans, cur = [], None
    for i, l in enumerate(labels):
        if l.startswith("B-") or (l.startswith("I-") and (cur is None or cur["type"] != l[2:])):
            if cur:
                spans.append(cur)
            cur = {"type": l[2:], "start": i, "end": i + 1}
        elif l.startswith("I-"):
            cur["end"] = i + 1
        else:
            if cur:
                spans.append(cur)
            cur = None
    if cur:
        spans.append(cur)
    return spans


class BiLSTMPredictor:
    name = "Bi-LSTM + Attention"

    def __init__(self, path=MODELS / "bilstm"):
        from models import BiLSTMAttnTagger
        from train_bilstm import Vocab
        cfg = json.load(open(path / "config.json"))
        self.vocab = Vocab.load(path / "vocab.json")
        self.model = BiLSTMAttnTagger(cfg["n_words"], cfg["n_chars"], cfg["n_labels"])
        self.model.load_state_dict(torch.load(path / "model.pt", map_location="cpu"))
        self.model.eval()

    @torch.no_grad()
    def __call__(self, tokens):
        from train_bilstm import MAX_CHARS, fix_bio
        w, c = self.vocab.encode(tokens)
        W = torch.tensor([w])
        C = torch.zeros(1, len(w), MAX_CHARS, dtype=torch.long)
        for j, cc in enumerate(c):
            C[0, j, :len(cc)] = torch.tensor(cc)
        M = torch.ones(1, len(w), dtype=torch.bool)
        logits, attn = self.model(W, C, M, return_attn=True)
        probs = logits.softmax(-1)[0]
        labels = fix_bio([LABELS[k] for k in probs.argmax(-1).tolist()])
        conf = probs.max(-1).values.tolist()
        # Her token'ın aldığı toplam dikkat (sütun toplamı) → önem skoru
        importance = attn[0].sum(0)
        importance = (importance / importance.max()).tolist()
        return labels, conf, importance


class BertPredictor:
    name = "DistilBERT (fine-tuned)"

    def __init__(self, path=MODELS / "distilbert"):
        from transformers import AutoModelForTokenClassification, AutoTokenizer
        self.tok = AutoTokenizer.from_pretrained(path)
        self.model = AutoModelForTokenClassification.from_pretrained(path).eval()

    @torch.no_grad()
    def __call__(self, tokens):
        from train_bilstm import fix_bio
        labels, conf = ["O"] * len(tokens), [1.0] * len(tokens)
        # 256 alt-kelimeyi aşan metinler için kelime pencereleri
        step = 120
        for s in range(0, max(len(tokens), 1), step):
            chunk = tokens[s:s + step]
            if not chunk:
                break
            enc = self.tok(chunk, is_split_into_words=True, truncation=True, max_length=512,
                           return_tensors="pt")
            probs = self.model(**enc).logits.softmax(-1)[0]
            prev = None
            for j, wid in enumerate(enc.word_ids(0)):
                if wid is not None and wid != prev:
                    k = int(probs[j].argmax())
                    labels[s + wid], conf[s + wid] = LABELS[k], float(probs[j, k])
                prev = wid
        return fix_bio(labels), conf, None


class DictPredictor:
    name = "Sözlük (kural tabanlı)"

    def __init__(self):
        self.tagger = DictionaryTagger(lexicon_index()[0])

    def __call__(self, tokens):
        labels, _ = self.tagger.tag(tokens)
        return labels, [1.0] * len(tokens), None


def analyze(text: str, predictor):
    toks = tokenize(text)
    words = [t for t, _, _ in toks]
    labels, conf, importance = predictor(words) if words else ([], [], None)
    findings = []
    for sp in spans_from_bio(words, labels):
        a, b = toks[sp["start"]][1], toks[sp["end"] - 1][2]
        surface = text[a:b]
        matched, meta, sim = resolve(surface, sp["type"])
        findings.append({
            "type": sp["type"], "text": surface, "char_start": a, "char_end": b,
            "matched": matched, "meta": meta, "match_score": round(sim, 2),
            "confidence": round(sum(conf[sp["start"]:sp["end"]]) / (sp["end"] - sp["start"]), 3),
        })
    return {"tokens": toks, "labels": labels, "confidence": conf,
            "importance": importance, "findings": findings, "summary": summarize(findings)}


def summarize(findings):
    allergens = {}
    for f in findings:
        if f["type"] == "ALLERGEN":
            g = f["meta"].get("allergen")
            key = EU14.get(g, "belirsiz") if g else "belirsiz"
            allergens.setdefault(key, []).append(f["text"])
    risky = [f for f in findings if f["type"] == "RISKY_ADD"]
    adds = [f for f in findings if f["type"] == "ADDITIVE"]
    cosm = [f for f in findings if f["type"] == "COSMETIC"]
    score = min(100, 20 * len({f["matched"] for f in risky}) + 12 * len({f["matched"] for f in cosm})
                + 3 * len({f["matched"] for f in adds}))
    level = "Düşük" if score < 25 else "Orta" if score < 60 else "Yüksek"
    return {"allergens": allergens, "risky_additives": sorted({f["text"] for f in risky}),
            "additives": sorted({f["text"] for f in adds}),
            "cosmetic_concerns": sorted({f["text"] for f in cosm}),
            "risk_score": score, "risk_level": level}
