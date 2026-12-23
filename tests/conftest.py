import sys
from pathlib import Path

import pytest
from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


@pytest.fixture
def make_png():
    def _make(path, size=(64, 96), color="red"):
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", size, color).save(path)
        return path

    return _make


@pytest.fixture
def fonts(monkeypatch):
    """Control which font paths load; returns the list of paths attempted."""
    default = ImageFont.load_default()

    def _set(available=()):
        tried = []

        def fake_truetype(path, size, *a, **k):
            # Pillow's load_default() may call truetype() with a file object.
            if not isinstance(path, str):
                return real(path, size, *a, **k)
            tried.append(path)
            if any(part in path for part in available):
                return default
            raise OSError(path)

        real = ImageFont.truetype
        monkeypatch.setattr(ImageFont, "truetype", fake_truetype)
        return tried

    return _set
