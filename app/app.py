"""Canlı demo — Gradio arayüzü.

python app/app.py   →  http://127.0.0.1:7860
İçerik metni yapıştırın veya ambalaj fotoğrafı yükleyin (EasyOCR ile okunur).
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import gradio as gr
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lexicon import EU14  # noqa: E402
from predictor import TYPE_TR, BertPredictor, BiLSTMPredictor, DictPredictor, analyze  # noqa: E402

MODEL_CHOICES = {
    "DistilBERT (fine-tuned)": BertPredictor,
    "Bi-LSTM + Attention": BiLSTMPredictor,
    "Sözlük (kural tabanlı baseline)": DictPredictor,
}
COLORS = {"Alerjen": "#f4a261", "Riskli katkı maddesi": "#e63946",
          "Katkı maddesi": "#8ecae6", "Kozmetik hassasiyet / tahriş": "#b388eb"}

EXAMPLES = [
    ["Enriched wheat flour (wheat flour, niacin, iron), sugar, palm oil, cocoa butter, whole milk powder, "
     "hazelnuts, soy lecithin, salt, sodium bicarbonate, artificial flavor, Red 40, Yellow 5, BHT."],
    ["Pork, water, salt, dextrose, sodium phosphate, sodium erythorbate, sodium nitrite, natural flavorings, "
     "mustard, celery powder."],
    ["Aqua, Sodium Laureth Sulfate, Cocamidopropyl Betaine, Glycerin, Parfum, Sodium Chloride, Citric Acid, "
     "Methylisothiazolinone, Methylchloroisothiazolinone, Limonene, Linalool, Coumarin, CI 42090."],
    ["Coconut milk, water, cane sugar, tapioca starch, guar gum, coconut cream, sea salt."],
    ["WHEAT FL0UR, SUGAR, VEGETABLE OIL (SOYBEAN, PALM), SKIM MlLK, EGG YOLKS, SODlUM BENZ0ATE, "
     "M0NOSODIUM GLUTAMATE, ASPARTAME, PEANTS."],  # OCR hatalı örnek
]


@lru_cache(maxsize=3)
def get_model(name):
    return MODEL_CHOICES[name]()


@lru_cache(maxsize=1)
def get_ocr():
    import easyocr
    return easyocr.Reader(["en"], gpu=False, verbose=False)


def ocr_image(img):
    if img is None:
        return gr.update()
    res = get_ocr().readtext(np.array(img), detail=0, paragraph=True)
    return " ".join(res)


def render_summary(s, user_allergens, model_name):
    lines = [f"### Risk seviyesi: **{s['risk_level']}**  ·  skor {s['risk_score']}/100",
             f"<small>Model: {model_name}</small>\n"]
    personal = [a for a in user_allergens if a in s["allergens"]]
    if personal:
        lines.append(f"> ⚠️ **KİŞİSEL UYARI:** Seçtiğiniz alerjenler bulundu: **{', '.join(personal)}**\n")
    if s["allergens"]:
        lines.append("**🥜 Alerjenler (AB 1169/2011 — 14 ana grup):**")
        for g, items in s["allergens"].items():
            lines.append(f"- **{g}** ← {', '.join(sorted(set(items)))}")
    else:
        lines.append("**🥜 Alerjen:** tespit edilmedi")
    if s["risky_additives"]:
        lines.append("\n**🔴 Riskli katkı maddeleri:** " + ", ".join(s["risky_additives"]))
    if s["cosmetic_concerns"]:
        lines.append("\n**🧴 Kozmetik hassasiyet / tahriş yapıcılar:** " + ", ".join(s["cosmetic_concerns"]))
    if s["additives"]:
        lines.append("\n**🔵 Diğer katkı maddeleri:** " + ", ".join(s["additives"]))
    lines.append("\n<small>Bu sistem bir ders projesidir; tıbbi tavsiye yerine geçmez.</small>")
    return "\n".join(lines)


def run(text, model_name, user_allergens):
    if not text or not text.strip():
        return [], "Lütfen içerik metni girin veya fotoğraf yükleyin.", pd.DataFrame(), []
    out = analyze(text, get_model(model_name))
    # Vurgulanmış metin
    hl, pos = [], 0
    for f in out["findings"]:
        if f["char_start"] > pos:
            hl.append((text[pos:f["char_start"]], None))
        hl.append((text[f["char_start"]:f["char_end"]], TYPE_TR[f["type"]]))
        pos = f["char_end"]
    if pos < len(text):
        hl.append((text[pos:], None))
    rows = []
    for f in out["findings"]:
        m = f["meta"]
        detail = (EU14.get(m.get("allergen"), "") if f["type"] == "ALLERGEN"
                  else f"{m.get('code', '')} {m.get('name', '')} — {m.get('risk', '-')}"
                  if f["type"] in ("RISKY_ADD", "ADDITIVE") else m.get("name", ""))
        rows.append({"Bileşen": f["text"], "Sınıf": TYPE_TR[f["type"]], "Eşleşen": f["matched"],
                     "Detay": detail.strip(), "Model güveni": f["confidence"],
                     "Eşleşme benzerliği": f["match_score"]})
    # Dikkat (attention) haritası — yalnızca Bi-LSTM
    attn = []
    if out["importance"] is not None:
        for (tok, a, b), w in zip(out["tokens"], out["importance"]):
            attn.append((tok + " ", round(float(w), 3)))
    return hl, render_summary(out["summary"], user_allergens, model_name), pd.DataFrame(rows), attn


with gr.Blocks(title="İçerik Listesi Risk/Alerjen Analizi") as demo:
    gr.Markdown("# 🧪 Gıda & Kozmetik İçerik Listesi Risk / Alerjen Analizi\n"
                "Derin Öğrenme dönem projesi — DistilBERT ve Bi-LSTM+Attention ile dizi etiketleme (NER). "
                "İçerik listesini yapıştırın **veya** ambalaj fotoğrafı yükleyin.")
    with gr.Row():
        with gr.Column(scale=5):
            img = gr.Image(label="Ambalaj fotoğrafı (opsiyonel — OCR)", type="pil", height=220)
            text = gr.Textbox(label="İçerik listesi (İngilizce)", lines=6,
                              placeholder="Ingredients: wheat flour, sugar, ...")
            model = gr.Dropdown(list(MODEL_CHOICES), value="DistilBERT (fine-tuned)", label="Model")
            allergens = gr.CheckboxGroup(sorted(EU14.values()), label="Benim alerjilerim (kişisel uyarı)")
            btn = gr.Button("Analiz et", variant="primary")
        with gr.Column(scale=6):
            hl = gr.HighlightedText(label="Vurgulanmış içerik", color_map=COLORS, combine_adjacent=False,
                                    show_legend=True)
            summary = gr.Markdown()
    table = gr.Dataframe(label="Tespit edilen bileşenler", wrap=True)
    attn = gr.HighlightedText(label="Bi-LSTM dikkat (attention) haritası — token önem skoru",
                              show_legend=False)
    gr.Examples(EXAMPLES, inputs=[text], label="Örnekler (son örnek OCR hatalı yazım içerir)")
    img.change(ocr_image, img, text)
    btn.click(run, [text, model, allergens], [hl, summary, table, attn])
    text.submit(run, [text, model, allergens], [hl, summary, table, attn])

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860)
