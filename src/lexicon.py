"""Open Food Facts taksonomilerinden + literatürden derlenen risk sözlüğü.

Sözlük, eğitim verisi için *zayıf (silver) etiket* üretmekte ve
kural-tabanlı karşılaştırma modeli (baseline) olarak kullanılmaktadır.

Varlık (entity) tipleri:
    ALLERGEN   : AB 1169/2011 Ek-II'deki 14 ana alerjen grubu ve türevleri
    RISKY_ADD  : EFSA aşırı maruziyet riski "high/moderate" olan veya ANSES'in
                 "ilgi duyulan katkı" listesindeki katkı maddeleri
    ADDITIVE   : Diğer E-kodlu katkı maddeleri (düşük/bilinmeyen risk)
    COSMETIC   : Kozmetikte bilinen tahriş edici / hassasiyet yapıcı /
                 endokrin bozucu şüphesi olan bileşenler (AB 26 parfüm alerjeni dahil)
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

ENTITY_TYPES = ["ALLERGEN", "RISKY_ADD", "ADDITIVE", "COSMETIC"]
LABELS = ["O"] + [f"{p}-{t}" for t in ENTITY_TYPES for p in ("B", "I")]
LABEL2ID = {l: i for i, l in enumerate(LABELS)}

EU14 = {
    "en:gluten": "gluten", "en:crustaceans": "kabuklular", "en:eggs": "yumurta",
    "en:fish": "balık", "en:peanuts": "yer fıstığı", "en:soybeans": "soya",
    "en:milk": "süt", "en:nuts": "sert kabuklu yemiş", "en:celery": "kereviz",
    "en:mustard": "hardal", "en:sesame-seeds": "susam",
    "en:sulphur-dioxide-and-sulphites": "sülfitler", "en:lupin": "acı bakla (lupin)",
    "en:molluscs": "yumuşakçalar",
}

# Taksonomide eksik kalan sık İngilizce yazımlar
MANUAL_ALLERGENS = {
    "en:gluten": ["wheat", "wheat flour", "barley", "rye", "oats", "oat", "spelt", "malt",
                  "barley malt", "semolina", "durum wheat", "couscous", "bulgur", "seitan",
                  "enriched flour", "enriched wheat flour", "bleached flour", "kamut",
                  "triticale", "farro", "wheat gluten", "vital wheat gluten", "malt extract",
                  "malted barley flour", "graham flour", "breadcrumbs", "bread crumbs"],
    "en:milk": ["milk", "butter", "cream", "cheese", "whey", "casein", "caseinate",
                "sodium caseinate", "lactose", "yogurt", "yoghurt", "buttermilk", "ghee",
                "skim milk", "skimmed milk", "whole milk", "milk powder", "nonfat milk",
                "whey protein", "whey powder", "milk solids", "milkfat", "milk fat",
                "butterfat", "curd", "lactoglobulin", "lactalbumin", "sour cream",
                "condensed milk", "evaporated milk", "kefir", "mozzarella", "parmesan",
                "cheddar", "ricotta", "custard"],
    "en:eggs": ["egg", "eggs", "egg yolk", "egg white", "albumin", "egg powder",
                "whole egg", "dried egg", "mayonnaise", "lysozyme", "ovalbumin"],
    "en:soybeans": ["soy", "soya", "soybean", "soybeans", "soy lecithin", "soya lecithin",
                    "soybean oil", "soy protein isolate", "edamame", "miso", "tofu"],
    "en:peanuts": ["peanut", "peanuts", "groundnut", "groundnuts", "peanut butter",
                   "peanut flour", "arachis oil"],
    "en:nuts": ["almond", "almonds", "hazelnut", "hazelnuts", "walnut", "walnuts",
                "cashew", "cashews", "pecan", "pecans", "pistachio", "pistachios",
                "macadamia", "macadamia nuts", "brazil nut", "brazil nuts", "nuts",
                "tree nuts", "praline", "marzipan", "nougat", "almond flour"],
    "en:fish": ["fish", "anchovy", "anchovies", "tuna", "salmon", "cod", "sardine",
                "sardines", "mackerel", "fish oil", "fish sauce", "haddock", "pollock"],
    "en:crustaceans": ["shrimp", "prawn", "prawns", "crab", "lobster", "crayfish",
                       "krill", "shrimps"],
    "en:molluscs": ["mussel", "mussels", "oyster", "oysters", "squid", "octopus",
                    "clam", "clams", "scallop", "scallops", "snail", "mollusc", "molluscs"],
    "en:celery": ["celery", "celeriac", "celery seed", "celery powder", "celery salt"],
    "en:mustard": ["mustard", "mustard seed", "mustard seeds", "mustard flour",
                   "mustard powder", "mustard oil"],
    "en:sesame-seeds": ["sesame", "sesame seed", "sesame seeds", "sesame oil", "tahini",
                        "tahina", "sesame paste"],
    "en:sulphur-dioxide-and-sulphites": [
        "sulphites", "sulfites", "sulphite", "sulfite", "sulphur dioxide", "sulfur dioxide",
        "sodium metabisulfite", "sodium metabisulphite", "potassium metabisulfite",
        "potassium metabisulphite", "sodium bisulfite", "sodium sulfite"],
    "en:lupin": ["lupin", "lupine", "lupin flour", "lupin bean"],
}

# EFSA aşırı maruziyet listesine ek olarak literatürde tartışmalı katkılar:
# Southampton çalışması renklendiricileri (McCann vd., Lancet 2007), E171 (AB'de 2022
# yasaklandı), nitrit/nitratlar (IARC Grup 1 işlenmiş et), BHA/BHT/TBHQ,
# aspartam (IARC 2B, 2023), karragenan, potasyum bromat, fosforik asit
CONCERN_ADDITIVES = {
    "e102", "e104", "e110", "e122", "e124", "e129", "e171", "e249", "e250", "e251",
    "e252", "e319", "e320", "e321", "e951", "e950", "e954", "e407", "e924", "e338",
    "e211", "e621", "e127", "e133", "e150d", "e173", "e220", "e223", "e466", "e433",
}

# ABD etiketlerinde sık görülen katkı adları -> E-kodu
ADDITIVE_SYNONYMS = {
    "red 40": "e129", "red no. 40": "e129", "fd&c red 40": "e129", "red 40 lake": "e129",
    "fd&c red no. 40": "e129", "allura red ac": "e129",
    "yellow 5": "e102", "yellow no. 5": "e102", "fd&c yellow 5": "e102", "yellow 5 lake": "e102",
    "fd&c yellow no. 5": "e102", "tartrazine": "e102",
    "yellow 6": "e110", "yellow no. 6": "e110", "fd&c yellow 6": "e110", "yellow 6 lake": "e110",
    "fd&c yellow no. 6": "e110",
    "blue 1": "e133", "blue no. 1": "e133", "fd&c blue 1": "e133", "blue 1 lake": "e133",
    "blue 2": "e132", "blue 2 lake": "e132", "red 3": "e127", "red no. 3": "e127",
    "caramel color": "e150d", "caramel colour": "e150d", "titanium dioxide": "e171",
    "msg": "e621", "monosodium glutamate": "e621", "datem": "e472e",
    "mono and diglycerides": "e471", "mono - and diglycerides": "e471",
    "mono- and diglycerides": "e471", "monoglycerides": "e471", "diglycerides": "e471",
    "sodium stearoyl lactylate": "e481", "calcium stearoyl lactylate": "e482",
    "sodium benzoate": "e211", "potassium sorbate": "e202", "sorbic acid": "e200",
    "carrageenan": "e407", "xanthan gum": "e415", "guar gum": "e412",
    "locust bean gum": "e410", "gellan gum": "e418", "gum arabic": "e414",
    "soy lecithin": "e322", "lecithin": "e322", "sunflower lecithin": "e322",
    "citric acid": "e330", "ascorbic acid": "e300", "phosphoric acid": "e338",
    "sodium nitrite": "e250", "sodium nitrate": "e251", "potassium nitrate": "e252",
    "bha": "e320", "bht": "e321", "tbhq": "e319", "aspartame": "e951",
    "acesulfame potassium": "e950", "acesulfame k": "e950", "acesulfame-k": "e950",
    "sucralose": "e955", "saccharin": "e954", "potassium bromate": "e924",
    "sodium phosphate": "e339", "disodium phosphate": "e339", "trisodium phosphate": "e339",
    "sodium acid pyrophosphate": "e450", "sodium aluminum phosphate": "e541",
    "calcium propionate": "e282", "sodium erythorbate": "e316", "polysorbate 80": "e433",
    "polysorbate 60": "e435", "cellulose gum": "e466", "carboxymethylcellulose": "e466",
    "pectin": "e440", "agar": "e406", "sodium alginate": "e401", "calcium sulfate": "e516",
    "calcium carbonate": "e170", "sodium bicarbonate": "e500", "silicon dioxide": "e551",
    "disodium inosinate": "e631", "disodium guanylate": "e627", "annatto": "e160b",
}

# Bağlam örneği: bu ifadeler alerjen DEĞİLDİR (ör. "coconut milk", "cocoa butter")
NEGATIVE_PHRASES = [
    "coconut milk", "coconut cream", "cocoa butter", "shea butter", "peanut-free",
    "nut-free", "gluten-free", "gluten free", "dairy-free", "dairy free", "milk-free",
    "egg-free", "butternut", "butternut squash", "nutmeg", "coconut", "water chestnut",
    "cream of tartar", "buckwheat", "rice milk", "oat-free", "mango butter",
    "almond milk flavour", "fish-free", "apple butter", "nut butter-free",
    "cocoa butter equivalent", "kokum butter", "cupuacu butter", "murumuru butter",
    "tucuma butter", "illipe butter", "sal butter", "creamer", "ice cream flavour",
    "salt", "soya-free", "soy-free", "sesame-free", "mustard-free",
]

# Kozmetik: tahriş edici, hassasiyet yapan, endokrin bozucu şüphesi taşıyanlar
# Kaynaklar: AB Kozmetik Tüzüğü 1223/2009 Ek-III (26 parfüm alerjeni),
# SCCS görüşleri, EWG Skin Deep, Contact Dermatitis literatürü
COSMETIC_TERMS = [
    # sülfat yüzey aktifleri
    "sodium lauryl sulfate", "sodium laureth sulfate", "ammonium lauryl sulfate",
    "ammonium laureth sulfate", "sodium lauryl sulphate", "sodium laureth sulphate",
    "sodium coco sulfate", "tea-lauryl sulfate",
    # parabenler
    "methylparaben", "ethylparaben", "propylparaben", "butylparaben", "isobutylparaben",
    "isopropylparaben", "benzylparaben",
    # formaldehit salıcılar
    "formaldehyde", "dmdm hydantoin", "imidazolidinyl urea", "diazolidinyl urea",
    "quaternium-15", "bronopol", "2-bromo-2-nitropropane-1,3-diol",
    "sodium hydroxymethylglycinate", "methenamine",
    # izotiyazolinonlar
    "methylisothiazolinone", "methylchloroisothiazolinone", "benzisothiazolinone",
    "octylisothiazolinone",
    # diğer koruyucular
    "phenoxyethanol", "triclosan", "triclocarban", "chlorphenesin",
    "iodopropynyl butylcarbamate",
    # UV filtreleri
    "oxybenzone", "benzophenone-3", "benzophenone", "octinoxate",
    "ethylhexyl methoxycinnamate", "homosalate", "octocrylene", "avobenzone",
    "4-methylbenzylidene camphor",
    # antioksidan / diğer
    "bha", "bht", "butylated hydroxyanisole", "butylated hydroxytoluene",
    "hydroquinone", "coal tar", "resorcinol", "p-phenylenediamine", "toluene",
    "dibutyl phthalate", "diethyl phthalate", "phthalate", "triethanolamine",
    "diethanolamine", "cocamide dea", "cocamidopropyl betaine", "propylene glycol",
    "polyethylene glycol", "peg-4", "peg-8", "peg-40", "peg-100 stearate",
    "cyclopentasiloxane", "cyclotetrasiloxane", "cyclomethicone", "lanolin",
    "isopropyl myristate", "alcohol denat", "talc", "mineral oil", "paraffinum liquidum",
    "petrolatum", "retinyl palmitate", "lead acetate", "thimerosal",
    # parfüm ve AB 26 parfüm alerjeni
    "fragrance", "parfum", "perfume",
    "amyl cinnamal", "amylcinnamyl alcohol", "anise alcohol", "benzyl alcohol",
    "benzyl benzoate", "benzyl cinnamate", "benzyl salicylate", "cinnamal",
    "cinnamyl alcohol", "citral", "citronellol", "coumarin", "eugenol", "farnesol",
    "geraniol", "hexyl cinnamal", "hydroxycitronellal",
    "hydroxyisohexyl 3-cyclohexene carboxaldehyde", "isoeugenol", "limonene", "linalool",
    "methyl 2-octynoate", "alpha-isomethyl ionone", "butylphenyl methylpropional",
    "evernia prunastri extract", "evernia furfuracea extract", "oakmoss extract",
]

_TOKEN_RE = re.compile(r"[A-Za-z0-9À-ɏ]+(?:['’][A-Za-z]+)?|[^\sA-Za-z0-9À-ɏ]")


def tokenize(text: str):
    """Kelime-seviyesi tokenizasyon; (token, başlangıç, bitiş) döner."""
    return [(m.group(), m.start(), m.end()) for m in _TOKEN_RE.finditer(text)]


def norm_tokens(phrase: str):
    return tuple(t.lower() for t, _, _ in tokenize(phrase))


def _ingredient_allergens(ing: dict) -> dict:
    """Allerjen bilgisini taksonomi ağacında çocuk düğümlere yayar."""
    direct = {k: v["allergens"]["en"] for k, v in ing.items() if "allergens" in v}
    out = {}

    def walk(node, allergen, seen):
        if node in seen or node not in ing:
            return
        seen.add(node)
        if node in out and out[node] != allergen:
            return
        out[node] = allergen
        for ch in ing[node].get("children", []):
            walk(ch, allergen, seen)

    for k, a in direct.items():
        if a in EU14:
            walk(k, a, set())
    return out


def build_lexicon():
    """{token_tuple: (entity_type, meta)} sözlüğünü döndürür."""
    add = json.loads((RAW / "additives.json").read_text())
    ing = json.loads((RAW / "ingredients.json").read_text())
    lex: dict[tuple, tuple] = {}
    metas_by_code: dict[str, tuple] = {}

    def put(phrase, etype, meta, override=False):
        key = norm_tokens(phrase)
        if not key or len(key) > 8:
            return
        if override or key not in lex:
            lex[key] = (etype, meta)

    # 1) Katkı maddeleri (E-kodları ve İngilizce adları)
    for k, v in add.items():
        if not k.startswith("en:e") or "en" not in v.get("name", {}):
            continue
        code = k[3:]  # e250, e322i ...
        risk = v.get("efsa_evaluation_overexposure_risk", {}).get("en")
        m = re.match(r"e\d+[a-z]?", code)
        base = m.group() if m else code
        etype = ("RISKY_ADD" if risk in ("en:high", "en:moderate") or base in CONCERN_ADDITIVES
                 else "ADDITIVE")
        name_en = v["name"]["en"]
        pretty = name_en.split(" - ", 1)[1] if " - " in name_en else ""
        reason = ("EFSA aşırı maruziyet: " + risk.split(":")[1] if risk in ("en:high", "en:moderate")
                  else "literatürde tartışmalı" if base in CONCERN_ADDITIVES else "düşük/bilinmiyor")
        meta = {"code": code.upper(), "name": pretty or code.upper(), "risk": reason}
        num = code[1:]
        for form in (code, f"e {num}", f"e-{num}", f"ins {num}"):
            put(form, etype, meta, override=True)
        if pretty and len(pretty) > 3:
            put(pretty, etype, meta)
        metas_by_code[code] = (etype, meta)
    for phrase, code in ADDITIVE_SYNONYMS.items():
        if code in metas_by_code:
            put(phrase, *metas_by_code[code], override=True)

    # 2) Alerjenler: taksonomi yayılımı + manuel liste
    for node, a in _ingredient_allergens(ing).items():
        name = ing[node].get("name", {}).get("en")
        if name:
            put(name, "ALLERGEN", {"allergen": a, "tr": EU14[a]}, override=True)
    for a, terms in MANUAL_ALLERGENS.items():
        for t in terms:
            put(t, "ALLERGEN", {"allergen": a, "tr": EU14[a]}, override=True)

    # 3) Kozmetik
    for t in COSMETIC_TERMS:
        put(t, "COSMETIC", {"name": t}, override=True)

    # 4) Negatif bağlam ifadeleri (en uzun eşleşme kuralıyla alerjenleri bastırır)
    for t in NEGATIVE_PHRASES:
        put(t, "NONE", {}, override=True)
    return lex


class DictionaryTagger:
    """En uzun eşleşme (longest-match) ile BIO etiketleyici — hem zayıf
    etiketleyici hem de kural-tabanlı karşılaştırma modeli."""

    def __init__(self, lex=None):
        self.lex = lex or build_lexicon()
        self.maxlen = max(len(k) for k in self.lex)

    def tag(self, tokens: list[str]):
        low = [t.lower() for t in tokens]
        labels = ["O"] * len(tokens)
        metas = [None] * len(tokens)
        i = 0
        while i < len(low):
            hit = None
            for n in range(min(self.maxlen, len(low) - i), 0, -1):
                key = tuple(low[i:i + n])
                if key in self.lex:
                    hit = (n, *self.lex[key])
                    break
            if hit is None:
                i += 1
                continue
            n, etype, meta = hit
            if etype != "NONE":
                labels[i] = f"B-{etype}"
                for j in range(i + 1, i + n):
                    labels[j] = f"I-{etype}"
                for j in range(i, i + n):
                    metas[j] = meta
            i += n
        return labels, metas


if __name__ == "__main__":
    lex = build_lexicon()
    from collections import Counter
    print(len(lex), Counter(v[0] for v in lex.values()))
    tg = DictionaryTagger(lex)
    s = "Wheat flour, coconut milk, cocoa butter, butter, sugar, E250, sodium nitrite, soy lecithin, sodium chloride, sodium laureth sulfate, parfum"
    toks = [t for t, _, _ in tokenize(s)]
    for t, l in zip(toks, tg.tag(toks)[0]):
        print(f"{t:12s} {l}")
