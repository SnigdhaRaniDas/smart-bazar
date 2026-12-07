import io
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import vision
from app.collector.sample import generate
from app.vision import Prediction, prepare_image


def jpeg(color=(200, 30, 30), size=(2000, 1500)):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


class FakeRecognizer:
    name = "fake"

    def predict(self, data):
        return [Prediction("hilsa", 0.8), Prediction("unknown", 0.1)]


@pytest.fixture()
def client(monkeypatch, tmp_path):
    from app.main import app
    from app.routers import vision as vision_router

    monkeypatch.setattr(vision_router, "get_recognizer", lambda: FakeRecognizer())
    monkeypatch.setattr(vision_router, "PHOTOS_DIR", tmp_path)
    with TestClient(app) as c:
        c.photos = tmp_path
        yield c


def test_prepare_image_shrinks_and_converts():
    out = prepare_image(jpeg())
    img = Image.open(io.BytesIO(out))
    assert img.format == "JPEG" and max(img.size) == 1024
    with pytest.raises(vision.BadImage):
        prepare_image(b"not an image")


def test_recognize_returns_items_with_prices(db, client):
    generate(db, days=3)
    r = client.post("/api/recognize", files={"photo": ("fish.png", jpeg(), "image/png")})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["backend"] == "fake"
    first, second = body["guesses"]
    assert first["item"]["slug"] == "hilsa" and first["price"]["price_min"] > 0
    assert second["item"] is None and second["price"] is None
    assert client.post("/api/recognize", files={"photo": ("x.png", b"junk", "image/png")}).status_code == 422


def test_feedback_saves_photo(db, client):
    r = client.post("/api/recognize/feedback", files={"photo": ("f.png", jpeg(), "image/png")},
                    data={"item": "rui"}, headers={"X-Client-Id": "device-123456"})
    assert r.status_code == 200
    assert len(list((client.photos / "rui").glob("*.jpg"))) == 1
    assert client.post("/api/recognize/feedback", files={"photo": ("f.png", jpeg(), "image/png")},
                       data={"item": "nope"}, headers={"X-Client-Id": "device-123456"}).status_code == 404


def test_unavailable_backend(monkeypatch, db):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("VISION_BACKEND", "nonsense")
    vision.get_recognizer.cache_clear()
    with pytest.raises(vision.VisionUnavailable):
        vision.get_recognizer()
    vision.get_recognizer.cache_clear()


def test_claude_backend_parses_structured_output(monkeypatch):
    from app.vision.claude_backend import SCHEMA, ClaudeRecognizer

    calls = {}

    class FakeMessages:
        def create(self, **kw):
            calls.update(kw)
            text = json.dumps({"guesses": [{"slug": "katla", "confidence": 0.7}, {"slug": "rui", "confidence": 0.2}]})
            return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text=text)])

    fake = SimpleNamespace(beta=SimpleNamespace(messages=FakeMessages()))
    preds = ClaudeRecognizer(client=fake).predict(prepare_image(jpeg()))
    assert [(p.slug, p.confidence) for p in preds] == [("katla", 0.7), ("rui", 0.2)]
    assert calls["model"] == "claude-opus-5-5" and calls["fallbacks"] == "default"
    assert calls["output_config"]["format"]["schema"] is SCHEMA
    assert calls["messages"][0]["content"][0]["source"]["media_type"] == "image/jpeg"
    assert "unknown" in SCHEMA["properties"]["guesses"]["items"]["properties"]["slug"]["enum"]


def test_clip_is_default_and_reports_missing_install(monkeypatch):
    import importlib.util

    monkeypatch.delenv("VISION_BACKEND", raising=False)
    monkeypatch.setattr(importlib.util, "find_spec", lambda name: None)
    vision.get_recognizer.cache_clear()
    with pytest.raises(vision.VisionUnavailable, match="CLIP"):
        vision.get_recognizer()
    vision.get_recognizer.cache_clear()
