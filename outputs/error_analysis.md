# Hata Analizi

## Sözlük (baseline) — test

Hata türü sayıları: {}


## Sözlük (baseline) — test_ocr

Hata türü sayıları: {'kaçırılan (FN)': 5393, 'sınır/tip hatası': 942, 'yanlış alarm (FP)': 38}

- kaçırılan (FN): `OSDIUM HYDROXIDE` gerçek=ADDITIVE tahmin=['O', 'O']
- kaçırılan (FN): `SODIUM LURETH SUFATE` gerçek=COSMETIC tahmin=['O', 'O', 'O']
- kaçırılan (FN): `DMDM HYDANTOI` gerçek=COSMETIC tahmin=['O', 'O']
- kaçırılan (FN): `METHYLISOTHIAZOLINON` gerçek=COSMETIC tahmin=['O']
- kaçırılan (FN): `caremel color` gerçek=RISKY_ADD tahmin=['O', 'O']
- kaçırılan (FN): `sodivm nitrite` gerçek=RISKY_ADD tahmin=['O', 'O']
- kaçırılan (FN): `sodium phosphte` gerçek=RISKY_ADD tahmin=['O', 'O']
- kaçırılan (FN): `sesarne seeds` gerçek=ALLERGEN tahmin=['O', 'O']
- sınır/tip hatası: `wheat lfour` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'O']
- kaçırılan (FN): `mat` gerçek=ALLERGEN tahmin=['O']
- kaçırılan (FN): `Triethyl iCtrate` gerçek=ADDITIVE tahmin=['O', 'O']
- kaçırılan (FN): `Cilral` gerçek=COSMETIC tahmin=['O']
- kaçırılan (FN): `arfum` gerçek=COSMETIC tahmin=['O']
- kaçırılan (FN): `arbomer` gerçek=ADDITIVE tahmin=['O']
- kaçırılan (FN): `trietthanolamine` gerçek=COSMETIC tahmin=['O']
- kaçırılan (FN): `pg - 100 stearate` gerçek=COSMETIC tahmin=['O', 'O', 'O', 'O']
- kaçırılan (FN): `ACESULFME POTASSIUM` gerçek=RISKY_ADD tahmin=['O', 'O']
- kaçırılan (FN): `ASCORBIC ACrID` gerçek=ADDITIVE tahmin=['O', 'O']
- kaçırılan (FN): `CITRIC eACID` gerçek=ADDITIVE tahmin=['O', 'O']
- kaçırılan (FN): `LOCUS BEAN GUM` gerçek=ADDITIVE tahmin=['O', 'O', 'O']
- kaçırılan (FN): `citric acd` gerçek=ADDITIVE tahmin=['O', 'O']
- kaçırılan (FN): `cocamidoproypl betaine` gerçek=COSMETIC tahmin=['O', 'O']
- kaçırılan (FN): `(arrageenan` gerçek=RISKY_ADD tahmin=['O']
- kaçırılan (FN): `xnthan gum` gerçek=ADDITIVE tahmin=['O', 'O']
- kaçırılan (FN): `CRAMEL COLOR` gerçek=RISKY_ADD tahmin=['O', 'O']

## CRF — test

Hata türü sayıları: {'sınır/tip hatası': 319, 'yanlış alarm (FP)': 304, 'kaçırılan (FN)': 148}

- sınır/tip hatası: `toasted sesame oil` gerçek=ALLERGEN tahmin=['O', 'B-ALLERGEN', 'I-ALLERGEN']
- yanlış alarm (FP): `natamycine` tahmin=ADDITIVE
- yanlış alarm (FP): `POTASSIUM SORBAT` tahmin=RISKY_ADD
- sınır/tip hatası: `soy protein` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'I-ALLERGEN']
- sınır/tip hatası: `dried egg` gerçek=ALLERGEN tahmin=['O', 'B-ALLERGEN']
- sınır/tip hatası: `BUTTERMILK` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- sınır/tip hatası: `malt` gerçek=ALLERGEN tahmin=['I-ALLERGEN']
- sınır/tip hatası: `organic barley` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'I-ALLERGEN']
- yanlış alarm (FP): `CALCIUM PHOSPHATE` tahmin=RISKY_ADD
- kaçırılan (FN): `Magnesium Chloride` gerçek=RISKY_ADD tahmin=['O', 'O']
- kaçırılan (FN): `VEGETABLE CARBON` gerçek=ADDITIVE tahmin=['O', 'O']
- kaçırılan (FN): `CURCUMIN` gerçek=ADDITIVE tahmin=['O']
- kaçırılan (FN): `LUTEIN` gerçek=ADDITIVE tahmin=['O']
- yanlış alarm (FP): `Sodium Isostearoyl Lactylate` tahmin=RISKY_ADD
- sınır/tip hatası: `TEFF FLOUR` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'O']
- kaçırılan (FN): `ammonium chloride` gerçek=ADDITIVE tahmin=['O', 'O']
- yanlış alarm (FP): `LOCUST GUM` tahmin=ADDITIVE
- sınır/tip hatası: `nonfat milk` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'I-ALLERGEN']
- yanlış alarm (FP): `white flakes` tahmin=ALLERGEN
- yanlış alarm (FP): `Propyiene Glycol` tahmin=COSMETIC
- yanlış alarm (FP): `Maititol` tahmin=ADDITIVE
- sınır/tip hatası: `RED NO . 3` gerçek=RISKY_ADD tahmin=['I-RISKY_ADD', 'I-RISKY_ADD', 'I-RISKY_ADD', 'I-RISKY_ADD']
- yanlış alarm (FP): `SODIUM STEROYL LACTYLATE` tahmin=RISKY_ADD
- sınır/tip hatası: `buttermilk` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- yanlış alarm (FP): `CAMAUBA WAX` tahmin=ADDITIVE

