"""Train the CLIP recognizer on real labelled photos.

Photos come from shoppers who confirm or correct a prediction in the app (saved under
data/photos/<item-slug>/), and from any photos you add yourself in the same layout.

  python -m app.vision.train                 # train on data/photos, save models/probe.pt
  python -m app.vision.train --photos DIR     # use another folder

It holds back 20% of photos to measure accuracy and prints it, so you can tell whether
the trained model beats the zero-shot one before relying on it.
"""

import argparse
import random
from pathlib import Path

from ..config import BASE_DIR
from .clip_backend import PROBE_PATH, embed_images, load_clip

PHOTOS_DIR = BASE_DIR / "data" / "photos"
EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def load_dataset(root: Path, min_per_class: int):
    data = {}
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        files = sorted(f for f in d.iterdir() if f.suffix.lower() in EXTS)
        if len(files) >= min_per_class:
            data[d.name] = files
    return data


def main(argv=None):
    import torch

    ap = argparse.ArgumentParser()
    ap.add_argument("--photos", type=Path, default=PHOTOS_DIR)
    ap.add_argument("--min-per-item", type=int, default=5)
    ap.add_argument("--epochs", type=int, default=300)
    args = ap.parse_args(argv)

    data = load_dataset(args.photos, args.min_per_item)
    if len(data) < 2:
        raise SystemExit(f"Need at least 2 items with {args.min_per_item}+ photos each in {args.photos}.")
    slugs = list(data)
    model, preprocess, _ = load_clip()
    rng = random.Random(0)
    train_x, train_y, val_x, val_y = [], [], [], []
    for label, slug in enumerate(slugs):
        files = data[slug][:]
        rng.shuffle(files)
        n_val = max(1, len(files) // 5)
        for i in range(0, len(files), 32):
            chunk = files[i:i + 32]
            feats = embed_images(model, preprocess, [f.read_bytes() for f in chunk])
            for j, f in enumerate(chunk):
                (val_x if i + j < n_val else train_x).append(feats[j])
                (val_y if i + j < n_val else train_y).append(label)
        print(f"{slug}: {len(files)} photos")

    X, y = torch.stack(train_x), torch.tensor(train_y)
    Xv, yv = torch.stack(val_x), torch.tensor(val_y)
    torch.set_grad_enabled(True)
    linear = torch.nn.Linear(X.shape[1], len(slugs))
    opt = torch.optim.AdamW(linear.parameters(), lr=1e-2, weight_decay=1e-3)
    for _ in range(args.epochs):
        opt.zero_grad()
        loss = torch.nn.functional.cross_entropy(linear(X * 10), y)
        loss.backward()
        opt.step()
    with torch.no_grad():
        acc = (linear(Xv * 10).argmax(-1) == yv).float().mean().item()
        # Fold the x10 scale into the weights so prediction is just img @ W.T + b.
        weight, bias = linear.weight.detach() * 10, linear.bias.detach()
    print(f"Validation accuracy: {acc:.1%} on {len(yv)} held-back photos ({len(slugs)} items)")
    PROBE_PATH.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"slugs": slugs, "weight": weight, "bias": bias, "val_accuracy": acc}, PROBE_PATH)
    print(f"Saved {PROBE_PATH}. Restart the API to use it.")


if __name__ == "__main__":
    main()
