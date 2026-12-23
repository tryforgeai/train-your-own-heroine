import runpy
import sys

import pytest
from PIL import Image

import ab_sheet
from conftest import ROOT


def run(monkeypatch, src, out):
    monkeypatch.setattr(sys, "argv", ["ab_sheet.py", str(src), str(out)])
    ab_sheet.main()


@pytest.mark.parametrize("count,rows", [(1, 1), (4, 1), (5, 2), (9, 3)])
def test_grid_size(tmp_path, monkeypatch, make_png, capsys, count, rows):
    for i in range(count):
        make_png(tmp_path / "in" / f"{i:02d}.png")
    out = tmp_path / "sheet.jpg"
    run(monkeypatch, tmp_path / "in", out)
    assert Image.open(out).size == (1200, rows * 460)
    assert f"({count} images" in capsys.readouterr().out


def test_images_placed_in_name_order(tmp_path, monkeypatch, make_png):
    make_png(tmp_path / "in" / "b.png", color="blue")
    make_png(tmp_path / "in" / "a.png", color="red")
    out = tmp_path / "sheet.png"
    run(monkeypatch, tmp_path / "in", out)
    sheet = Image.open(out).convert("RGB")
    assert sheet.getpixel((20, 20)) == (255, 0, 0)
    assert sheet.getpixel((320, 20)) == (0, 0, 255)


def test_empty_dir_exits(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="no images"):
        run(monkeypatch, tmp_path, tmp_path / "sheet.jpg")


@pytest.mark.parametrize(
    "available,attempts", [(("dejavu",), 1), (("Menlo",), 2), ((), 2)]
)
def test_font_fallback(tmp_path, monkeypatch, make_png, fonts, available, attempts):
    make_png(tmp_path / "in" / "a.png")
    tried = fonts(available)
    run(monkeypatch, tmp_path / "in", tmp_path / "sheet.jpg")
    assert len(tried) == attempts
    assert (tmp_path / "sheet.jpg").exists()


def test_script_entry_point(tmp_path, monkeypatch, make_png):
    make_png(tmp_path / "in" / "a.png")
    out = tmp_path / "sheet.jpg"
    monkeypatch.setattr(sys, "argv", ["x", str(tmp_path / "in"), str(out)])
    runpy.run_path(str(ROOT / "scripts" / "ab_sheet.py"), run_name="__main__")
    assert out.exists()


@pytest.mark.parametrize("ext", ["jpg", "jpeg", "webp"])
def test_other_image_formats(tmp_path, monkeypatch, make_png, ext):
    make_png(tmp_path / "in" / f"a.{ext}")
    run(monkeypatch, tmp_path / "in", tmp_path / "sheet.jpg")
    assert (tmp_path / "sheet.jpg").exists()
