"""Free, self-hosted photo recognition with OpenCLIP.

Out of the box it compares the photo with text descriptions of each item ("zero-shot").
After you collect labelled photos and run `python -m app.vision.train`, it also uses the
trained classifier in models/probe.pt, which is much better at telling similar fish apart.
"""

import io
import os
from pathlib import Path

from ..catalog import ITEMS
from ..config import BASE_DIR
from . import Prediction

CLIP_MODEL = os.getenv("CLIP_MODEL", "ViT-B-32")
CLIP_PRETRAINED = os.getenv("CLIP_PRETRAINED", "laion2b_s34b_b79k")  # set to "none" only for tests
PROBE_PATH = Path(os.getenv("CLIP_PROBE", BASE_DIR / "models" / "probe.pt"))
UNKNOWN_BELOW = 0.25  # if the best guess is less sure than this, say "unknown"

TEMPLATES = {
    "vegetable": ["a photo of {en}, a vegetable at a market", "a photo of fresh {en}", "a pile of {en} at a Bangladeshi bazar"],
    "fish": ["a photo of {en} fish", "a photo of raw {en} fish at a fish market", "a whole {en} fish on ice"],
    "other": ["a photo of {en}", "a photo of {en} at a grocery shop"],
}


def load_clip():
    import open_clip
    import torch

    pretrained = None if CLIP_PRETRAINED.lower() == "none" else CLIP_PRETRAINED
    model, _, preprocess = open_clip.create_model_and_transforms(CLIP_MODEL, pretrained=pretrained)
    model.eval()
    torch.set_grad_enabled(False)
    return model, preprocess, open_clip.get_tokenizer(CLIP_MODEL)


def embed_images(model, preprocess, jpegs: list[bytes]):
    import torch
    from PIL import Image

    batch = torch.stack([preprocess(Image.open(io.BytesIO(j)).convert("RGB")) for j in jpegs])
    feats = model.encode_image(batch)
    return feats / feats.norm(dim=-1, keepdim=True)


class ClipRecognizer:
    name = "clip"

    def __init__(self):
        import torch

        self.torch = torch
        self.model, self.preprocess, tokenizer = load_clip()
        self.slugs = [slug for slug, *_ in ITEMS]
        # One averaged text embedding per item, from several phrasings.
        rows = []
        for slug, en, _bn, cat, *_ in ITEMS:
            tokens = tokenizer([t.format(en=en) for t in TEMPLATES[cat]])
            f = self.model.encode_text(tokens)
            f = (f / f.norm(dim=-1, keepdim=True)).mean(0)
            rows.append(f / f.norm())
        self.text = torch.stack(rows)
        self.probe = None
        if PROBE_PATH.exists():
            state = torch.load(PROBE_PATH, map_location="cpu")
            self.probe = (state["slugs"], state["weight"], state["bias"])

    def predict(self, jpeg: bytes) -> list[Prediction]:
        torch = self.torch
        img = embed_images(self.model, self.preprocess, [jpeg])
        probs = (100.0 * img @ self.text.T).softmax(dim=-1)[0]
        slugs = self.slugs
        if self.probe:
            p_slugs, w, b = self.probe
            probe_probs = (img @ w.T + b).softmax(dim=-1)[0]
            # Blend: the trained classifier knows the items it has photos of; zero-shot covers the rest.
            zs = {s: float(p) for s, p in zip(slugs, probs)}
            pr = {s: float(p) for s, p in zip(p_slugs, probe_probs)}
            combined = {s: 0.3 * zs.get(s, 0) + 0.7 * pr.get(s, zs.get(s, 0)) for s in slugs}
            total = sum(combined.values()) or 1
            probs = torch.tensor([combined[s] / total for s in slugs])
        top = torch.topk(probs, k=3)
        out = [Prediction(slugs[i], round(float(p), 3)) for p, i in zip(top.values, top.indices)]
        if out[0].confidence < UNKNOWN_BELOW:
            out.insert(0, Prediction("unknown", round(1 - out[0].confidence, 3)))
            out = out[:3]
        return out
