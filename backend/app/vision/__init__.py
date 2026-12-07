"""Recognise fish and vegetables in a photo.

Two interchangeable recognizers:
  * "claude"  Claude's vision API. Most accurate out of the box (no training data needed),
              costs a small amount per photo. Needs ANTHROPIC_API_KEY (or `ant auth login`).
  * "clip"    Open-source CLIP model running on your own server. Free per photo, works
              offline, and gets better once you train it on real photos (see train.py).
              Needs `pip install -r requirements-vision.txt`.

Pick one with VISION_BACKEND=claude|clip|auto. The project default is "clip" (free). "auto"
uses Claude when an API key is set, otherwise CLIP when PyTorch is installed.
"""

import importlib.util
import io
import os
from dataclasses import dataclass
from functools import lru_cache

from PIL import Image, UnidentifiedImageError

MAX_UPLOAD_BYTES = 8 * 1024 * 1024
MAX_SIDE = 1024  # px; larger photos are shrunk before recognition (faster, cheaper, same accuracy)


class VisionUnavailable(RuntimeError):
    """No recognizer is configured on this server."""


class BadImage(ValueError):
    pass


@dataclass
class Prediction:
    slug: str  # catalogue slug, or "unknown"
    confidence: float  # 0..1


def prepare_image(data: bytes) -> bytes:
    """Validate an upload and return it as a JPEG no larger than MAX_SIDE."""
    if len(data) > MAX_UPLOAD_BYTES:
        raise BadImage("Photo is too large (max 8 MB).")
    try:
        img = Image.open(io.BytesIO(data))
        img.load()
    except (UnidentifiedImageError, OSError) as e:
        raise BadImage("That file is not a photo we can read.") from e
    from PIL import ImageOps

    img = ImageOps.exif_transpose(img).convert("RGB")  # respect phone rotation
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=88)
    return out.getvalue()


def _has_claude_credentials() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN") or os.getenv("ANTHROPIC_PROFILE"))


@lru_cache(maxsize=1)
def get_recognizer():
    backend = os.getenv("VISION_BACKEND", "clip").lower()
    if backend == "auto":
        if _has_claude_credentials():
            backend = "claude"
        elif importlib.util.find_spec("open_clip") and importlib.util.find_spec("torch"):
            backend = "clip"
        else:
            raise VisionUnavailable(
                "Photo recognition is not set up on this server. Set ANTHROPIC_API_KEY, "
                "or install requirements-vision.txt for the free CLIP model."
            )
    if backend == "claude":
        from .claude_backend import ClaudeRecognizer

        return ClaudeRecognizer()
    if backend == "clip":
        if not (importlib.util.find_spec("open_clip") and importlib.util.find_spec("torch")):
            raise VisionUnavailable(
                "The free CLIP recognizer is not installed. Run: pip install -r requirements-vision.txt"
            )
        from .clip_backend import ClipRecognizer

        return ClipRecognizer()
    raise VisionUnavailable(f"Unknown VISION_BACKEND '{backend}'")
