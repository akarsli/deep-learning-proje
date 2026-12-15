// 10 slaytlık sunumu üretir:  npm install pptxgenjs && node docs/build_slides.js
// Sayılar outputs/results.json dosyasından okunur.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const R = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/results.json"), "utf8"));
const img = (p) => path.join(ROOT, p);
const f3 = (x) => x.toFixed(3).replace(".", ",");

// ---- Tema: koyu orman yeşili (gıda/doğal) + sınıf renkleri (demo ile aynı) ----
const THEME = {
  name: "Icerik Risk",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1C2B24", lt1: "FFFFFF", dk2: "1F4E3D", lt2: "EEF4F0",
    accent1: "1F4E3D", // orman yeşili — baskın
    accent2: "E4572E", // riskli katkı — domates kırmızısı
    accent3: "F2A541", // alerjen — amber
    accent4: "3D7EA6", // katkı — mavi
    accent5: "8E6CC8", // kozmetik — mor
    accent6: "7A8C83", // gri-yeşil (ikincil metin)
    hlink: "3D7EA6", folHlink: "8E6CC8",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "Gıda ve Kozmetik İçerik Listelerinden Risk / Alerjen Analizi";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---- Yerleşimler (layouts) ----
pres.defineSlideMaster({
  title: "KAPAK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.55, w: 8.8, h: 1.5, fontSize: 34, bold: true, color: C.background1, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "ICERIK",
  background: { color: C.background1 },
  margin: [0.5, 0.5, 0.5, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.25, w: 9.0, h: 0.75, fontSize: 28, bold: true, color: C.text2, valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 9.1, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
});

const SECTIONS = ["Problem Tanımı", "Yapılan Çalışmalar", "Kendi Çözümümüz", "Sonuçlar", "Demo"];
let curSec = null;
function newSlide(sec, master = "ICERIK") {
  if (sec !== curSec) { pres.addSection({ title: sec }); curSec = sec; }
  return pres.addSlide({ masterName: master, sectionTitle: sec });
}
// küçük yardımcılar
function badge(s, x, y, d, color, txt, name) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color, width: 0 }, objectName: name + "_c" });
  s.addText(txt, { x, y, w: d, h: d, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: name + "_t" });
}
function card(s, x, y, w, h, name, fill = C.background2) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name });
}
function sectionTag(s, txt) {
  s.addText(txt.toUpperCase(), { x: 0.5, y: 5.2, w: 5, h: 0.3, fontSize: 10, color: C.accent6, bold: true, charSpacing: 2, margin: 0, isTextBox: true, objectName: "section_tag" });
}

// =================== 1. KAPAK + EKİP ===================
{
  const s = newSlide(SECTIONS[0], "KAPAK");
  s.addText("Gıda ve Kozmetik İçerik Listelerinden Risk / Alerjen Analizi", { placeholder: "title" });
  s.addText("Bi-LSTM + Attention ve DistilBERT ile dizi etiketleme (NER) · Derin Öğrenme Dönem Projesi", {
    x: 0.6, y: 1.95, w: 8.8, h: 0.4, fontSize: 15, color: "CFE3D8", italic: true, margin: 0, isTextBox: true, objectName: "subtitle" });
  // ekip tablosu
  const hdr = { bold: true, color: HEX.dk2, fill: { color: "CFE3D8" }, fontSize: 13 };
  const cell = { color: HEX.lt1, fontSize: 13 };
  s.addTable([
    [{ text: "Ad Soyad", options: hdr }, { text: "Öğrenci No", options: hdr }, { text: "Görev dağılımı", options: hdr }],
    [{ text: "Abdulkadir Karslı", options: cell }, { text: "23120205070", options: cell }, { text: "Veri toplama ve ön işleme, zayıf etiketleme, Bi-LSTM + Attention ve CRF eğitimi, Gradio demo + OCR", options: cell }],
    [{ text: "Zeynep Özge Temel", options: cell }, { text: "23120205072", options: cell }, { text: "Literatür taraması, DistilBERT ince ayarı, değerlendirme ve hata analizi, teknik rapor ve sunum", options: cell }],
  ], { x: 0.6, y: 2.65, w: 8.8, colW: [2.3, 1.5, 5.0], rowH: [0.36, 0.6, 0.6], border: { type: "solid", color: "3E6B58", pt: 0.75 }, objectName: "team_table" });
  // sınıf renk anahtarı (motif)
  const keys = [["Alerjen", HEX.accent3], ["Riskli katkı", HEX.accent2], ["Katkı maddesi", HEX.accent4], ["Kozmetik hassasiyet", HEX.accent5]];
  keys.forEach(([t, c], i) => {
    const x = 0.6 + i * 2.2;
    s.addShape(pres.shapes.OVAL, { x, y: 4.78, w: 0.22, h: 0.22, fill: { color: c }, line: { color: c, width: 0 }, objectName: `key_dot_${i}` });
    s.addText(t, { x: x + 0.3, y: 4.72, w: 1.85, h: 0.34, fontSize: 12, color: "CFE3D8", margin: 0, valign: "middle", isTextBox: true, objectName: `key_txt_${i}` });
  });
  s.addNotes("Ekibi ve görev dağılımını tanıtın. Proje: ambalajdaki içerik listesini (metin ya da fotoğraf) okuyup her kelimeyi alerjen, riskli katkı, katkı veya kozmetik hassasiyet yapıcı olarak işaretleyen bir derin öğrenme sistemi. Alttaki dört renk sunum boyunca ve demoda aynı sınıfları temsil ediyor.");
}

