# Demo için örnek ambalaj fotoğrafları

Bu fotoğraflar demoda (`app/app.py`) **"Ambalaj fotoğrafı"** alanına yüklenip OCR ile okunmak için seçildi. Hepsinde içindekiler yazısı İngilizce ve okunaklı. Her biri demo OCR'ı (EasyOCR) ve DistilBERT modeliyle önceden denendi.

Fotoğrafların hiçbiri eğitim için kullanılmadı. Model yalnızca metinle eğitildi, gerçek ambalaj fotoğrafı görmedi. Hızlı işlensin diye fotoğraflar en fazla 1800 piksele küçültüldü. Dove fotoğrafı da içindekiler kısmına kırpıldı.

## Denendiğinde çıkan sonuçlar (DistilBERT)

| Dosya | Ürün | OCR | Öne çıkanlar | Risk |
|---|---|---|---|---|
| `01_gida_doritos_nacho_cheese.jpg` | Doritos Nacho Cheese | ~9 sn | Süt (cheddar, whey, milk), **MSG** riskli, 5 katkı maddesi | Orta |
| `02_gida_ranch_sos.jpg` | Ranch salata sosu | ~1 sn | Soya, **yumurta**, süt; riskli: MSG (OCR iyi okursa fosforik asit, potasyum sorbat da) | Düşük–Yüksek |
| `03_gida_pringles_sour_cream.jpg` | Pringles Sour Cream & Onion | ~6 sn | Gluten (wheat), süt, soya; MSG, E471 | Orta |
| `04_gida_oreo.jpg` | Oreo | ~1 sn | Gluten (wheat), soya | Düşük |
| `05_kozmetik_el_kremi.jpg` | Zeytinyağlı el kremi | ~1 sn | Parfum, linalool, limonene, citronellol, hexyl cinnamal, phenoxyethanol | **Yüksek** |
| `06_kozmetik_dove_deodorant.jpg` | Dove Go Fresh deodorant | ~3 sn | Fragrance, coumarin, geraniol, BHT, benzyl alcohol | **Yüksek** |
| `07_kozmetik_old_spice_deodorant.jpg` | Old Spice White Water | ~2 sn | Parfum, citral, eugenol, geraniol, benzyl salicylate | **Yüksek** |
| `08_kozmetik_cerave_temizleyici.jpg` | CeraVe köpüren temizleyici | ~2 sn | Az riskli; sodium benzoate, phenoxyethanol | Orta |

OCR her çalıştırmada aynı metni üretmeyebilir. Arayüz fotoğrafı farklı bir biçimde işlediği için okunan metin ufak farklar gösteriyor. Bu yüzden bulunan maddeler ve risk skoru yukarıdakilerden biraz farklı çıkabilir. Ranch fotoğrafı arayüzde de denendi: alerjenler (soya, yumurta, süt) aynı çıktı, risk skoru ise 20/100 (Düşük) oldu. Sunumdan önce kullanacağın fotoğrafları arayüzde bir kez denemen iyi olur.

## Sunum için öneriler

- **Kişisel uyarıyı göstermek için:** `02_gida_ranch_sos.jpg` dosyasını yükle ve "yumurta" kutusunu işaretle. Kırmızı uyarı çıkar.
- **OCR hatasına dayanıklılığı göstermek için:** Doritos fotoğrafında OCR `MLk`, `ButteRMLK`, `WhEY` gibi bozuk metin üretiyor. Model bunları yine de süt alerjeni olarak yakalıyor.
- **Bilinen hata:** El kremindeki "Butyrospermum Parkii (shea) **Butter**" süt alerjeni sayılıyor. Model "butter" kelimesini gıdadan öğrendiği için bu hatayı yapıyor; hata analizi için iyi bir örnek.

## Kaynak ve lisans

Fotoğraflar [Open Food Facts](https://world.openfoodfacts.org) ve [Open Beauty Facts](https://world.openbeautyfacts.org) topluluk veritabanlarından alındı. Lisansları **CC BY-SA 3.0**, telif hakları fotoğrafları yükleyen katkıcılara ait.

| Dosya | Barkod | Kaynak |
|---|---|---|
| 01 | 0028400090896 | https://world.openfoodfacts.org/product/0028400090896 |
| 02 | 0074175264024 | https://world.openfoodfacts.org/product/0074175264024 |
| 03 | 5053990155354 | https://world.openfoodfacts.org/product/5053990155354 |
| 04 | 044000032029 | https://world.openfoodfacts.org/product/044000032029 |
| 05 | 4056489526735 | https://world.openbeautyfacts.org/product/4056489526735 |
| 06 | 8886467010293 | https://world.openbeautyfacts.org/product/8886467010293 |
| 07 | 5000174003413 | https://world.openbeautyfacts.org/product/5000174003413 |
| 08 | 3337875597357 | https://world.openbeautyfacts.org/product/3337875597357 |
