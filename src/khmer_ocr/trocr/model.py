"""
Build TrOCR for Khmer.

We start from microsoft/trocr-base-handwritten (283M parameters with our vocabulary)
or microsoft/trocr-small-handwritten (29M):
* ENCODER (vision transformer): kept as pretrained -> it already knows
  how to read handwriting strokes from images.
* DECODER (transformer): its layers are kept, but the input embedding
  and the output layer are REPLACED by new ones sized for our Khmer character
  vocabulary (the old ones belong to an English/XLM-R vocabulary).
"""
import torch
from torch import nn
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from transformers.models.trocr.modeling_trocr import TrOCRScaledWordEmbedding

BASE_MODEL = "microsoft/trocr-base-handwritten"


def get_device():
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def build_model(tokenizer, base=BASE_MODEL, max_length=128):
    model = VisionEncoderDecoderModel.from_pretrained(base)
    dec = model.decoder                      # TrOCRForCausalLM
    d_model = model.config.decoder.d_model
    old = dec.model.decoder.embed_tokens
    V = len(tokenizer)

    # 1) new input embedding (same class and scaling as the original)
    new_emb = TrOCRScaledWordEmbedding(V, d_model, tokenizer.pad_id, embed_scale=old.embed_scale)
    nn.init.normal_(new_emb.weight, mean=0.0, std=0.02)
    with torch.no_grad():
        new_emb.weight[tokenizer.pad_id].zero_()
    dec.model.decoder.embed_tokens = new_emb

    # 2) new output layer: hidden state -> score for each character
    dec.output_projection = nn.Linear(d_model, V, bias=False)
    nn.init.normal_(dec.output_projection.weight, mean=0.0, std=0.02)

    # 3) tell every config about the new vocabulary and special tokens
    for cfg in (model.config, model.config.decoder):
        cfg.vocab_size = V
        cfg.pad_token_id = tokenizer.pad_id
        cfg.bos_token_id = tokenizer.bos_id
        cfg.eos_token_id = tokenizer.eos_id
        cfg.decoder_start_token_id = tokenizer.bos_id
    dec.model.decoder.padding_idx = tokenizer.pad_id

    g = model.generation_config
    g.decoder_start_token_id = tokenizer.bos_id
    g.bos_token_id = tokenizer.bos_id
    g.eos_token_id = tokenizer.eos_id
    g.pad_token_id = tokenizer.pad_id
    g.max_length = max_length
    g.no_repeat_ngram_size = 0   # IMPORTANT: Khmer lines repeat character groups
    g.num_beams = 1
    g.early_stopping = False
    g.length_penalty = 1.0
    return model


def load_model(path):
    """Load a model saved by train() together with its character vocabulary."""
    import os
    from .tokenizer import CharTokenizer

    model = VisionEncoderDecoderModel.from_pretrained(path)
    tokenizer = CharTokenizer.load(os.path.join(path, "char_vocab.json"))
    model.generation_config.no_repeat_ngram_size = 0
    return model, tokenizer


def get_image_processor(base=BASE_MODEL):
    """Resizes a line image to 384x384 and normalizes it, like TrOCR pretraining."""
    return TrOCRProcessor.from_pretrained(base).image_processor