// =================== 2. PROBLEM + VERİ ===================
{
  const s = newSlide(SECTIONS[0]);
  s.addText("Problem ve veri seti", { placeholder: "title" });
  // sol: problem
  card(s, 0.5, 1.15, 4.3, 2.25, "problem_card");
  s.addText([
    { text: "Görev", options: { bold: true, color: C.text2, fontSize: 15, breakLine: true } },
    { text: "Serbest metin / OCR çıktısındaki her token'a 9 BIO etiketinden birini ata: 4 varlık tipi × (B, I) + O", options: { fontSize: 14, breakLine: true } },
    { text: "Neden önemli?", options: { bold: true, color: C.text2, fontSize: 15, breakLine: true, paraSpaceBefore: 6 } },
    { text: "\"sodium caseinate\" = süt, \"semolina\" = gluten. Tüketicinin bunu bilmesi beklenemez; alerjide kaçırılan tek bileşen tehlikelidir.", options: { fontSize: 14 } },
  ], { x: 0.7, y: 1.25, w: 3.95, h: 2.05, valign: "top", margin: 0, isTextBox: true, objectName: "problem_text" });
  // sağ: veri istatistikleri — büyük sayılar
  const stats = [["42.000", "ürün (30k gıda + 12k kozmetik)"], ["2,67 M", "kelime-token, ort. 64 / ürün"], ["%82", "token \"O\" sınıfı (dengesiz)"]];
  stats.forEach(([n, l], i) => {
    const y = 1.15 + i * 0.75;
    s.addText(n, { x: 5.1, y, w: 1.7, h: 0.65, fontSize: 30, bold: true, color: C.accent1, fontFace: THEME.headFontFace, margin: 0, valign: "middle", isTextBox: true, objectName: `stat_n_${i}` });
    s.addText(l, { x: 6.85, y, w: 2.65, h: 0.65, fontSize: 14, color: C.text1, margin: 0, valign: "middle", isTextBox: true, objectName: `stat_l_${i}` });
  });
  s.addText([
    { text: "Kaynak: ", options: { bold: true } }, { text: "Open Food Facts + Open Beauty Facts (ODbL). " },
    { text: "Ön işleme: ", options: { bold: true } }, { text: "HTML/vurgu temizliği, İngilizce filtresi, tekrar silme, ≤200 token. " },
    { text: "Ayrım: ", options: { bold: true } }, { text: "alana göre katmanlı %80/10/10 (33.600 / 4.200 / 4.200). " },
    { text: "Etiket: ", options: { bold: true } }, { text: "OFF taksonomisi + AB mevzuatından 5.024 girdili sözlükle zayıf denetim; ayrıca OCR-gürültülü test kopyası." },
  ], { x: 0.5, y: 3.65, w: 9.0, h: 1.35, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "data_text" });
  sectionTag(s, "1 · Problem tanımı");
  s.addNotes("Problem bir dizi etiketleme problemi. Veri: Open Food Facts ve Open Beauty Facts. Token düzeyinde elle etiketli açık veri olmadığı için etiketleri OFF taksonomisi (alerjen ilişkileri, EFSA katkı değerlendirmeleri) ve AB mevzuatından türetilen sözlükle zayıf denetimle ürettik. Gerçek kullanımı ölçmek için test kümesinin OCR hatalarıyla bozulmuş bir kopyasını da oluşturduk; asıl sınav orası.");
}

