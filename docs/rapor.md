# Gıda ve Kozmetik İçerik Listelerinden Risk / Alerjen Analizi
### Derin Öğrenme Dersi — Dönem Projesi Teknik Raporu

---

## 1. Problem Tanımı

Ambalaj üzerindeki içerik listeleri uzun, teknik ve çoğu zaman küçük puntoyla yazılmıştır. Gıda alerjisi
olan bir tüketicinin "sodium caseinate"ın süt, "semolina"nın gluten içerdiğini bilmesi beklenemez. Kozmetikte de
"methylisothiazolinone" veya "parfum" gibi kontakt dermatit yapıcı bileşenleri fark etmek zordur.

**Görev:** Serbest metin (veya ambalaj fotoğrafından OCR ile okunan metin) olarak verilen içerik listesindeki her
kelimeyi aşağıdaki sınıflardan birine atayan bir **dizi etiketleme (sequence labeling / NER)** problemi:

| Sınıf | Açıklama | Kaynak |
|---|---|---|
| `ALLERGEN` | AB 1169/2011 Ek-II'deki 14 ana alerjen grubu ve türevleri | OFF içerik taksonomisi + manuel liste |
| `RISKY_ADD` | EFSA aşırı maruziyet riski *high/moderate* olan veya literatürde tartışmalı katkılar | OFF katkı taksonomisi (EFSA), Southampton çalışması, IARC |
| `ADDITIVE` | Diğer E-kodlu katkı maddeleri | OFF katkı taksonomisi |
| `COSMETIC` | Kozmetikte tahriş edici, hassasiyet yapan, endokrin bozucu şüphesi olanlar | AB 1223/2009 Ek-III (26 parfüm alerjeni), SCCS |

BIO şemasıyla 9 etiket kullanılır (`O`, `B-X`, `I-X`). Çıktı: vurgulanmış metin, alerjen grupları, risk skoru ve
kullanıcının seçtiği alerjenlere göre kişisel uyarı.

**Neden dizi modeli?** Bir bileşenin anlamı yanındaki kelimelere bağlıdır:

* `sodium chloride` (tuz, zararsız) ↔ `sodium laureth sulfate` (tahriş edici) ↔ `sodium nitrite` (riskli katkı)
* `butter` (süt alerjeni) ↔ `cocoa butter` / `shea butter` (alerjen değil)
* `milk` (alerjen) ↔ `coconut milk` (alerjen değil)

Tek kelimeye bakan bir sınıflandırıcı bunları ayırt edemez; çift yönlü bağlam gerekir.

## 2. Veri Seti

| | |
|---|---|
| Kaynak | **Open Food Facts** (ABD/BK/Kanada/Avustralya ürünleri) + **Open Beauty Facts**, ODbL lisanslı |
| Ham | 150.000 gıda satırı + 82.727 kozmetik satırı |
| Temizleme | HTML ve `_alerjen_` vurgusunu kaldırma, "Ingredients:" ön ekini silme, İngilizce dışı metinleri eleme (ASCII oranı > 0,97 ve sık kelime kontrolü), 25–2000 karakter uzunluk filtresi, tekrarları silme |
| Örnek sayısı | **42.000 ürün** (30.000 gıda + 12.000 kozmetik) |
| Ayrım | Alana göre katmanlı **%80 / %10 / %10** → 33.600 eğitim / 4.200 doğrulama / 4.200 test |
| Token | ~2,67 milyon kelime-token, ortalama 63,6 token/ürün (en fazla 200) |
| Sınıf dengesizliği | Token'ların ~%82'si `O` sınıfında |

Eğitim kümesindeki varlık sayıları: ALLERGEN 81.398 · ADDITIVE 63.762 · COSMETIC 42.559 · RISKY_ADD 33.480.

### 2.1 Zayıf denetim (weak supervision)

Bu alanda token düzeyinde elle etiketlenmiş açık bir veri seti yoktur. Bu yüzden etiketler, OFF taksonomilerinden
otomatik üretilen **5.024 girdili bir sözlük** ile **en uzun eşleşme** (longest-match) kuralı uygulanarak üretildi
(Snorkel tarzı zayıf denetim; Ratner vd., 2017):