## CRF — test_ocr

Hata türü sayıları: {'kaçırılan (FN)': 1297, 'sınır/tip hatası': 563, 'yanlış alarm (FP)': 367}

- kaçırılan (FN): `SODIUM LURETH SUFATE` gerçek=COSMETIC tahmin=['O', 'O', 'O']
- kaçırılan (FN): `METHYLISOTHIAZOLINON` gerçek=COSMETIC tahmin=['O']
- kaçırılan (FN): `sesarne seeds` gerçek=ALLERGEN tahmin=['O', 'O']
- sınır/tip hatası: `sesame` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- kaçırılan (FN): `mat` gerçek=ALLERGEN tahmin=['O']
- sınır/tip hatası: `salmon` gerçek=ALLERGEN tahmin=['I-ALLERGEN']
- sınır/tip hatası: `CHEESE POWDER` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'O']
- kaçırılan (FN): `ACESULFME POTASSIUM` gerçek=RISKY_ADD tahmin=['O', 'O']
- yanlış alarm (FP): `POTASSIUM PHOSPHATE` tahmin=RISKY_ADD
- kaçırılan (FN): `(arrageenan` gerçek=RISKY_ADD tahmin=['O']
- sınır/tip hatası: `RED NO . 3` gerçek=RISKY_ADD tahmin=['I-RISKY_ADD', 'I-RISKY_ADD', 'I-RISKY_ADD', 'I-RISKY_ADD']
- yanlış alarm (FP): `SODIUM STEROYL LACTYLATE` tahmin=RISKY_ADD
- kaçırılan (FN): `ISOAMLT` gerçek=ADDITIVE tahmin=['O']
- kaçırılan (FN): `SESAM SEEDS` gerçek=ALLERGEN tahmin=['O', 'O']
- sınır/tip hatası: `TARsA GM` gerçek=ADDITIVE tahmin=['B-RISKY_ADD', 'I-RISKY_ADD']
- sınır/tip hatası: `FRESH CREAM` gerçek=ALLERGEN tahmin=['O', 'B-ALLERGEN']
- yanlış alarm (FP): `AACIA GU` tahmin=ADDITIVE
- kaçırılan (FN): `ALPHA - ISOMETYL IONONE` gerçek=COSMETIC tahmin=['O', 'O', 'O', 'O']
- kaçırılan (FN): `OSY` gerçek=ALLERGEN tahmin=['O']
- sınır/tip hatası: `mno adn diglycerides` gerçek=ADDITIVE tahmin=['O', 'O', 'B-ADDITIVE']
- yanlış alarm (FP): `defatted pork fatty` tahmin=ALLERGEN
- kaçırılan (FN): `detxrin` gerçek=ADDITIVE tahmin=['O']
- sınır/tip hatası: `SOYBEAN` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- sınır/tip hatası: `SESAME` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- kaçırılan (FN): `PEANU` gerçek=ALLERGEN tahmin=['O']

## Bi-LSTM+Attn — test

Hata türü sayıları: {'yanlış alarm (FP)': 282, 'sınır/tip hatası': 112, 'kaçırılan (FN)': 25}