// =================== 3. LİTERATÜR ===================
{
  const s = newSlide(SECTIONS[1]);
  s.addText("Literatür: kuraldan Transformer'a", { placeholder: "title" });
  const steps = [
    ["Kural / sözlük", "OFF ayrıştırıcı, FoodIE (2019)", "Açıklanabilir, eğitimsiz", "Yazım/OCR hatasına dayanıksız, bağlam yok", HEX.accent6],
    ["CRF", "Lafferty vd. (2001)", "Etiket geçişlerini modeller", "El yapımı öznitelik gerekir", HEX.accent4],
    ["Bi-LSTM(-CRF)", "Lample vd., Ma & Hovy (2016); BuTTER (2020)", "Öznitelik öğrenir, karakter gömmesi", "Çok uzun bağlamda sınırlı", HEX.accent3],
    ["Transformer", "BERT (2019), DistilBERT (2019); FoodNER (2021)", "Ön-eğitim, güçlü bağlamsal temsil", "Hesaplama maliyeti", HEX.accent2],
  ];
  steps.forEach(([t, ref, plus, minus, col], i) => {
    const x = 0.5 + i * 2.3;
    card(s, x, 1.2, 2.1, 3.15, `lit_card_${i}`);
    badge(s, x + 0.15, 1.35, 0.45, col, String(i + 1), `lit_badge_${i}`);
    s.addText(t, { x: x + 0.7, y: 1.35, w: 1.3, h: 0.45, fontSize: 15, bold: true, color: C.text2, margin: 0, valign: "middle", isTextBox: true, objectName: `lit_title_${i}` });
    s.addText(ref, { x: x + 0.15, y: 1.9, w: 1.85, h: 0.6, fontSize: 11, italic: true, color: C.accent6, margin: 0, valign: "top", isTextBox: true, objectName: `lit_ref_${i}` });
    s.addText([
      { text: "+ " + plus, options: { color: "2E7D4F", breakLine: true } },
      { text: "− " + minus, options: { color: "B23A1E", paraSpaceBefore: 6 } },
    ], { x: x + 0.15, y: 2.55, w: 1.85, h: 1.7, fontSize: 13, margin: 0, valign: "top", isTextBox: true, objectName: `lit_pm_${i}` });
  });
  s.addText("Biz dördünü de aynı veri ve aynı OCR veri artırmasıyla karşılaştırdık. Gürültü dayanıklılığı fikri: NAT, Namysl vd. (ACL 2020).", {
    x: 0.5, y: 4.5, w: 9.0, h: 0.55, fontSize: 14, color: C.text1, margin: 0, isTextBox: true, objectName: "lit_note" });
  sectionTag(s, "2 · Yapılan çalışmalar");
  s.addNotes("Gıda bilgi çıkarımında ilk çalışmalar kural tabanlı (FoodIE, OFF'un kendi ayrıştırıcısı). Klasik ML'de CRF standarttır. Derin öğrenmede BiLSTM-CRF ve karakter gömmeli varyantlar NER'de çığır açtı; gıda alanında BuTTER bunu uyguladı. Son olarak BERT tabanlı FoodNER. Mevcut çalışmalar yalnızca gıda adını buluyor, risk sınıfı vermiyor ve OCR gürültüsünü test etmiyor; biz bu iki boşluğu hedefledik.");
}