* Alerjen bilgisi, içerik taksonomisi ağacında çocuk düğümlere **yayıldı** (ör. `en:dairy → en:butter → …`).
* "coconut milk", "cocoa butter", "gluten-free" gibi **negatif ifadeler** en uzun eşleşme ile alerjeni bastırır.
* ABD etiket adları eşlendi: `Red 40 → E129`, `Yellow 5 → E102`, `MSG → E621` vb.

### 2.2 OCR-gürültülü test kümesi

Gerçek kullanımda metin fotoğraftan OCR ile okunur. Bunu ölçmek için test kümesinin bir kopyası, OCR hatalarını
taklit eden bir fonksiyonla bozuldu (`src/noise.py`): benzer karakter karışıklığı (l↔1, O↔0, rn↔m), karakter
silme/ekleme/yer değiştirme ve %30 olasılıkla tamamen BÜYÜK HARF. Kelimelerin %15'i bozulur, etiketler aynı kalır.
**Sözlük bu kümede başarısız olur; derin modeller ise genelleme yapabilmelidir.** Projenin asıl sınavı budur.

## 3. Literatür

| Çalışma | Yöntem | Güçlü yön | Zayıf yön |
|---|---|---|---|
| OFF içerik ayrıştırıcısı; FoodIE (Popovski vd., 2019) | Kural / sözlük | Açıklanabilir, eğitim gerektirmez | Yazım ve OCR hatasına dayanıksız, bağlamı göremez |
| CRF (Lafferty vd., 2001) | Olasılıksal grafik model, el yapımı öznitelik | Az veriyle iyi, etiket geçişlerini modeller | Öznitelik mühendisliği gerekir |
| BiLSTM-CRF (Huang vd., 2015; Lample vd., 2016); BiLSTM-CNN-CRF (Ma & Hovy, 2016) | Derin dizi etiketleme + karakter gömmesi | Öznitelik çıkarımını öğrenir, OOV kelimelerde karakter bilgisi | Uzun bağımlılıklarda sınırlı |
| BuTTER (Cenikj vd., 2020) | Gıda NER için BiLSTM | FoodBase üzerinde güçlü sonuç | Yalnızca gıda adları, risk sınıfı yok |
| BERT (Devlin vd., 2019), DistilBERT (Sanh vd., 2019); FoodNER (Stojanov vd., 2021) | Transformer ön-eğitimi + ince ayar | Bağlamsal temsil, transfer öğrenme | Hesaplama maliyeti |
| NAT (Namysl vd., 2020) | Gürültüye duyarlı eğitim | OCR/yazım hatalarına dayanıklılık | — |

Bu projede klasik (sözlük, CRF) ve derin (Bi-LSTM+Attention, DistilBERT) yaklaşımlar **aynı veri** üzerinde
karşılaştırıldı. Gürültü dayanıklılığı için NAT'tan esinlenen **OCR veri artırma** kullanıldı.

## 4. Yöntem

### 4.1 Bi-LSTM + Self-Attention (`src/models.py`)

```
kelime gömmesi (128)  ⊕  karakter-CNN (32-boyutlu karakter gömmesi, çekirdek 2/3/4, max-pool → 64)
        → Dropout(0,3)
        → 2 katmanlı Bi-LSTM (2×192 = 384)          # çift yönlü bağlam
        → Multi-Head Self-Attention (4 baş) + artık bağlantı + LayerNorm
        → Lineer (384 → 9)
```

* **Karakter-CNN:** OCR'dan bozulmuş kelimeler (`SODlUM`, `MlLK`) sözlükte yoktur (`<unk>`). Alt-kelime
  örüntüleri karakter CNN'i ile yakalanır.
* **Self-attention:** Her token tüm listeye bakar (ör. "lecithin" tokenı "soy" kelimesine). Dikkat ağırlıkları
  demoda açıklanabilirlik için gösterilir.
* 3,83 M parametre · kelime dağarcığı 13.662 (en az 2 tekrar) · 81 karakter.

### 4.2 DistilBERT ince ayarı (`src/train_bert.py`)