- yanlış alarm (FP): `natamycine` tahmin=ADDITIVE
- yanlış alarm (FP): `mild` tahmin=ALLERGEN
- sınır/tip hatası: `soy protein` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'I-ALLERGEN']
- sınır/tip hatası: `dried egg` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'I-ALLERGEN']
- yanlış alarm (FP): `Linaiool` tahmin=COSMETIC
- yanlış alarm (FP): `ALPHA - TOCOPHEROLS` tahmin=ADDITIVE
- yanlış alarm (FP): `PRYLYL` tahmin=COSMETIC
- kaçırılan (FN): `LUTEIN` gerçek=ADDITIVE tahmin=['O']
- yanlış alarm (FP): `SMART FLOUR` tahmin=ALLERGEN
- sınır/tip hatası: `whole milk mozzarella` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'I-ALLERGEN', 'B-ALLERGEN']
- yanlış alarm (FP): `LOCUST GUM` tahmin=ADDITIVE
- yanlış alarm (FP): `Propyiene Glycol` tahmin=COSMETIC
- yanlış alarm (FP): `Phenoxyethansi` tahmin=COSMETIC
- yanlış alarm (FP): `NO . 3` tahmin=RISKY_ADD
- yanlış alarm (FP): `SODIUM STEROYL LACTYLATE` tahmin=RISKY_ADD
- yanlış alarm (FP): `CAMAUBA WAX` tahmin=ADDITIVE
- sınır/tip hatası: `cheese` gerçek=ALLERGEN tahmin=['I-ALLERGEN']
- sınır/tip hatası: `cheese` gerçek=ALLERGEN tahmin=['I-ALLERGEN']
- yanlış alarm (FP): `ACACIA GU` tahmin=ADDITIVE
- yanlış alarm (FP): `salutes` tahmin=ALLERGEN
- yanlış alarm (FP): `SULPHER DIOXIDE` tahmin=ALLERGEN
- yanlış alarm (FP): `BLUE FCF` tahmin=RISKY_ADD
- sınır/tip hatası: `almond` gerçek=ALLERGEN tahmin=['I-ALLERGEN']
- yanlış alarm (FP): `sodium monostearate` tahmin=RISKY_ADD
- sınır/tip hatası: `monopotassium tartrate` gerçek=ADDITIVE tahmin=['B-ADDITIVE', 'O']

## Bi-LSTM+Attn — test_ocr

Hata türü sayıları: {'sınır/tip hatası': 461, 'kaçırılan (FN)': 765, 'yanlış alarm (FP)': 707}

- sınır/tip hatası: `sesame` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- kaçırılan (FN): `mat` gerçek=ALLERGEN tahmin=['O']
- sınır/tip hatası: `salmon` gerçek=ALLERGEN tahmin=['I-ALLERGEN']
- kaçırılan (FN): `trietthanolamine` gerçek=COSMETIC tahmin=['O']
- yanlış alarm (FP): `sector` tahmin=RISKY_ADD
- kaçırılan (FN): `(arrageenan` gerçek=RISKY_ADD tahmin=['O']
- yanlış alarm (FP): `NO . 3` tahmin=RISKY_ADD
- yanlış alarm (FP): `SODIUM STEROYL LACTYLATE` tahmin=RISKY_ADD
- yanlış alarm (FP): `Ethylhexyl` tahmin=COSMETIC
- yanlış alarm (FP): `Sodim Stearoyl lutamate` tahmin=RISKY_ADD
- yanlış alarm (FP): `belached flour` tahmin=ALLERGEN
- kaçırılan (FN): `SUCRALOE` gerçek=ADDITIVE tahmin=['O']
- kaçırılan (FN): `ISOAMLT` gerçek=ADDITIVE tahmin=['O']
- yanlış alarm (FP): `MALT0DEXTRIN` tahmin=ADDITIVE
- yanlış alarm (FP): `AACIA GU` tahmin=ADDITIVE
- kaçırılan (FN): `PARFU` gerçek=COSMETIC tahmin=['O']
- sınır/tip hatası: `OSY` gerçek=ALLERGEN tahmin=['B-ADDITIVE']
- yanlış alarm (FP): `CAPRYLC ACID` tahmin=ADDITIVE
- yanlış alarm (FP): `ARTIFIIAL aFLAVOR` tahmin=ADDITIVE
- yanlış alarm (FP): `Benzaldehdye` tahmin=COSMETIC
- sınır/tip hatası: `DISODIUM PHO5PHATE` gerçek=RISKY_ADD tahmin=['B-ADDITIVE', 'I-ADDITIVE']
- kaçırılan (FN): `BUTTEMILK` gerçek=ALLERGEN tahmin=['O']
- kaçırılan (FN): `detxrin` gerçek=ADDITIVE tahmin=['O']
- sınır/tip hatası: `WHEAT FLOUR` gerçek=ALLERGEN tahmin=['I-ALLERGEN', 'I-ALLERGEN']
- sınır/tip hatası: `SQYBEAN OIL` gerçek=ALLERGEN tahmin=['O', 'B-ALLERGEN']

## DistilBERT — test

Hata türü sayıları: {'sınır/tip hatası': 146, 'yanlış alarm (FP)': 334, 'kaçırılan (FN)': 66}