// =================== 4. NEDEN BU MİMARİ ===================
{
  const s = newSlide(SECTIONS[1]);
  s.addText("Neden çift yönlü bağlam ve dikkat?", { placeholder: "title" });
  const ex = [
    ["sodium chloride", null, "tuz — zararsız"],
    ["sodium laureth sulfate", HEX.accent5, "tahriş edici yüzey aktif"],
    ["sodium nitrite", HEX.accent2, "riskli katkı (E250)"],
    ["butter", HEX.accent3, "süt alerjeni"],
    ["cocoa butter", null, "alerjen değil"],
    ["coconut milk", null, "alerjen değil"],
  ];
  ex.forEach(([t, col, d], i) => {
    const y = 1.2 + i * 0.52;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y, w: 2.6, h: 0.42, rectRadius: 0.06, fill: { color: col || "E2E8E4" }, line: { color: col || "E2E8E4", width: 0 }, objectName: `ex_pill_${i}` });
    s.addText(t, { x: 0.5, y, w: 2.6, h: 0.42, fontSize: 14, bold: true, color: col ? HEX.lt1 : HEX.dk1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `ex_txt_${i}` });
    s.addText("→ " + d, { x: 3.25, y, w: 2.0, h: 0.42, fontSize: 13, color: C.text1, valign: "middle", margin: 0, isTextBox: true, objectName: `ex_desc_${i}` });
  });
  card(s, 5.55, 1.2, 3.95, 3.05, "why_card");
  s.addText([
    { text: "Aynı kelime, komşusuna göre farklı sınıf", options: { bold: true, color: C.text2, fontSize: 15, breakLine: true } },
    { text: "Bi-LSTM: sol + sağ bağlam birlikte", options: { bullet: true, breakLine: true, paraSpaceBefore: 6 } },
    { text: "Self-attention: \"lecithin\" → \"soy\" gibi uzak ilişkiler", options: { bullet: true, breakLine: true } },
    { text: "Karakter-CNN / WordPiece: OCR'dan bozulmuş, sözlükte olmayan kelimeler", options: { bullet: true, breakLine: true } },
    { text: "Tek kelimeye bakan sınıflandırıcı bu ayrımları yapamaz", options: { bullet: true } },
  ], { x: 5.75, y: 1.3, w: 3.6, h: 2.85, fontSize: 14, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 4, isTextBox: true, objectName: "why_text" });
  sectionTag(s, "2 · Bilimsel gerekçe");
  s.addNotes("Bilimsel gerekçe: kimyasal adlar tek başına değil, yanındaki terimlerle anlam kazanır. 'sodium' kelimesi tuz, tahriş edici sülfat veya nitrit olabilir. 'butter' alerjendir ama 'cocoa butter' değildir. Bu yüzden çift yönlü dizi modeli ve dikkat mekanizması seçtik. OCR'dan bozulmuş kelimeler için karakter düzeyi (CNN) ya da alt-kelime (WordPiece) temsili şart.");
}

// =================== 5. MİMARİ ===================
{
  const s = newSlide(SECTIONS[2]);
  s.addText("Mimari: iki derin model", { placeholder: "title" });
  // Bi-LSTM akış şeması (dikey bloklar)
  s.addText("Bi-LSTM + Self-Attention (3,8 M parametre)", { x: 0.5, y: 1.1, w: 4.5, h: 0.35, fontSize: 15, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "arch1_title" });
  const blocks = [
    ["Kelime gömmesi 128  ⊕  Karakter-CNN 64", HEX.accent6],
    ["2 katman Bi-LSTM (2 × 192)", HEX.accent3],
    ["Multi-Head Self-Attention (4 baş) + artık + LayerNorm", HEX.accent4],
    ["Lineer → 9 BIO etiketi (softmax)", HEX.accent2],
  ];
  blocks.forEach(([t, c], i) => {
    const y = 1.55 + i * 0.72;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y, w: 4.4, h: 0.5, rectRadius: 0.06, fill: { color: c }, line: { color: c, width: 0 }, objectName: `arch_block_${i}` });
    s.addText(t, { x: 0.5, y, w: 4.4, h: 0.5, fontSize: 13, bold: true, color: HEX.lt1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `arch_text_${i}` });
    if (i < blocks.length - 1) s.addShape(pres.shapes.DOWN_ARROW, { x: 2.58, y: y + 0.53, w: 0.24, h: 0.17, fill: { color: "B7C4BC" }, line: { color: "B7C4BC", width: 0 }, objectName: `arch_arrow_${i}` });
  });
  // DistilBERT kartı
  card(s, 5.3, 1.1, 4.2, 3.4, "bert_card");
  s.addText([
    { text: "DistilBERT ince ayarı (66 M)", options: { bold: true, color: C.text2, fontSize: 15, breakLine: true } },
    { text: "distilbert-base-uncased, 6 Transformer katmanı", options: { bullet: true, breakLine: true, paraSpaceBefore: 6 } },
    { text: "Üstüne token sınıflandırma başlığı (768 → 9)", options: { bullet: true, breakLine: true } },
    { text: "WordPiece hizalama: kelimenin yalnızca ilk alt-parçası etiketlenir, diğerleri kayıpta -100", options: { bullet: true, breakLine: true } },
    { text: "Uzun listeler: 100 kelimelik kayan pencere", options: { bullet: true, breakLine: true } },
    { text: "Karşılaştırma modelleri", options: { bold: true, color: C.text2, fontSize: 15, breakLine: true, paraSpaceBefore: 10 } },
    { text: "Sözlük (longest-match) ve linear-chain CRF (ek/önek + komşu kelime öznitelikleri)", options: { bullet: true } },
  ], { x: 5.5, y: 1.2, w: 3.85, h: 3.2, fontSize: 13, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 3, isTextBox: true, objectName: "bert_text" });
  sectionTag(s, "3 · Kendi çözümümüz");
  s.addNotes("Birinci model: kelime gömmesi ile karakter CNN çıktısını birleştiriyoruz. Karakter CNN, 'SODlUM' gibi sözlükte olmayan kelimelerden de bilgi çıkarır. Bunu 2 katmanlı Bi-LSTM, ardından 4 başlı self-attention izliyor; dikkat ağırlıkları demoda açıklanabilirlik için gösteriliyor. İkinci model DistilBERT'in token sınıflandırma için ince ayarı. Karşılaştırma için sözlük ve CRF kullandık.");
}