`distilbert-base-uncased` (66,4 M parametre, 6 katman) + token sınıflandırma başlığı. WordPiece hizalaması:
her kelimenin yalnızca ilk alt-parçası etiketlenir, diğerleri kayıpta yok sayılır (`-100`).

### 4.3 Eğitim ayarları

| | Bi-LSTM+Attn | DistilBERT | CRF |
|---|---|---|---|
| Kayıp | Cross-entropy (padding hariç) | Cross-entropy | Negatif log-olabilirlik |
| Optimizasyon | AdamW, wd=1e-4 | AdamW, wd=0,01 | L-BFGS, c1=c2=0,05 |
| Öğrenme oranı | OneCycle, maks. 2e-3 | 5e-5, %6 ısınma + doğrusal azalma | — |
| Batch / epoch | 64 / 10 | 32 / 3 (3.150 adım) | 12.000 cümle, 150 iterasyon |
| Düzenlileştirme | Dropout 0,3, gradyan kırpma 5, %5 kelime düşürme | Gradyan kırpma 1,0 | L1+L2 |
| Veri artırma | Örneklerin %35'ine OCR gürültüsü (p ∈ [0,05; 0,25]) | Aynı | Aynı |
| Model seçimi | En iyi doğrulama entity-F1 | En iyi doğrulama entity-F1 | — |
| Donanım / süre | Colab T4, ~52 sn/epoch | Colab T4 | CPU, 143 sn |

Uzunluğa göre gruplanmış (bucketing) batch'ler padding'i azaltarak Bi-LSTM eğitimini ~2–3 kat hızlandırdı.
Tüm rastgelelik `seed=42` ile sabitlendi.

## 5. Sonuçlar

Metrik: **varlık düzeyinde (exact span) Precision / Recall / F1** (seqeval, CoNLL standardı).

| Model | Temiz P | Temiz R | Temiz F1 | OCR P | OCR R | **OCR F1** | Ürün alerjen recall (temiz / OCR) | ms/ürün |
|---|---|---|---|---|---|---|---|---|
| Sözlük (baseline) | 1.000 | 1.000 | 1.000 | 0.956 | 0.771 | **0.853** | 0.889 / 0.833 | 0.1 |
| CRF | 0.978 | 0.983 | 0.980 | 0.966 | 0.933 | **0.949** | 0.886 / 0.869 | 0.2 |
| Bi-LSTM+Attn | 0.986 | 0.995 | 0.990 | 0.957 | 0.956 | **0.956** | 0.886 / 0.864 | 0.7 |
| DistilBERT | 0.983 | 0.992 | 0.987 | 0.966 | 0.975 | **0.970** | 0.889 / 0.875 | 14.5 |

**OCR-gürültülü testte sınıf bazında F1:**

| Model | Alerjen | Riskli katkı | Katkı | Kozmetik |
|---|---|---|---|---|
| Sözlük (baseline) | 0.840 | 0.858 | 0.847 | 0.886 |
| CRF | 0.936 | 0.947 | 0.959 | 0.961 |
| Bi-LSTM+Attn | 0.948 | 0.965 | 0.961 | 0.959 |
| DistilBERT | 0.962 | 0.978 | 0.972 | 0.977 |

![Model karşılaştırması](../outputs/figures/model_comparison.png)
![Sınıf bazında F1](../outputs/figures/per_type_f1.png)
![Eğitim eğrileri](../outputs/figures/training_curves.png)

### 5.1 Yorum

* **Temiz test:** Sözlük, etiketleri kendisi ürettiği için tanım gereği F1 = 1,000 alır. Bu satır, modellerin
  etiketleme fonksiyonunu ne kadar iyi *öğrendiğini* gösterir. Bi-LSTM+Attn (0,990) ve DistilBERT (0,987)
  öğretmenlerini neredeyse birebir öğrenmiştir. CRF 0,980'de kalır.
