"""Photo recognition with Claude's vision API."""

import base64
import json
import os

import anthropic

from ..catalog import ITEMS
from . import Prediction

MODEL = os.getenv("VISION_MODEL", "claude-opus-5-5")
SLUGS = [slug for slug, *_ in ITEMS]

SYSTEM = (
    "You identify fresh food in photos taken by shoppers at Bangladeshi bazars. "
    "Choose only from the catalogue below, using the slug. Bangladeshi fish look alike, so "
    "use the details: hilsa (ilish) is silvery, flat-sided with a forked tail and no stripes; "
    "rui has a reddish tint on its scales and a small head; katla has a very large head and "
    "upturned mouth; pangas is smooth, scaleless and grey-white; tilapia is dark with vertical "
    "bars; golda shrimp has long blue claws. If the photo shows none of the catalogue items, "
    "or is too unclear, answer 'unknown'. List up to 3 guesses, best first, with honest "
    "confidence from 0 to 1 that add up to at most 1.\n\nCatalogue (slug: English / Bangla):\n"
    + "\n".join(f"{slug}: {en} / {bn}" for slug, en, bn, *_ in ITEMS)
)

SCHEMA = {
    "type": "object",
    "properties": {
        "guesses": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "slug": {"type": "string", "enum": SLUGS + ["unknown"]},
                    "confidence": {"type": "number"},
                },
                "required": ["slug", "confidence"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["guesses"],
    "additionalProperties": False,
}


class ClaudeRecognizer:
    name = "claude"

    def __init__(self, client: anthropic.Anthropic | None = None):
        # Reads ANTHROPIC_API_KEY (or an `ant auth login` profile) automatically.
        self.client = client or anthropic.Anthropic()

    def predict(self, jpeg: bytes) -> list[Prediction]:
        response = self.client.beta.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM,
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
            # If the model declines a request, retry on a fallback model chosen by the server.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                 "data": base64.standard_b64encode(jpeg).decode()}},
                    {"type": "text", "text": "Which catalogue item is this?"},
                ],
            }],
        )
        if response.stop_reason == "refusal":
            return [Prediction("unknown", 0.0)]
        text = next((b.text for b in response.content if b.type == "text"), "")
        guesses = json.loads(text).get("guesses", []) if text else []
        out = [Prediction(g["slug"], max(0.0, min(1.0, float(g["confidence"])))) for g in guesses[:3]]
        return out or [Prediction("unknown", 0.0)]
