# Train Your Own Heroine

**Train a character-consistent anime LoRA on a consumer laptop (32GB Apple Silicon) with zero API/cloud cost.**

Turn a general-purpose SDXL anime model into a character engine that draws *the same original character every time* — same face, same bangs, same eyes, same cel-shading — for brand illustration, comics, or animation pipelines.

> Full methodology write-up: see [`docs/`](docs/). A long-form technical report (EN/中文) is planned as a separate post; the repo docs cover the operational knowledge.

## Why

Prompt engineering cannot pin a character: "dark blue hair, green eyes" describes a *neighborhood* in latent space, not a *point*. This repo trains a **LoRA adapter (PEFT)** that collapses that neighborhood into your character:

| | Full fine-tune | **LoRA (this repo)** |
|---|---|---|
| Params touched | 100% (~6.5B) | **0.3% (~20M, rank 16)** |
| VRAM | 60GB+ | **~20GB** |
| Artifact | 6.9GB model | **109MB adapter** |
| Cost | $$$ cloud | **$0 — your laptop** |

## What's in the box

```
configs/
  char_template.toml        # training hyperparameters (proven recipe)
  dataset_template.toml     # tiered dataset: faces ×5 / ×3 / ×2, bodies ×1
scripts/
  make_contact_sheet.py     # numbered audit sheets: caption under every image
  overnight_ab.sh           # wait for training → generate A/B grid → notify
  sentinel.sh               # progress heartbeat + wired-memory watchdog
docs/
  DATA_GOVERNANCE.md        # poison taxonomy: what corrupts a LoRA and how to fight it
  FAILURE_LOG_TEMPLATE.md   # single-variable experiment log (the 8-launch postmortem format)
  APPLE_SILICON_NOTES.md    # silent deaths, the 7s/6min asymmetry, GPU exclusivity
dataset_template/           # empty tier structure + caption rules
```

**No training images are included.** Bring your own references (only material you have the rights to use). The pipeline, scripts, and evaluation methodology are the product.

## Quick start

```bash
# 1. Environment (Apple Silicon example)
uv venv .venv && source .venv/bin/activate
uv pip install pillow

# 2. Get the training scripts (sd-scripts) — kohya_ss is the GUI wrapper;
#    the CLI trainer we use is the underlying sd-scripts repo
git clone https://github.com/kohya-ss/sd-scripts.git
# note: requirements.txt ends with "-e ." which resolves against the CWD,
# so install from inside the sd-scripts directory
cd sd-scripts && uv pip install -r requirements.txt && cd ..

# 3. Get a base model (SDXL-family anime checkpoint) into models/
# 4. Put your reviewed images into dataset_template/ tiers (see its README)
# 5. Edit configs/*.toml — set your character name, paths, trigger word

# 6. Train (Mac: caffeinate prevents sleep mid-run)
caffeinate -dims .venv/bin/python sd-scripts/sdxl_train_network.py \
  --config_file configs/char_template.toml \
  --dataset_config configs/dataset_template.toml

# 7. A/B evaluation with fixed seed across checkpoints
bash scripts/overnight_ab.sh   # generates comparison grid, builds contact sheet
```

## The method in one page

1. **Base model**: any SDXL-family anime checkpoint (e.g. Animagine XL 4.0). The base sets your art style; the LoRA only teaches identity.
2. **Data**: 30–150 images, **reviewed one by one by eye**. Tier them: golden face crops ×5 repeats, cross-artist faces ×3, full bodies ×1.
3. **Train**: rank 16 / alpha 8, lr 5e-5 AdamW cosine, min-SNR-5, bf16, 2000 steps, checkpoint every 200.
4. **Evaluate**: fixed seed, fixed stress-test prompts, every checkpoint side by side on a contact sheet. Pick by curve, not by loss.
5. **Iterate**: one variable per run. Every failure becomes a permanent exclusion rule.

Key lesson from four iterations: **LoRA is a mirror — it learns exactly what you feed it, including what you didn't mean to.** Data governance is 70% of the work. See `docs/DATA_GOVERNANCE.md`.

## Requirements

- macOS Apple Silicon (M1–M5, 32GB recommended) or any 24GB+ CUDA GPU
- Python 3.11, [kohya sd-scripts](https://github.com/bmaltais/kohya_ss) on your path
- No API keys, no cloud accounts, no paid tokens

## License & ethics

- Code: MIT.
- You are responsible for your training data: use only images you have the right to use, and design **original** characters. Do not train on artists' work to clone their style, and never ship generated signatures/watermarks.

## Author

Built as the production pipeline for a one-person brand studio ([technical report](docs/)).