* **OCR-gürültülü test (asıl ölçüt):** Sözlüğün recall değeri **0,771**'e düşer; bozulmuş kelimeyi (`sodivm
  nitrite`, `caremel color`, `METHYLISOTHIAZOLINON`) tanıyamaz. Gürültülü veri artırma ile eğitilen modellerin
  hepsi sözlüğü belirgin şekilde geçer. **DistilBERT 0,970 F1 ile en iyisidir** (sözlüğe göre +11,7 puan).
  Ön-eğitimli WordPiece temsilleri, bozuk bir kelimeyi bile tanıdık alt-parçalara (`sod`, `##ium`) böldüğü
  için en esnek modeldir. Bütün sınıflarda en yüksek F1 DistilBERT'tedir.
* **Klasik ML de güçlü bir rakip:** Ek ve önek öznitelikleri + aynı veri artırma ile CRF 0,949'a ulaşır.
  Derin modellerin üstünlüğü (+0,7 / +2,1 puan) gürültülü ortamda ve özellikle alerjen sınıfında
  (0,936 → 0,962) belirgindir.
* **Hız / boyut:** Bi-LSTM ürün başına <1 ms ve 3,8 M parametredir. DistilBERT ~12–15 ms ve 66 M parametredir
  (Apple M4, MPS). Bi-LSTM, mobil kullanım için ~17 kat küçük ve ~20 kat hızlı bir alternatiftir.
* **Uzun metinler:** İlk değerlendirmede DistilBERT, 256 alt-kelimeyi aşan 234 OCR'lı üründe listenin sonunu
  göremediği için 0,960 almıştı. Kayan pencere ile çıkarım bu değeri 0,970'e yükseltti.

### 5.2 Bağımsız referansla ürün düzeyinde doğrulama