- sınır/tip hatası: `white sesame seeds` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'I-ALLERGEN', 'O']
- yanlış alarm (FP): `natamycine` tahmin=ADDITIVE
- yanlış alarm (FP): `POTASSIUM SORBAT` tahmin=RISKY_ADD
- yanlış alarm (FP): `Linaiool` tahmin=COSMETIC
- yanlış alarm (FP): `ALPHA - TOCOPHEROLS` tahmin=ADDITIVE
- kaçırılan (FN): `Polysorbate 60` gerçek=RISKY_ADD tahmin=['O', 'O']
- kaçırılan (FN): `LUTEIN` gerçek=ADDITIVE tahmin=['O']
- yanlış alarm (FP): `Sodium Isostearoyl Lactylate` tahmin=RISKY_ADD
- yanlış alarm (FP): `LOCUST GUM` tahmin=ADDITIVE
- yanlış alarm (FP): `white flakes` tahmin=ALLERGEN
- yanlış alarm (FP): `Propyiene Glycol` tahmin=COSMETIC
- yanlış alarm (FP): `Maititol` tahmin=ADDITIVE
- yanlış alarm (FP): `SODIUM STEROYL LACTYLATE` tahmin=RISKY_ADD
- yanlış alarm (FP): `.` tahmin=RISKY_ADD
- sınır/tip hatası: `cheese` gerçek=ALLERGEN tahmin=['I-ALLERGEN']
- kaçırılan (FN): `bechamel sauce` gerçek=ALLERGEN tahmin=['O', 'O']
- yanlış alarm (FP): `grana` tahmin=ALLERGEN
- sınır/tip hatası: `sodium dehydroacetate` gerçek=ADDITIVE tahmin=['O', 'B-ADDITIVE']
- yanlış alarm (FP): `soyeuse` tahmin=ALLERGEN
- yanlış alarm (FP): `FCF` tahmin=RISKY_ADD
- yanlış alarm (FP): `BLUE` tahmin=ADDITIVE
- yanlış alarm (FP): `SULPHER DIOXIDE` tahmin=ALLERGEN
- yanlış alarm (FP): `Phosphoric AcidDiamond` tahmin=RISKY_ADD
- yanlış alarm (FP): `Teebaumöl` tahmin=COSMETIC
- kaçırılan (FN): `Sodium Silicate` gerçek=ADDITIVE tahmin=['O', 'O']

## DistilBERT — test_ocr

Hata türü sayıları: {'sınır/tip hatası': 384, 'kaçırılan (FN)': 317, 'yanlış alarm (FP)': 540}

- sınır/tip hatası: `sesame` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- kaçırılan (FN): `Calcium Lactate` gerçek=ADDITIVE tahmin=['O', 'O']
- kaçırılan (FN): `arfum` gerçek=COSMETIC tahmin=['O']
- kaçırılan (FN): `(arrageenan` gerçek=RISKY_ADD tahmin=['O']
- yanlış alarm (FP): `STEROYL LACTYLATE` tahmin=RISKY_ADD
- yanlış alarm (FP): `Stearoyl` tahmin=RISKY_ADD
- yanlış alarm (FP): `belached flour` tahmin=ALLERGEN
- sınır/tip hatası: `ISOAMLT` gerçek=ADDITIVE tahmin=['B-ALLERGEN']
- sınır/tip hatası: `SESAM SEEDS` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'O']
- kaçırılan (FN): `TARsA GM` gerçek=ADDITIVE tahmin=['O', 'O']
- sınır/tip hatası: `sesane seed5` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'O']
- sınır/tip hatası: `SOYBEAN` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- sınır/tip hatası: `SESAME` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- sınır/tip hatası: `pasteurized mllk and craem` gerçek=ALLERGEN tahmin=['O', 'B-ALLERGEN', 'I-ALLERGEN', 'I-ALLERGEN']
- sınır/tip hatası: `whole mi1k` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'I-ALLERGEN']
- sınır/tip hatası: `Yogurt` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
- sınır/tip hatası: `MILK PORTEIN CONCENTRATE` gerçek=ALLERGEN tahmin=['B-ALLERGEN', 'I-ALLERGEN', 'O']
- kaçırılan (FN): `sodium citratcs` gerçek=ADDITIVE tahmin=['O', 'O']
- yanlış alarm (FP): `propylne glycol` tahmin=COSMETIC
- yanlış alarm (FP): `Xanthan m` tahmin=ADDITIVE
- kaçırılan (FN): `HBA` gerçek=COSMETIC tahmin=['O']
- sınır/tip hatası: `CARBOXYMETHYLCELLULOSE` gerçek=RISKY_ADD tahmin=['B-RISKY_ADD']
- yanlış alarm (FP): `SDIUM` tahmin=RISKY_ADD
- yanlış alarm (FP): `MONOCALCIUM PHOSHATE` tahmin=ADDITIVE
- sınır/tip hatası: `soy` gerçek=ALLERGEN tahmin=['B-ALLERGEN']