// =================== 6. EĞİTİM ===================
{
  const s = newSlide(SECTIONS[2]);
  s.addText("Eğitim süreci ve hiperparametreler", { placeholder: "title" });
  const H = { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, fontSize: 12 };
  const c = { fontSize: 12, color: HEX.dk1 };
  const rows = [
    ["", "Bi-LSTM + Attn", "DistilBERT"],
    ["Kayıp", "Cross-entropy (padding hariç)", "Cross-entropy"],
    ["Optimizasyon", "AdamW, OneCycle maks. 2e-3", "AdamW 5e-5, %6 ısınma + doğrusal"],
    ["Batch / epoch", "64 / 10", "32 / 3 (3.150 adım)"],
    ["Düzenlileştirme", "Dropout 0,3 · grad. kırpma 5 · kelime düşürme %5", "Grad. kırpma 1,0 · wd 0,01"],
    ["Veri artırma", "Örneklerin %35'ine OCR gürültüsü", "Aynı"],
    ["Model seçimi", "En iyi doğrulama entity-F1", "En iyi doğrulama entity-F1"],
    ["Donanım", "Colab T4 · ~52 sn/epoch", "Colab T4"],
  ].map((r, i) => r.map((t, j) => ({ text: t, options: i === 0 ? H : j === 0 ? { ...c, bold: true } : { ...c, fill: { color: i % 2 ? "FFFFFF" : HEX.lt2 } } })));
  s.addTable(rows, { x: 0.5, y: 1.1, w: 9.0, colW: [1.6, 3.9, 3.5], rowH: 0.3, border: { type: "solid", color: "D5DED8", pt: 0.5 }, objectName: "hyper_table" });
  s.addImage({ path: img("outputs/figures/training_curves.png"), x: 0.75, y: 3.6, w: 6.0, h: 1.5, objectName: "curves_img", altText: "Bi-LSTM kayıp ve doğrulama F1, DistilBERT eğitim kaybı" });
  s.addText("Doğrulama kaybının eğitimden düşük olması beklenen: eğitimde dropout + OCR gürültüsü var, doğrulamada yok.", {
    x: 6.95, y: 3.65, w: 2.55, h: 1.4, fontSize: 12, italic: true, color: C.accent6, margin: 0, valign: "middle", isTextBox: true, objectName: "curves_note" });
  sectionTag(s, "3 · Eğitim süreci");
  s.addNotes("Kayıp: cross-entropy. OCR veri artırma kilit nokta: her batch'te örneklerin %35'i rastgele karakter hatalarıyla bozuluyor; model temiz ve bozuk yazımı aynı etikete bağlamayı öğreniyor. Bi-LSTM 10 epoch'ta doğrulama F1 0,991'e ulaştı ve 7. epoch'tan sonra plato yaptı. DistilBERT'in kaybı ilk epoch'ta hızla düşüyor.");
}