Zayıf etiketlerden bağımsız bir kontrol için, modellerin ürün başına bulduğu alerjen grupları OFF topluluğunun
elle girdiği `allergens` alanıyla karşılaştırıldı (test kümesinde bu alan dolu 333 gıda ürünü). Tüm modellerde
**recall 0,83–0,89** (OCR'da en iyi DistilBERT: 0,875), precision ise ≈ 0,41'dir. İnceleme, düşük precision'ın
büyük ölçüde **referansın eksikliğinden** kaynaklandığını gösterdi. Topluluk çoğu üründe yalnızca baskın
alerjeni (ör. *milk*) girmiş, aynı listede açıkça geçen *wheat flour* veya *soy lecithin*'i etiketlememiştir
(en sık "FP"ler: soya 186, gluten 153). Alerji uygulamasında **kaçırmak (FN), fazla uyarmaktan (FP) daha
tehlikelidir**; bu yüzden yüksek recall istenen davranıştır.

### 5.3 Hata analizi

Ayrıntılı örnekler `outputs/error_analysis.md` dosyasında, karışıklık matrisleri `outputs/figures/confusion_*.png`
dosyalarındadır. DistilBERT OCR testinde: 384 sınır/tip hatası, 317 kaçırma, 540 "yanlış alarm".

1. **Model öğretmenini geçiyor:** "Yanlış alarm"ların önemli bir kısmı aslında doğru tespittir. Ham veride
   zaten yazım hatalı olan `STEROYL LACTYLATE`, `belached flour`, `POTASSIUM SORBAT` gibi ifadeleri sözlük
   kaçırmış, model ise doğru sınıfla bulmuştur. Zayıf etiketlerle ölçülen precision bu yüzden gerçek
   performansın **alt sınırıdır**.
2. **Sınır hataları:** En sık gerçek hata türü span sınırıdır (`sesame` ↔ `sesame seeds`, `pasteurized mllk`).
   Exact-match F1 bunu tam hata sayar, oysa kullanıcıya etkisi azdır.
3. **Ağır bozulmuş kısa kelimeler:** `arfum` (parfum), `(arrageenan`, `TARsA GM` (tara gum) gibi ilk harfi
   kaybolan veya iki yerden bozulan kısa kelimeler kaçırılıyor.
4. **Tip karışıklığı:** `ISOAMLT` (isomalt, katkı) modelce alerjen sanıldı ("malt" alt-parçası gluten ile
   ilişkili). Bi-LSTM demoda `SODlUM BENZ0ATE`'ı "Katkı" olarak buldu, DistilBERT ise doğru biçimde
   "Riskli katkı" dedi.
5. **Alan bilgisi sınırı:** AB mevzuatına göre *tamamen rafine soya yağı* alerjen etiketinden muaftır; sözlük
   ve dolayısıyla modeller `soybean oil`'i alerjen sayıyor. Bu, ürün düzeyindeki FP'lerin önemli bir
   kısmını oluşturur.

## 6. Demo (`app/app.py`)

Gradio arayüzü:
* Metin yapıştırma **veya** ambalaj fotoğrafı yükleme (EasyOCR, İngilizce)
* Model seçimi: DistilBERT / Bi-LSTM+Attention / Sözlük. Aynı OCR hatalı metinde farkı canlı gösterir.
* Renkli vurgulu metin, 14 alerjen grubuna göre özet, risk skoru (0–100), kişisel alerji uyarısı
* Bulgu tablosu (E-kodu, EFSA risk gerekçesi, model güveni, bulanık eşleşme benzerliği)
* Bi-LSTM dikkat (attention) haritası

Model, OCR hatalı span'leri bulduktan sonra bunları bulanık eşleme (`difflib`) ile sözlükteki doğru girdiye
bağlar: `M0NOSODIUM GLUTAMATE → monosodium glutamate (E621)`.

![Demo](img/demo_screenshot.jpg)

## 7. Sınırlılıklar ve Gelecek Çalışmalar

* Etiketler zayıf denetimlidir; elle etiketlenmiş küçük bir altın test kümesi (ör. 300 ürün) değerlendirmeyi
  güçlendirir.
* Yalnızca İngilizce. Türkçe ürünler için çok dilli model (`bert-base-multilingual`, `BERTurk`) ve
  Türkçe taksonomi eklenebilir.
* Gerçek OCR hata dağılımı simülasyondan farklıdır; gerçek ambalaj fotoğraflarıyla test yapılmalıdır.
* CRF katmanı (BiLSTM-CRF) ve "may contain / traces of" bağlamı için ayrı bir sınıf eklenebilir.

## Kaynaklar

* Cenikj, G., Popovski, G., Stojanov, R., Koroušić Seljak, B., Eftimov, T. (2020). BuTTER: BidirecTional LSTM for Food Named-Entity Recognition. *IEEE Big Data*.
* Devlin, J., Chang, M.-W., Lee, K., Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. *NAACL*.
* Huang, Z., Xu, W., Yu, K. (2015). Bidirectional LSTM-CRF Models for Sequence Tagging. *arXiv:1508.01991*.
* Lafferty, J., McCallum, A., Pereira, F. (2001). Conditional Random Fields. *ICML*.
* Lample, G. vd. (2016). Neural Architectures for Named Entity Recognition. *NAACL*.
* Ma, X., Hovy, E. (2016). End-to-end Sequence Labeling via Bi-directional LSTM-CNNs-CRF. *ACL*.
* McCann, D. vd. (2007). Food additives and hyperactive behaviour in 3-year-old and 8/9-year-old children. *The Lancet*.
* Namysl, M., Behnke, S., Köhler, J. (2020). NAT: Noise-Aware Training for Robust Neural Sequence Labeling. *ACL*.
* Popovski, G., Koroušić Seljak, B., Eftimov, T. (2019). FoodBase corpus: a new resource of annotated food entities. *Database*.
* Ratner, A. vd. (2017). Snorkel: Rapid Training Data Creation with Weak Supervision. *VLDB*.
* Sanh, V., Debut, L., Chaumond, J., Wolf, T. (2019). DistilBERT, a distilled version of BERT. *arXiv:1910.01108*.
* Stojanov, R. vd. (2021). A Fine-Tuned BERT Model for Food Named-Entity Recognition. *JMIR*.
* Vaswani, A. vd. (2017). Attention Is All You Need. *NeurIPS*.
* AB Tüzüğü 1169/2011 (gıda bilgilendirme, Ek-II) · AB Tüzüğü 1223/2009 (kozmetik, Ek-III) · Open Food Facts / Open Beauty Facts (ODbL).
