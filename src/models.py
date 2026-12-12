"""Model tanımları.

1) BiLSTMAttnTagger
   kelime gömmesi (128) + karakter-CNN (64)  →  2 katmanlı Bi-LSTM (2×192)
   → çok başlı öz-dikkat (4 baş, artık bağlantı + LayerNorm) → lineer → 9 BIO etiketi
   Karakter-CNN, OCR hatalı / sözlük dışı (OOV) kelimelerde alt-kelime bilgisi sağlar.
   Attention ağırlıkları demo arayüzünde açıklanabilirlik için görselleştirilir.

2) DistilBERT (HuggingFace AutoModelForTokenClassification) — train_bert.py içinde.
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

PAD, UNK = 0, 1


class CharCNN(nn.Module):
    def __init__(self, n_chars, dim=32, out=64, kernels=(2, 3, 4)):
        super().__init__()
        self.emb = nn.Embedding(n_chars, dim, padding_idx=0)
        self.convs = nn.ModuleList(nn.Conv1d(dim, out // len(kernels) + (1 if i < out % len(kernels) else 0),
                                             k, padding=k // 2) for i, k in enumerate(kernels))
        self.out_dim = out

    def forward(self, chars):  # (B, T, L)
        B, T, L = chars.shape
        x = self.emb(chars.view(B * T, L)).transpose(1, 2)          # (BT, dim, L)
        feats = [F.relu(c(x)).max(dim=2).values for c in self.convs]  # max-over-time
        return torch.cat(feats, dim=1).view(B, T, -1)


class BiLSTMAttnTagger(nn.Module):
    def __init__(self, n_words, n_chars, n_labels, word_dim=128, char_out=64,
                 hidden=192, layers=2, heads=4, dropout=0.3):
        super().__init__()
        self.word_emb = nn.Embedding(n_words, word_dim, padding_idx=PAD)
        self.char_cnn = CharCNN(n_chars, out=char_out)
        self.drop = nn.Dropout(dropout)
        self.lstm = nn.LSTM(word_dim + char_out, hidden, num_layers=layers, batch_first=True,
                            bidirectional=True, dropout=dropout)
        d = 2 * hidden
        self.attn = nn.MultiheadAttention(d, heads, dropout=0.1, batch_first=True)
        self.norm = nn.LayerNorm(d)
        self.out = nn.Linear(d, n_labels)

    def forward(self, words, chars, mask, return_attn=False):
        x = torch.cat([self.word_emb(words), self.char_cnn(chars)], dim=-1)
        x = self.drop(x)
        lengths = mask.sum(1).cpu()
        packed = nn.utils.rnn.pack_padded_sequence(x, lengths, batch_first=True, enforce_sorted=False)
        h, _ = self.lstm(packed)
        h, _ = nn.utils.rnn.pad_packed_sequence(h, batch_first=True, total_length=words.size(1))
        a, w = self.attn(h, h, h, key_padding_mask=~mask, need_weights=return_attn,
                         average_attn_weights=True)
        h = self.norm(h + self.drop(a))
        logits = self.out(self.drop(h))
        return (logits, w) if return_attn else logits
