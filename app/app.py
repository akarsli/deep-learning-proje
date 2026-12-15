"""Canlı demo — Gradio arayüzü.

python app/app.py   →  http://127.0.0.1:7860
İçerik metni yapıştırın veya ambalaj fotoğrafı yükleyin (EasyOCR ile okunur).
Arayüz projeksiyonda okunaklı olsun diye her zaman açık temada, büyük yazıyla açılır.
"""
from __future__ import annotations

import html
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
# Açık zeminde yüksek kontrast veren, birbirinden kolay ayrılan renkler
COLORS = {"Alerjen": "#f6b26b", "Riskli katkı maddesi": "#f28b82",
          "Katkı maddesi": "#9fc5f8", "Kozmetik hassasiyet / tahriş": "#c9a8f5"}
CHIP = {"ALLERGEN": ("#fff1e0", "#9a4d00"), "RISKY_ADD": ("#fde4e2", "#a61b1b"),
        "ADDITIVE": ("#e3effd", "#1d4f91"), "COSMETIC": ("#f0e7fd", "#5b2a9e")}
LEVEL_STYLE = {"Düşük": ("#e6f4ea", "#1e7b34"), "Orta": ("#fff4d6", "#9a6500"),
               "Yüksek": ("#fde4e2", "#b3261e")}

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
PHOTO_DIR = ROOT / "demo_ornekleri"
PHOTO_EXAMPLES = [[str(p)] for p in sorted(PHOTO_DIR.glob("*.jpg"))]

# Kozmetik bileşenlerin hangi gruptan olduğu (tablodaki "Detay" sütunu için)
_COSMETIC_GROUPS = [
    (("sulfate", "sulphate"), "Sülfat yüzey aktif — cilt tahrişi"),
    (("paraben",), "Paraben koruyucu — endokrin etkisi tartışmalı"),
    (("formaldehyde", "hydantoin", "urea", "quaternium", "bronopol", "nitropropane",
      "hydroxymethylglycinate", "methenamine"), "Formaldehit salıcı koruyucu"),
    (("isothiazolinone",), "İzotiyazolinon koruyucu — kontakt alerji"),
    (("fragrance", "parfum", "perfume"), "Parfüm — en sık kontakt alerji nedeni"),
    (("amyl cinnamal", "amylcinnamyl", "anise alcohol", "benzyl alcohol", "benzyl benzoate",
      "benzyl cinnamate", "benzyl salicylate", "cinnamal", "cinnamyl", "citral", "citronellol",
      "coumarin", "eugenol", "farnesol", "geraniol", "hydroxycitronellal", "hydroxyisohexyl",
      "limonene", "linalool", "octynoate", "ionone", "butylphenyl", "evernia", "oakmoss"),
     "AB 26 parfüm alerjeni — etikette belirtilmesi zorunlu"),
    (("oxybenzone", "benzophenone", "octinoxate", "methoxycinnamate", "homosalate",
      "octocrylene", "avobenzone", "camphor"), "UV filtresi — hassasiyet / hormon şüphesi"),
    (("phenoxyethanol", "triclosan", "triclocarban", "chlorphenesin", "iodopropynyl"),
     "Koruyucu — hassas ciltte tahriş"),
    (("siloxane", "cyclomethicone"), "Siklik silikon — çevresel kaygı"),
    (("peg", "polyethylene glycol", "propylene glycol"), "Glikol / PEG — tahriş edebilir"),
    (("phthalate",), "Ftalat — endokrin bozucu şüphesi"),
]


def cosmetic_group(name: str) -> str:
    n = (name or "").lower()
    for keys, label in _COSMETIC_GROUPS:
        if any(k in n for k in keys):
            return label
    return "Hassasiyet / tahriş yapabilir"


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


def _chips(items, kind):
    bg, fg = CHIP[kind]
    return "".join(f'<span class="chip" style="background:{bg};color:{fg}">{html.escape(i)}</span>'
                   for i in items)


def render_summary(s, user_allergens, model_name):
    bg, fg = LEVEL_STYLE[s["risk_level"]]
    score = s["risk_score"]
    parts = [
        f'<div class="risk-card" style="background:{bg};border-color:{fg}">'
        f'<div class="risk-label">Risk seviyesi</div>'
        f'<div class="risk-level" style="color:{fg}">{s["risk_level"]}'
        f'<span class="risk-score">{score}/100</span></div>'
        f'<div class="risk-bar"><div style="width:{score}%;background:{fg}"></div></div>'
        f'<div class="risk-model">Model: {html.escape(model_name)}</div></div>'
    ]
    personal = [a for a in user_allergens if a in s["allergens"]]
    if personal:
        parts.append('<div class="personal">⚠️ <b>KİŞİSEL UYARI:</b> Seçtiğiniz alerjenler bu üründe var: '
                     f'<b>{html.escape(", ".join(personal))}</b></div>')
    parts.append('<div class="sec"><div class="sec-title">🥜 Alerjenler '
                 '<span class="sec-note">(AB 1169/2011 — 14 ana grup)</span></div>')
    if s["allergens"]:
        for g, items in s["allergens"].items():
            parts.append(f'<div class="allergen-row"><span class="group">{html.escape(g)}</span>'
                         f'{_chips(sorted(set(items)), "ALLERGEN")}</div>')
    else:
        parts.append('<div class="none">Alerjen bulunmadı</div>')
    parts.append("</div>")
    for title, key, kind in [("🔴 Riskli katkı maddeleri", "risky_additives", "RISKY_ADD"),
                             ("🧴 Kozmetik hassasiyet / tahriş yapıcılar", "cosmetic_concerns", "COSMETIC"),
                             ("🔵 Diğer katkı maddeleri", "additives", "ADDITIVE")]:
        if s[key]:
            parts.append(f'<div class="sec"><div class="sec-title">{title}</div>{_chips(s[key], kind)}</div>')
    parts.append('<div class="disclaimer">Bu sistem bir ders projesidir; tıbbi tavsiye yerine geçmez.</div>')
    return f'<div class="summary">{"".join(parts)}</div>'


