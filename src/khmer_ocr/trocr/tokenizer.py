"""
Character-level tokenizer for Khmer + Latin text.

Why not TrOCR's own tokenizer?
* trocr-small (XLM-R sentencepiece, 64k): most Khmer pieces become <unk>;
  only 7 of 1,606 training lines survive encode -> decode.
* trocr-base (byte-level BPE): lossless but ~3 tokens per Khmer character
  (a 51-character line becomes 149 tokens), so decoding is long and slow.

So we give the decoder ONE TOKEN PER CHARACTER. The vocabulary is fixed from
Unicode blocks (not from the dataset labels), so it never "peeks" at the test
set and every Khmer character can be produced:

* Khmer            U+1780 – U+17FF
* Khmer Symbols    U+19E0 – U+19FF
* printable ASCII  U+0020 – U+007E  (Latin letters, digits, punctuation, space)
* a few common extra punctuation marks
"""
import json

PAD, BOS, EOS, UNK = "<pad>", "<s>", "</s>", "<unk>"
SPECIALS = [PAD, BOS, EOS, UNK]

EXTRA = list("«»“”‘’–—−→…•·°×÷±€£¥©®")


def default_charset():
    chars = [chr(c) for c in range(0x1780, 0x1800)]
    chars += [chr(c) for c in range(0x19E0, 0x1A00)]
    chars += [chr(c) for c in range(0x20, 0x7F)]
    chars += EXTRA
    seen, out = set(), []
    for ch in chars:
        if ch not in seen:
            seen.add(ch)
            out.append(ch)
    return out


class CharTokenizer:
    def __init__(self, charset=None):
        self.itos = SPECIALS + (charset or default_charset())
        self.stoi = {s: i for i, s in enumerate(self.itos)}
        self.pad_id, self.bos_id, self.eos_id, self.unk_id = (self.stoi[s] for s in SPECIALS)

    def __len__(self):
        return len(self.itos)

    def encode(self, text, add_special=True):
        ids = [self.stoi.get(ch, self.unk_id) for ch in text]
        return [self.bos_id] + ids + [self.eos_id] if add_special else ids

    def decode(self, ids):
        out = []
        for i in ids:
            i = int(i)
            if i == self.eos_id:
                break
            if i in (self.pad_id, self.bos_id) or i < 0:
                continue
            out.append(self.itos[i] if i != self.unk_id else "")
        return "".join(out)

    def batch_decode(self, batch):
        return [self.decode(ids) for ids in batch]

    def unknown_chars(self, texts):
        """Characters in texts that the vocabulary cannot represent."""
        return sorted({ch for t in texts for ch in t if ch not in self.stoi})

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"itos": self.itos}, f, ensure_ascii=False, indent=0)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            itos = json.load(f)["itos"]
        tok = cls(charset=[])
        tok.itos = itos
        tok.stoi = {s: i for i, s in enumerate(itos)}
        tok.pad_id, tok.bos_id, tok.eos_id, tok.unk_id = (tok.stoi[s] for s in SPECIALS)
        return tok
