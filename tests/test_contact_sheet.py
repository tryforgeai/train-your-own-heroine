import runpy
import sys

import pytest
from PIL import Image, ImageDraw

import make_contact_sheet
from conftest import ROOT


def run(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["make_contact_sheet.py", *map(str, args)])
    make_contact_sheet.main()


@pytest.fixture
def drawn(monkeypatch):
    """Capture every label drawn onto a sheet."""
    texts = []
    real = ImageDraw.ImageDraw.multiline_text

    def spy(self, xy, text, *a, **k):
        texts.append(text)
        return real(self, xy, text, *a, **k)

    monkeypatch.setattr(ImageDraw.ImageDraw, "multiline_text", spy)
    return texts


def test_single_sheet_keeps_output_name(tmp_path, monkeypatch, make_png):
    for i in range(6):
        make_png(tmp_path / "in" / f"{i}.png")
    out = tmp_path / "audit.jpg"
    run(monkeypatch, tmp_path / "in", out)
    assert Image.open(out).size == (2100, 1120)


def test_pagination(tmp_path, monkeypatch, make_png):
    for i in range(7):
        make_png(tmp_path / "in" / f"{i}.png")
    run(monkeypatch, tmp_path / "in", tmp_path / "audit.jpg", "--per-sheet", 3)
    names = sorted(p.name for p in tmp_path.glob("*.jpg"))
    assert names == ["audit_01.jpg", "audit_02.jpg", "audit_03.jpg"]


def test_captions_paired_and_kept_whole(tmp_path, monkeypatch, make_png, drawn):
    make_png(tmp_path / "in" / "a.png")
    make_png(tmp_path / "in" / "b.png")
    (tmp_path / "in" / "a.txt").write_text("x" * 200, encoding="utf-8")
    run(monkeypatch, tmp_path / "in", tmp_path / "audit.jpg")
    name, *lines = drawn[0].splitlines()
    assert (name, "".join(lines)) == ("a.png", "x" * 200)
    assert drawn[1] == "b.png"


def test_empty_dir_exits(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="no images"):
        run(monkeypatch, tmp_path, tmp_path / "audit.jpg")


@pytest.mark.parametrize(
    "available,attempts", [(("dejavu",), 1), (("Menlo",), 2), ((), 2)]
)
def test_font_fallback(tmp_path, monkeypatch, make_png, fonts, available, attempts):
    make_png(tmp_path / "in" / "a.png")
    tried = fonts(available)
    run(monkeypatch, tmp_path / "in", tmp_path / "audit.jpg")
    assert len(tried) == attempts


def test_script_entry_point(tmp_path, monkeypatch, make_png):
    make_png(tmp_path / "in" / "a.png")
    out = tmp_path / "audit.jpg"
    monkeypatch.setattr(sys, "argv", ["x", str(tmp_path / "in"), str(out)])
    runpy.run_path(str(ROOT / "scripts" / "make_contact_sheet.py"), run_name="__main__")
    assert out.exists()


def test_caption_fits_its_cell(tmp_path, monkeypatch, make_png, drawn):
    make_png(tmp_path / "in" / "a.png")
    (tmp_path / "in" / "a.txt").write_text("1girl, " * 20, encoding="utf-8")
    run(monkeypatch, tmp_path / "in", tmp_path / "audit.jpg")
    assert max(len(line) for line in drawn[0].splitlines()) <= 50


def test_long_caption_never_truncated_and_fits_cell(tmp_path, monkeypatch, make_png, drawn):
    """The audit sheet exists to review captions in full: no truncation, and the
    cell must grow so the last text line stays inside its 560px+ cell."""
    caption = ("1girl, solo, dark blue hair, blunt bangs, green eyes, school uniform, "
               "sailor collar, classroom, chalkboard, desks, window light, "
               "holding book, looking away, upper body, " + ", ".join(f"tag{i}" for i in range(40)))
    assert len(caption) > 300  # exercise the case that used to overflow
    make_png(tmp_path / "in" / "a.png")
    (tmp_path / "in" / "a.txt").write_text(caption, encoding="utf-8")
    run(monkeypatch, tmp_path / "in", tmp_path / "audit.jpg")
    sheet = Image.open(tmp_path / "audit.jpg")

    # full caption present, nothing cut (wrapping eats break spaces, so
    # compare with all spaces removed)
    joined = "".join(drawn[0].splitlines()).replace(" ", "")
    assert caption.replace(" ", "") in joined

    # text bottom stays inside the cell: TEXT_TOP + lines * LINE_HEIGHT + pad <= height
    import make_contact_sheet as m
    n_lines = len(drawn[0].splitlines())
    assert m.TEXT_TOP + n_lines * m.LINE_HEIGHT + 14 <= sheet.height


@pytest.mark.parametrize("ext", ["jpg", "jpeg", "webp"])
def test_other_image_formats(tmp_path, monkeypatch, make_png, drawn, ext):
    make_png(tmp_path / "in" / f"a.{ext}")
    run(monkeypatch, tmp_path / "in", tmp_path / "audit.jpg")
    assert drawn == [f"a.{ext}"]