EMPTY_SUMMARY = ('<div class="summary"><div class="placeholder">Sonuç burada görünecek.<br>'
                 'İçerik listesini yazın veya bir ambalaj fotoğrafı yükleyip <b>Analiz et</b>\'e basın.</div></div>')


def run(text, model_name, user_allergens):
    if not text or not text.strip():
        return ([], '<div class="summary"><div class="placeholder">Lütfen içerik metni girin '
                'veya fotoğraf yükleyin.</div></div>', pd.DataFrame(), [])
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
        if f["type"] == "ALLERGEN":
            detail = EU14.get(m.get("allergen"), "") or "Model tespiti — alerjen grubu belirlenemedi"
        elif f["type"] in ("RISKY_ADD", "ADDITIVE"):
            code_name = f"{m.get('code', '')} {m.get('name', '')}".strip()
            detail = (f"{code_name} — {m.get('risk', '-')}" if code_name
                      else "Model tespiti — sözlükte birebir karşılığı bulunamadı")
        else:
            detail = cosmetic_group(m.get("name", f["matched"]))
        rows.append({"Bileşen": f["text"], "Sınıf": TYPE_TR[f["type"]], "Sözlükteki karşılığı": f["matched"],
                     "Açıklama": detail.strip(), "Güven": round(float(f["confidence"]), 2),
                     "Benzerlik": round(float(f["match_score"]), 2)})
    # Dikkat (attention) haritası — yalnızca Bi-LSTM
    attn = []
    if out["importance"] is not None:
        for (tok, a, b), w in zip(out["tokens"], out["importance"]):
            attn.append((tok + " ", round(float(w), 3)))
    return hl, render_summary(out["summary"], user_allergens, model_name), pd.DataFrame(rows), attn


THEME = gr.themes.Soft(
    primary_hue="emerald", neutral_hue="slate",
    font=[gr.themes.Font("Segoe UI"), gr.themes.Font("Helvetica Neue"), gr.themes.Font("Arial"),
          gr.themes.Font("sans-serif")],
).set(
    body_background_fill="#f4f7f4", body_background_fill_dark="#f4f7f4",
    body_text_color="#1f2933", body_text_color_dark="#1f2933",
    block_background_fill="#ffffff", block_background_fill_dark="#ffffff",
    block_border_color="#dfe6df", block_border_width="1px", block_radius="14px",
    block_shadow="0 1px 3px rgba(0,0,0,.06)",
    body_text_size="18px", block_label_text_size="17px", block_title_text_size="18px",
    input_text_size="18px", checkbox_label_text_size="17px", button_large_text_size="20px",
    button_primary_background_fill="#1e7b34", button_primary_background_fill_hover="#176129",
    button_primary_text_color="#ffffff",
)

