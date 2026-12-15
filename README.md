# Gıda ve Kozmetik İçerik Listelerinden Risk / Alerjen Analizi

> 📄 **Teknik rapor:** [PDF](docs/rapor.pdf) · [Markdown](docs/rapor.md)  
> 📊 **Sunum (10 slayt):** [PDF](docs/sunum.pdf) · [PowerPoint](docs/sunum.pptx)

Derin Öğrenme dersi dönem projesi. Ambalajdaki içerik listesini (metin veya **fotoğraf → OCR**)
alıp her kelimeyi **Alerjen**, **Riskli katkı maddesi**, **Katkı maddesi** veya **Kozmetik hassasiyet/tahriş yapıcı**
olarak etiketleyen bir **dizi etiketleme (NER)** sistemi. Sonuçlar özetlenir, kullanıcının kendi alerjilerine
göre kişisel uyarı verilir.

| Model | Tip | Not |
|---|---|---|
| Sözlük (longest-match) | Kural tabanlı baseline | Zayıf etiketleri üreten fonksiyon |
| Linear-chain CRF | Klasik ML baseline | El yapımı öznitelikler |
| **Bi-LSTM + Self-Attention** | Derin öğrenme | Kelime + karakter-CNN gömmesi, 2 katman BiLSTM, 4 başlı dikkat |
| **DistilBERT (fine-tune)** | Transformer | `distilbert-base-uncased`, token sınıflandırma |

Sonuçlar, grafikler ve hata analizi: [`outputs/`](outputs/) · Teknik rapor: [`docs/rapor.md`](docs/rapor.md) ·
Sunum: [`docs/sunum.pptx`](docs/sunum.pptx)

## Kurulum

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Tekrar üretim (uçtan uca)

```bash
bash scripts/download_data.sh          # Open Food Facts + Open Beauty Facts + taksonomiler
python src/prepare_data.py             # temizleme, zayıf etiketleme, 80/10/10 ayrım, OCR-gürültülü test
python src/train_crf.py                # klasik ML baseline
python src/train_bilstm.py             # Bi-LSTM + Attention (~25 dk, Apple M4 / MPS)
python src/train_bert.py               # DistilBERT ince ayarı
python src/evaluate.py                 # metrikler, grafikler, hata analizi → outputs/
python app/app.py                      # canlı demo → http://127.0.0.1:7860
npm install pptxgenjs && node docs/build_slides.js   # sunumu sonuçlardan yeniden üret
```

Tüm rastgelelik `seed=42` ile sabitlenmiştir.

## Klasör yapısı

```
src/lexicon.py       risk sözlüğü (OFF taksonomisi + AB mevzuatı + literatür) ve sözlük etiketleyici
src/noise.py         OCR hata simülasyonu (veri artırma + gürültülü test kümesi)
src/prepare_data.py  veri hazırlama
src/models.py        Bi-LSTM + Attention mimarisi
src/train_*.py       eğitim betikleri
src/predictor.py     çıkarım + bulanık eşleme + özet/risk skoru
src/evaluate.py      değerlendirme
app/app.py           Gradio arayüzü (metin + fotoğraf/OCR)
outputs/             results.json, figures/, error_analysis.md
docs/                rapor ve sunum
```

## Veri

* **Open Food Facts** (ODbL) — ABD/İngiltere/Kanada/Avustralya ürünleri, İngilizce içerik listeleri
* **Open Beauty Facts** (ODbL) — kozmetik ürün içerikleri
* OFF taksonomileri: `ingredients.json` (alerjen ilişkileri), `additives.json` (EFSA değerlendirmeleri)

> Kozmetik ham verisi GitHub'ın 100 MB sınırı nedeniyle `obf_full.tsv.gz` olarak tutulur.
> **DistilBERT ağırlıkları (265 MB) repoda yoktur**: `notebooks/colab_egitim.ipynb` ile Colab T4'te ~15 dk'da
> yeniden eğitilir veya ekipten `models/distilbert/` klasörü alınır.

## Sonuçlar (varlık düzeyinde F1)

| Model | Temiz test | OCR-gürültülü test |
|---|---|---|
| Sözlük (baseline) | 1,000* | 0,853 |
| CRF | 0,980 | 0,949 |
| Bi-LSTM + Attention | **0,990** | 0,956 |
| DistilBERT | 0,987 | **0,970** |

\* Etiketleri sözlük ürettiği için tanım gereği 1,0. Ayrıntılar: [`docs/rapor.md`](docs/rapor.md).

*Bu sistem eğitim amaçlıdır, tıbbi tavsiye yerine geçmez.*