// =================== 7. SONUÇLAR ===================
{
  const s = newSlide(SECTIONS[3]);
  s.addText("Sonuçlar: model karşılaştırması", { placeholder: "title" });
  const models = Object.keys(R);
  const labels = models.map((m) => m.replace(" (baseline)", ""));
  s.addChart(pres.charts.BAR, [
    { name: "Temiz test", labels, values: models.map((m) => R[m].test.f1) },
    { name: "OCR-gürültülü test", labels, values: models.map((m) => R[m].test_ocr.f1) },
  ], {
    x: 0.5, y: 1.1, w: 5.9, h: 3.95, barDir: "col", barGapWidthPct: 60,
    chartColors: [HEX.dk2, HEX.accent3], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000",
    dataLabelFontSize: 10, dataLabelFontFace: "+mn-lt", dataLabelColor: HEX.dk1,
    valAxisMinVal: 0.8, valAxisMaxVal: 1.02, valAxisLabelFormatCode: "0.00", valAxisLabelFontSize: 10, catAxisLabelFontSize: 11,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent6,
    valGridLine: { color: "E2E8E4", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt",
    showTitle: true, title: "Varlık düzeyinde F1 (seqeval, exact span)", titleFontSize: 13, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
    objectName: "f1_chart",
  });
  const b = R["DistilBERT"].test_ocr.f1, d = R["Sözlük (baseline)"].test_ocr;
  const callouts = [
    [f3(b), "DistilBERT, OCR testinde en iyi F1", HEX.accent2],
    ["+" + ((b - d.f1) * 100).toFixed(1).replace(".", ",") + " puan", "sözlüğe göre kazanım (sözlük recall " + f3(d.recall) + ")", HEX.accent1],
    [f3(R["Bi-LSTM+Attn"].test.f1), "Bi-LSTM temiz testte, öğrenen modeller arasında en iyi", HEX.accent4],
  ];
  callouts.forEach(([n, l, col], i) => {
    const y = 1.15 + i * 1.3;
    card(s, 6.65, y, 2.85, 1.15, `callout_card_${i}`);
    s.addText(n, { x: 6.8, y: y + 0.08, w: 2.6, h: 0.55, fontSize: 26, bold: true, color: col, fontFace: THEME.headFontFace, margin: 0, valign: "middle", isTextBox: true, objectName: `callout_n_${i}` });
    s.addText(l, { x: 6.8, y: y + 0.62, w: 2.6, h: 0.48, fontSize: 12, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: `callout_l_${i}` });
  });
  sectionTag(s, "4 · Elde edilen sonuçlar");
  s.addNotes("Temiz testte sözlük 1,0 alır çünkü etiketleri kendisi üretti; bu satır modellerin etiketleme fonksiyonunu ne kadar iyi öğrendiğini gösterir. Asıl karşılaştırma OCR-gürültülü test: sözlük bozuk kelimeleri tanıyamadığı için recall'ı 0,77'ye düşüyor. DistilBERT 0,970 ile en iyi; Bi-LSTM 0,956, CRF 0,949. Bi-LSTM 17 kat küçük ve 20 kat hızlı olduğu için mobil senaryo için iyi bir alternatif.");
}

// =================== 8. HATA ANALİZİ ===================
{
  const s = newSlide(SECTIONS[3]);
  s.addText("Sınıf bazında başarım ve hata analizi", { placeholder: "title" });
  const types = ["ALLERGEN", "RISKY_ADD", "ADDITIVE", "COSMETIC"];
  const tl = ["Alerjen", "Riskli katkı", "Katkı", "Kozmetik"];
  const models = Object.keys(R);
  s.addChart(pres.charts.BAR, models.map((m) => ({ name: m.replace(" (baseline)", ""), labels: tl, values: types.map((t) => R[m].test_ocr.report[t]["f1-score"]) })), {
    x: 0.5, y: 1.1, w: 4.6, h: 3.95, barDir: "col", barGapWidthPct: 40,
    chartColors: [HEX.accent6, HEX.accent4, HEX.accent3, HEX.accent2],
    valAxisMinVal: 0.8, valAxisMaxVal: 1.0, valAxisLabelFormatCode: "0.00", valAxisLabelFontSize: 10, catAxisLabelFontSize: 11,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent6,
    valGridLine: { color: "E2E8E4", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 10, legendFontFace: "+mn-lt",
    showTitle: true, title: "OCR-gürültülü testte sınıf bazında F1", titleFontSize: 13, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
    objectName: "type_chart",
  });
  const errs = [
    ["Model öğretmenini geçiyor", "Ham veride zaten hatalı \"STEROYL LACTYLATE\", \"belached flour\" gibi ifadeleri model buldu, sözlük kaçırdı → \"yanlış alarm\" sayıldı."],
    ["Sınır hataları", "\"sesame\" ↔ \"sesame seeds\": exact-match bunu tam hata sayar."],
    ["Ağır bozulmuş kısa kelimeler", "\"arfum\", \"(arrageenan\", \"TARsA GM\" kaçırılıyor."],
    ["Bağımsız kontrol", "OFF'un ürün alerjen etiketlerine göre recall 0,83–0,89; referans eksik girildiği için precision ≈ 0,41."],
  ];
  errs.forEach(([t, d], i) => {
    const y = 1.1 + i * 0.98;
    badge(s, 5.35, y + 0.05, 0.4, [HEX.accent1, HEX.accent4, HEX.accent2, HEX.accent3][i], String(i + 1), `err_badge_${i}`);
    s.addText([
      { text: t, options: { bold: true, color: C.text2, fontSize: 14, breakLine: true } },
      { text: d, options: { fontSize: 12, color: C.text1 } },
    ], { x: 5.9, y, w: 3.6, h: 0.92, margin: 0, valign: "top", isTextBox: true, objectName: `err_text_${i}` });
  });
  sectionTag(s, "4 · Hata analizi");
  s.addNotes("DistilBERT bütün sınıflarda en iyi; en büyük fark alerjen sınıfında (CRF 0,936'ya karşı 0,962). Hata analizinde ilginç bulgu: 'yanlış alarm'ların bir kısmı aslında doğru; ham veride zaten yazım hatalı olan bileşenleri sözlük kaçırmış, model bulmuş. Yani zayıf etiketle ölçülen precision gerçek başarımın alt sınırı. Ürün düzeyinde OFF topluluğunun girdiği alerjenlerle karşılaştırınca recall yaklaşık 0,87. Precision düşük çünkü topluluk çoğu zaman sadece baskın alerjeni giriyor. Alerji uygulamasında kaçırmamak daha önemli. Ayrıca rafine soya yağı AB'de alerjen etiketinden muaf; bu, gelecekte düzeltilecek bir alan bilgisi eksiği.");
}

// =================== 9. DEMO ===================
{
  const s = newSlide(SECTIONS[4]);
  s.addText("Canlı demo: Gradio arayüzü", { placeholder: "title" });
  s.addImage({ path: img("docs/img/demo_screenshot.jpg"), x: 0.5, y: 1.1, w: 5.2, h: 3.9, objectName: "demo_img", altText: "Gradio demo ekran görüntüsü: Doritos ambalaj fotoğrafı OCR ile okunmuş; risk kartı Orta, süt için kişisel uyarı ve bulunan alerjenler" });
  s.addText([
    { text: "Girdi", options: { bold: true, color: C.text2, fontSize: 15, breakLine: true } },
    { text: "Metin yapıştır veya ambalaj fotoğrafı yükle (EasyOCR)", options: { bullet: true, breakLine: true } },
    { text: "8 hazır ürün fotoğrafı: tek tıkla OCR", options: { bullet: true, breakLine: true } },
    { text: "Model seç: DistilBERT / Bi-LSTM / Sözlük", options: { bullet: true, breakLine: true } },
    { text: "Kendi alerjilerini işaretle", options: { bullet: true, breakLine: true } },
    { text: "Çıktı", options: { bold: true, color: C.text2, fontSize: 15, breakLine: true, paraSpaceBefore: 8 } },
    { text: "Renkli risk kartı (0–100) ve kişisel uyarı", options: { bullet: true, breakLine: true } },
    { text: "14 alerjen grubu özeti + renkli vurgulu içerik", options: { bullet: true, breakLine: true } },
    { text: "Bulgu tablosu: E-kodu, EFSA gerekçesi, kozmetik açıklaması, model güveni", options: { bullet: true, breakLine: true } },
    { text: "Bi-LSTM dikkat haritası (açıklanabilirlik)", options: { bullet: true } },
  ], { x: 5.95, y: 1.1, w: 3.55, h: 3.9, fontSize: 13, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 3, isTextBox: true, objectName: "demo_features" });
  sectionTag(s, "5 · Demo");
  s.addNotes("Canlı demoya geçin: python app/app.py, tarayıcıda 127.0.0.1:7860. Önce hazır fotoğraflardan Doritos'a tıklayın, süt kutusunu işaretleyip Analiz et deyin: OCR metni bozuk okusa da (ButgeRMLK, Gheese) model süt alerjenini buluyor ve kişisel uyarı veriyor. Sonra Ranch fotoğrafıyla yumurta uyarısını, el kremiyle kozmetik parfüm alerjenlerini gösterin. Son olarak OCR hatalı örnek metni DistilBERT ve Sözlük ile çalıştırıp farkı, 'Coconut milk' örneğiyle bağlamın etkisini gösterin. Bi-LSTM seçilince alttaki dikkat haritası açılabilir.");
}

// =================== 10. DEMO KARŞILAŞTIRMA + SONUÇ ===================
{
  const s = newSlide(SECTIONS[4], "KAPAK");
  s.addText("Aynı OCR hatalı metin, üç model", { placeholder: "title" });
  s.addText("Girdi: \"WHEAT FL0UR, … SKIM MlLK, COCOA BUTTER, EGG YOLKS, SODlUM BENZ0ATE, RED 40, M0NOSODIUM GLUTAMATE, ASPARTAME, PEANTS.\"", {
    x: 0.6, y: 1.25, w: 8.8, h: 0.5, fontSize: 13, italic: true, color: "CFE3D8", margin: 0, isTextBox: true, objectName: "demo_input" });
  const H = { bold: true, color: HEX.dk2, fill: { color: "CFE3D8" }, fontSize: 13 };
  const ok = { color: HEX.lt1, fontSize: 13 }, bad = { color: "F7B39F", fontSize: 13 };
  s.addTable([
    [{ text: "Bileşen (OCR)", options: H }, { text: "Sözlük", options: H }, { text: "Bi-LSTM", options: H }, { text: "DistilBERT", options: H }],
    [{ text: "SKIM MlLK", options: ok }, { text: "kaçırdı", options: bad }, { text: "süt ✓", options: ok }, { text: "süt ✓", options: ok }],
    [{ text: "SODlUM BENZ0ATE", options: ok }, { text: "kaçırdı", options: bad }, { text: "katkı (alt tip yanlış)", options: bad }, { text: "riskli katkı ✓", options: ok }],
    [{ text: "M0NOSODIUM GLUTAMATE", options: ok }, { text: "kaçırdı", options: bad }, { text: "riskli katkı ✓", options: ok }, { text: "riskli katkı ✓", options: ok }],
    [{ text: "PEANTS", options: ok }, { text: "kaçırdı", options: bad }, { text: "kaçırdı", options: bad }, { text: "yer fıstığı ✓", options: ok }],
  ], { x: 0.6, y: 1.85, w: 8.8, colW: [2.8, 1.6, 2.2, 2.2], rowH: 0.34, border: { type: "solid", color: "3E6B58", pt: 0.75 }, objectName: "demo_table" });
  s.addText([
    { text: "Sonuç: ", options: { bold: true, color: HEX.accent3 } },
    { text: "Bağlam + alt-kelime temsili, gerçek dünya (OCR) koşullarında kural tabanlı yaklaşımdan belirgin şekilde daha güvenilir. ", options: { color: HEX.lt1 } },
    { text: "Gelecek: ", options: { bold: true, color: HEX.accent3 } },
    { text: "elle etiketli altın test kümesi, Türkçe (BERTurk), \"may contain\" sınıfı, rafine yağ muafiyeti.", options: { color: HEX.lt1 } },
  ], { x: 0.6, y: 3.75, w: 8.8, h: 0.9, fontSize: 14, margin: 0, valign: "top", isTextBox: true, objectName: "conclusion" });
  s.addText("github.com/akarsli/deep-learning-proje", { x: 0.6, y: 4.85, w: 8.8, h: 0.35, fontSize: 12, color: "CFE3D8", margin: 0, isTextBox: true, objectName: "repo_link" });
  s.addNotes("Demo sonucunu özetleyen slayt: aynı OCR hatalı metinde sözlük dört bileşenin dördünü de kaçırıyor; Bi-LSTM ikisini doğru, birini yanlış alt tiple buluyor; DistilBERT dördünü de doğru buluyor. Kapanış: kod, veri ve modeller GitHub'da tekrar üretilebilir şekilde duruyor. Soruları alın.");
}

(async () => {
  const out = path.join(ROOT, "docs/sunum.pptx");
  await pres.writeFile({ fileName: out });
  const { applyTheme } = require(process.env.APPLY_THEME);
  await applyTheme(out, THEME);
  console.log("yazıldı:", out);
})();