CSS = """
.gradio-container { max-width: 1440px !important; margin: auto; }
#hero { background: linear-gradient(120deg, #1e7b34, #3f9d4f); color: #fff; border-radius: 16px;
        padding: 22px 28px; margin-bottom: 6px; }
#hero h1 { color: #fff; font-size: 34px; margin: 0 0 6px 0; line-height: 1.2; }
#hero p { color: #eaf6ec; font-size: 18px; margin: 0; }
#hero b, .personal b { color: #fff !important; background: none !important; }
#hero .team { margin-top: 8px; font-size: 16px; color: #d4ecd8; }
#analyze-btn { min-height: 56px; }
/* Vurgulanmış metin: büyük ve okunaklı */
#hl .textfield, #attn .textfield { display: block !important; font-size: 20px !important;
                                   line-height: 2.1 !important; }
#hl .token-container, #attn .token-container { display: inline !important; }
#hl .textfield *, #attn .textfield * { word-break: normal !important; overflow-wrap: break-word !important; }
#hl .token, #attn .token { padding: 2px 4px !important; border-radius: 6px; }
#hl .legend-item { font-size: 16px !important; font-weight: 600; }
/* Tablo */
#table, #table * { font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif !important; }
#table table { font-size: 16px !important; }
#table th { font-weight: 700 !important; }
/* Özet kartı */
.summary { font-size: 18px; color: #1f2933; }
.summary .placeholder { color: #6b7a6b; padding: 24px; text-align: center; border: 2px dashed #cfd9cf;
                        border-radius: 14px; }
.risk-card { border: 2px solid; border-radius: 14px; padding: 14px 18px; margin-bottom: 14px; }
.risk-label { font-size: 15px; text-transform: uppercase; letter-spacing: .06em; color: #4b5563; }
.risk-level { font-size: 38px; font-weight: 800; line-height: 1.15; }
.risk-score { font-size: 20px; font-weight: 600; margin-left: 12px; color: #4b5563; }
.risk-bar { height: 12px; background: rgba(0,0,0,.08); border-radius: 6px; overflow: hidden; margin: 8px 0 6px; }
.risk-bar > div { height: 100%; border-radius: 6px; }
.risk-model { font-size: 14px; color: #4b5563; }
.personal { background: #b3261e; color: #fff; border-radius: 12px; padding: 12px 16px; margin-bottom: 14px;
            font-size: 19px; }
.sec { margin: 10px 0 14px; }
.sec-title { font-weight: 700; font-size: 19px; margin-bottom: 6px; }
.sec-note { font-weight: 400; font-size: 14px; color: #6b7280; }
.allergen-row { margin: 4px 0; }
.group { display: inline-block; min-width: 120px; font-weight: 700; color: #9a4d00; }
.chip { display: inline-block; padding: 3px 10px; margin: 3px 6px 3px 0; border-radius: 999px;
        font-size: 16px; font-weight: 600; }
.none { color: #1e7b34; font-weight: 600; }
.disclaimer { margin-top: 12px; font-size: 13px; color: #6b7280; }
footer { display: none !important; }
"""

# Tarayıcı karanlık modda olsa bile her zaman açık temayı kullan
FORCE_LIGHT = """
() => {
  const url = new URL(window.location.href);
  if (url.searchParams.get('__theme') !== 'light') {
    url.searchParams.set('__theme', 'light');
    window.location.replace(url.href);
  }
}
"""

with gr.Blocks(title="İçerik Listesi Risk/Alerjen Analizi") as demo:
    gr.HTML('<div id="hero"><h1>🧪 Gıda & Kozmetik İçerik Listesi — Risk / Alerjen Analizi</h1>'
            '<p>İçerik listesini yapıştırın <b>veya</b> ambalaj fotoğrafı yükleyin; model her kelimeyi '
            'alerjen, riskli katkı, katkı maddesi veya kozmetik tahriş yapıcı olarak etiketler.</p>'
            '<div class="team">Derin Öğrenme Dönem Projesi · DistilBERT & Bi-LSTM+Attention ile dizi '
            'etiketleme (NER) · Abdulkadir Karslı · Zeynep Özge Temel</div></div>')
    with gr.Row(equal_height=False):
        with gr.Column(scale=5):
            img = gr.Image(label="📷 Ambalaj fotoğrafı (OCR ile okunur)", type="pil", height=260)
            if PHOTO_EXAMPLES:
                gr.Examples(PHOTO_EXAMPLES, inputs=[img], label="Örnek ambalaj fotoğrafları (tıklayın)",
                            examples_per_page=8)
            text = gr.Textbox(label="📝 İçerik listesi (İngilizce)", lines=6,
                              placeholder="Ingredients: wheat flour, sugar, ...")
            with gr.Row():
                model = gr.Dropdown(list(MODEL_CHOICES), value="DistilBERT (fine-tuned)", label="Model")
            allergens = gr.CheckboxGroup(sorted(EU14.values()), label="🙋 Benim alerjilerim (kişisel uyarı)")
            btn = gr.Button("🔍 Analiz et", variant="primary", size="lg", elem_id="analyze-btn")
        with gr.Column(scale=6):
            summary = gr.HTML(EMPTY_SUMMARY)
            hl = gr.HighlightedText(label="Vurgulanmış içerik", color_map=COLORS, combine_adjacent=False,
                                    show_legend=True, elem_id="hl")
    table = gr.Dataframe(label="📋 Tespit edilen bileşenler", wrap=True, elem_id="table",
                         column_widths=["17%", "13%", "17%", "37%", "8%", "8%"])
    with gr.Accordion("🧠 Bi-LSTM dikkat (attention) haritası — model hangi kelimelere odaklandı?",
                      open=False):
        gr.Markdown("Yalnızca **Bi-LSTM + Attention** modeli seçildiğinde dolar. Koyu renk = yüksek önem.")
        attn = gr.HighlightedText(show_legend=False, show_label=False, elem_id="attn")
    gr.Examples(EXAMPLES, inputs=[text], label="Örnek metinler (son örnek OCR hatalı yazım içerir)")
    img.change(ocr_image, img, text)
    btn.click(run, [text, model, allergens], [hl, summary, table, attn])
    text.submit(run, [text, model, allergens], [hl, summary, table, attn])

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, theme=THEME, css=CSS, js=FORCE_LIGHT)
