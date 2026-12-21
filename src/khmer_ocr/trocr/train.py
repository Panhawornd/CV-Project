"""
Training and prediction loops (plain PyTorch, works on CUDA, Apple MPS or CPU).
"""
import contextlib
import math
import os
import time

import pandas as pd
import torch
from torch.utils.data import DataLoader

from ..metrics import edit_distance
from .data import LineDataset, clean_text, make_collate


def cer(references, predictions):
    """Corpus CER (0.0 = perfect), with the shared edit distance."""
    pairs = [(clean_text(r), clean_text(p)) for r, p in zip(references, predictions, strict=True)]
    return sum(edit_distance(r, p) for r, p in pairs) / sum(len(r) for r, _ in pairs)


@torch.no_grad()
def predict(model, df, tokenizer, image_processor, device, batch_size=16, max_length=128, num_beams=1):
    """Return a list of predicted strings, one per row of df."""
    model.eval()
    ds = LineDataset(df, tokenizer, image_processor, train=False)
    dl = DataLoader(ds, batch_size=batch_size, shuffle=False, collate_fn=make_collate(tokenizer.pad_id))
    preds = []
    for batch in dl:
        out = model.generate(batch["pixel_values"].to(device), max_length=max_length,
                             num_beams=num_beams, no_repeat_ngram_size=0)
        preds += tokenizer.batch_decode(out.cpu().tolist())
    return preds


def train(model, train_df, val_df, tokenizer, image_processor, device,
          epochs=10, batch_size=16, lr=5e-5, new_layer_lr=5e-4, warmup_ratio=0.05,
          eval_every_epochs=1, val_limit=None, out_dir="outputs/trocr-checkpoints/trocr",
          num_workers=4, log_every=50, grad_clip=1.0, bf16=True, aug="light"):
    """
    Fine-tune the model. The NEW layers (embedding + output) get a higher
    learning rate than the pretrained ones, because they start from random.
    Saves the checkpoint with the lowest validation CER to out_dir.
    aug: "light" (rotation, blur, contrast) or "strong" (also slant, stretch,
    stroke thickness, margins: imitates unseen writers), see data.py.
    Returns a DataFrame with the training history.

    Speed (measured on Apple M5): num_workers=4 prepares images in parallel and
    bf16=True runs the forward pass in bfloat16 -> about 1.4x faster than fp32
    (fp16 on older NVIDIA GPUs such as the Colab T4).
    """
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, "train_log.txt")
    open(log_path, "w").close()

    def log(msg, show=True):
        """Append to out_dir/train_log.txt and, if show, print."""
        if show:
            print(msg, flush=True)
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(msg + "\n")

    model.to(device)
    ds = LineDataset(train_df, tokenizer, image_processor, train=True, aug=aug)
    dl = DataLoader(ds, batch_size=batch_size, shuffle=True, num_workers=num_workers,
                    collate_fn=make_collate(tokenizer.pad_id), drop_last=True,
                    persistent_workers=num_workers > 0)
    # Mixed precision. bf16 on Apple MPS and on newer NVIDIA GPUs (A100, L4, ...).
    # Older NVIDIA GPUs (T4, P100: Colab / Kaggle free tier) have no real bf16
    # support, so they use fp16 + a GradScaler instead. CPU stays in fp32.
    amp_dtype = None
    if bf16 and device.type == "mps":
        amp_dtype = torch.bfloat16
    elif bf16 and device.type == "cuda":
        amp_dtype = torch.bfloat16 if torch.cuda.get_device_capability(device)[0] >= 8 else torch.float16
    autocast = (lambda: torch.autocast(device.type, dtype=amp_dtype)) if amp_dtype else contextlib.nullcontext
    scaler = torch.amp.GradScaler("cuda", enabled=amp_dtype == torch.float16)
    amp_name = {torch.bfloat16: "bf16", torch.float16: "fp16"}.get(amp_dtype, "fp32")
    log(f"training on {device} | precision={amp_name} | aug={aug} | workers={num_workers} | "
          f"{len(ds)} lines, {len(dl)} steps per epoch, {epochs} epochs")

    new_params = list(model.decoder.model.decoder.embed_tokens.parameters()) + \
                 list(model.decoder.output_projection.parameters())
    new_ids = {id(p) for p in new_params}
    old_params = [p for p in model.parameters() if id(p) not in new_ids]
    opt = torch.optim.AdamW([{"params": old_params, "lr": lr},
                             {"params": new_params, "lr": new_layer_lr}], weight_decay=0.01)

    total = epochs * len(dl)
    warm = max(1, int(warmup_ratio * total))
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / warm) * 0.5 * (1 + math.cos(math.pi * min(1.0, s / total))))

    val_eval = val_df if val_limit is None else val_df.sample(min(val_limit, len(val_df)), random_state=0)
    history, best, step, t0 = [], float("inf"), 0, time.time()
    for epoch in range(1, epochs + 1):
        model.train()
        running = 0.0
        for batch in dl:
            with autocast():
                loss = model(pixel_values=batch["pixel_values"].to(device),
                             labels=batch["labels"].to(device)).loss
            opt.zero_grad()
            scaler.scale(loss).backward()      # scaler does nothing unless fp16
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip)
            scaler.step(opt)
            scaler.update()
            sched.step()
            step += 1
            running += loss.item()
            if step % log_every == 0:
                log(f"  step {step}/{total}  loss {loss.item():.4f}  ({(time.time()-t0)/60:.1f} min)")
        train_loss = running / len(dl)

        row = {"epoch": epoch, "train_loss": train_loss}
        if epoch % eval_every_epochs == 0 or epoch == epochs:
            preds = predict(model, val_eval, tokenizer, image_processor, device, batch_size=batch_size)
            row["val_CER"] = cer(val_eval["text"], preds)
            if row["val_CER"] < best:
                best = row["val_CER"]
                model.save_pretrained(out_dir)
                tokenizer.save(os.path.join(out_dir, "char_vocab.json"))
                row["saved"] = True
            ex = val_eval["text"].iloc[0]
            # log file only: dataset text must not end up in a published notebook
            log(f"  example  label: {ex}\n           pred : {preds[0]}", show=False)
        row["minutes"] = round((time.time() - t0) / 60, 1)
        history.append(row)
        log(f"epoch {epoch}: " + "  ".join(f"{k}={v:.4f}" if isinstance(v, float) else f"{k}={v}"
                                          for k, v in row.items() if k != "epoch"))
    hist = pd.DataFrame(history)
    hist.to_csv(os.path.join(out_dir, "history.csv"), index=False)
    return hist
