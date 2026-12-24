import runpy
import shutil

import pytest

import preflight
from conftest import ROOT


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A complete, valid setup built from the real configs."""
    shutil.copytree(ROOT / "configs", tmp_path / "configs")
    for rel in ("sd-scripts/sdxl_train_network.py", "models/animagine-xl-4.0.safetensors",
                "dataset_template/faces/a.png", "dataset_template/faces/.gitkeep"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).touch()
    (tmp_path / "dataset_template/faces/a.txt").write_text("hero_x, 1girl")
    (tmp_path / "eval").mkdir()
    for name in preflight.PROMPTS:
        (tmp_path / name).write_text("masterpiece, hero_x")
    monkeypatch.setattr(preflight.importlib.util, "find_spec", lambda m: object())
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_valid_setup_passes(repo, capsys):
    preflight.main()
    assert "preflight OK" in capsys.readouterr().out


def test_missing_pieces_are_all_reported(repo, monkeypatch):
    monkeypatch.setattr(preflight.importlib.util, "find_spec", lambda m: None if m == "torchvision" else object())
    shutil.rmtree(repo / "sd-scripts")
    shutil.rmtree(repo / "models")
    shutil.rmtree(repo / "dataset_template")
    with pytest.raises(SystemExit) as err:
        preflight.main()
    for text in ("torchvision", "sd-scripts", "base model", "no images"):
        assert text in str(err.value)


def test_caption_and_trigger_problems(repo):
    (repo / "dataset_template/faces/b.jpg").touch()
    assert any("no caption" in p for p in preflight.check(repo))
    (repo / "dataset_template/faces/b.txt").write_text("other, 1girl")
    assert any("different trigger" in p for p in preflight.check(repo))


def test_prompts_without_trigger(repo):
    (repo / "sample_prompts.txt").write_text("my_trigger")
    assert [p for p in preflight.check(repo) if "sample_prompts.txt" in p]


def test_entry_point_reports_empty_setup(tmp_path, monkeypatch):
    shutil.copytree(ROOT / "configs", tmp_path / "configs")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit):
        runpy.run_path(str(ROOT / "scripts/preflight.py"), run_name="__main__")


def test_placeholders_left_in_prompts(repo):
    (repo / "eval/prompt_stress.txt").write_text("hero_x, 1girl, STYLE_TAGS")
    assert any("STYLE_TAGS" in p for p in preflight.check(repo))
    (repo / "eval/prompt_stress.txt").write_text("hero_x, my_trigger")
    assert any("my_trigger" in p for p in preflight.check(repo))
