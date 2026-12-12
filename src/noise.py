"""OCR hatalarını taklit eden token-seviyesi gürültü fonksiyonu.

Ambalaj fotoğrafından OCR ile okunan metinde sık görülen hatalar:
benzer karakter karışıklıkları (l↔1, O↔0, rn↔m), karakter düşmesi/eklenmesi,
büyük-küçük harf bozulması. Token sayısı korunur → etiket hizası bozulmaz.
"""
import random

CONFUSIONS = {
    "l": ["1", "i", "I"], "i": ["l", "1", "í"], "o": ["0", "c"], "O": ["0", "Q"],
    "e": ["c", "é"], "a": ["o", "e"], "s": ["5", "z"], "S": ["5"], "t": ["f", "l"],
    "n": ["m", "h"], "m": ["rn", "n"], "u": ["v", "ü"], "c": ["e", "("], "g": ["q", "9"],
    "b": ["h", "6"], "h": ["b", "n"], "r": ["n"], "d": ["cl"], "w": ["vv"], "y": ["v"],
}


def corrupt_word(w: str, rng: random.Random) -> str:
    if len(w) < 3 or not w.isalpha():
        return w
    chars = list(w)
    op = rng.random()
    i = rng.randrange(len(chars))
    if op < 0.55 and chars[i] in CONFUSIONS:
        chars[i] = rng.choice(CONFUSIONS[chars[i]])
    elif op < 0.75:
        del chars[i]
    elif op < 0.9:
        j = rng.randrange(len(chars) - 1)
        chars[j], chars[j + 1] = chars[j + 1], chars[j]
    else:
        chars.insert(i, rng.choice("aeilnrst"))
    return "".join(chars)


def ocr_noise(tokens, rng: random.Random, p: float = 0.15):
    out = []
    upper = rng.random() < 0.3  # ambalajlarda sık görülen BÜYÜK HARF yazım
    for t in tokens:
        w = t.upper() if upper else t
        if rng.random() < p:
            w = corrupt_word(w, rng)
        out.append(w)
    return out
