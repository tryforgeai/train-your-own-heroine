#!/usr/bin/env python3
"""preflight.py — check the setup before spending hours on training.

Usage (from the repo root):  python scripts/preflight.py
Exits 1 and lists every problem found.
"""
import importlib.util
import sys
import tomllib
from pathlib import Path

TRAIN_CONFIG = "configs/char_template.toml"
DATASET_CONFIG = "configs/dataset_template.toml"
PROMPTS = ("sample_prompts.txt", "eval/prompt_stress.txt", "eval/prompt_flagship.txt")
MODULES = ("torch", "torchvision", "diffusers", "transformers", "accelerate", "PIL")
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
PLACEHOLDERS = ("my_trigger", "STYLE_TAGS")


def check(root: Path) -> list[str]:
    problems = [
        f"Python package missing: {m} (activate .venv, see README step 1)"
        for m in MODULES
        if importlib.util.find_spec(m) is None
    ]
    if not (root / "sd-scripts/sdxl_train_network.py").is_file():
        problems.append("sd-scripts/ not found (README step 1)")

    with open(root / TRAIN_CONFIG, "rb") as fh:
        model = tomllib.load(fh)["parameters"]["pretrained_model_name_or_path"]
    if not (root / model).is_file():
        problems.append(f"base model not found: {model} (README step 2)")

    with open(root / DATASET_CONFIG, "rb") as fh:
        subsets = tomllib.load(fh)["datasets"][0]["subsets"]
    for name in PROMPTS:
        path = root / name
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            problems += [f"{name} still contains the placeholder {p} (README step 4)" for p in PLACEHOLDERS if p in text]
    total, triggers = 0, set()
    for subset in subsets:
        folder = root / subset["image_dir"]
        if not folder.is_dir():
            continue
        for image in sorted(folder.iterdir()):
            if image.suffix.lower() not in IMAGE_EXTS:
                continue
            total += 1
            caption = image.with_suffix(".txt")
            text = caption.read_text(encoding="utf-8").strip() if caption.is_file() else ""
            if text:
                triggers.add(text.split(",")[0].strip())
            else:
                problems.append(f"no caption for {image.relative_to(root)}")
    if total == 0:
        problems.append("no images in any dataset tier (README step 3)")
    if len(triggers) > 1:
        problems.append(f"captions start with different trigger words: {sorted(triggers)}")
    elif triggers:
        trigger = triggers.pop()
        for name in PROMPTS:
            path = root / name
            if not path.is_file() or trigger not in path.read_text(encoding="utf-8"):
                problems.append(f"{name} does not contain the trigger word '{trigger}' (README step 4)")
    return problems


def main() -> None:
    problems = check(Path.cwd())
    if problems:
        sys.exit("\n".join(f"- {p}" for p in problems))
    print("preflight OK")


if __name__ == "__main__":
    main()
