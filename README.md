# Train Your Own Heroine

**Train a character-consistent anime LoRA on a consumer laptop (32GB Apple Silicon) with zero API/cloud cost.**

Turn a general-purpose SDXL anime model into a character engine that draws *the same original character every time* — same face, same bangs, same eyes, same cel-shading — for brand illustration, comics, or animation pipelines.

> Full methodology write-up: see [`docs/`](docs/). A long-form technical report (EN/中文) is planned as a separate post; the repo docs cover the operational knowledge.

## Why

Prompt engineering cannot pin a character: "dark blue hair, green eyes" describes a *neighborhood* in latent space, not a *point*. This repo trains a **LoRA adapter (PEFT)** that collapses that neighborhood into your character:

| | Full fine-tune | **LoRA (this repo)** |
|---|---|---|
| Params touched | 100% (3.47B) | **1.6% (57M, rank 16)** |
| Memory | needs gradients and optimizer state for every parameter (several times the model size) | **fits a 32GB Mac** (12–19GB wired memory observed during training) |
| Artifact | 6.9GB model | **~114MB adapter** |
| Cost | $$$ cloud | **$0 — your laptop** |

## What's in the box

```
configs/
  char_template.toml        # training hyperparameters (proven recipe)
  dataset_template.toml     # tiered dataset: faces ×5 / ×3 / ×2, bodies ×1
scripts/
  preflight.py              # check model, data, captions and trigger word before training
  make_contact_sheet.py     # numbered audit sheets: caption under every image
  overnight_ab.sh           # wait for training → generate A/B grid → notify
  sentinel.sh               # progress heartbeat + wired-memory watchdog
docs/
  DATA_GOVERNANCE.md        # poison taxonomy: what corrupts a LoRA and how to fight it
  FAILURE_LOG_TEMPLATE.md   # single-variable experiment log (the 8-launch postmortem format)
  APPLE_SILICON_NOTES.md    # silent deaths, the 7s/6min asymmetry, GPU exclusivity
dataset_template/           # empty tier folders + caption rules (contents are git-ignored)
```

**No training images are included.** Bring your own references (only material you have the rights to use). The pipeline, scripts, and evaluation methodology are the product.

## Quick start

Verified end to end on an M5 MacBook with 32GB (200-step trial run). CUDA is untested.
You need [uv](https://docs.astral.sh/uv/), git, and about 20GB of free disk.
Run every command from the repo root.

```bash
# 1. Environment + trainer (sd-scripts)
uv venv -p 3.11 .venv && source .venv/bin/activate
git clone https://github.com/kohya-ss/sd-scripts.git
# requirements.txt ends with "-e .", so install from inside the directory
cd sd-scripts && uv pip install -r requirements.txt torch torchvision && cd ..

# 2. Base model (6.9GB; check its license on the model page)
hf download cagliostrolab/animagine-xl-4.0 animagine-xl-4.0.safetensors --local-dir models
```

**3. Add your data.** Put images into the `dataset_template/` tiers, each with a
same-named `.txt` caption (see [dataset_template/README.md](dataset_template/README.md)).
Empty tiers are skipped with a warning.

**4. Write the test prompts like your captions.** In `sample_prompts.txt`,
`eval/prompt_stress.txt` and `eval/prompt_flagship.txt`, replace `my_trigger` with the
first tag of your captions and `STYLE_TAGS` with the style and character tags your
captions share (for example `long hair, dark blue hair, 1980s anime, cel shading`).

This matters more than it looks. The LoRA ties your caption tags to the images. In our
test, the same LoRA, seed and scene gave a modern glossy look with `masterpiece, best
quality` in the prompt, and the trained retro look once those were replaced by the
caption's style tags. Do not add quality tags that never appeared in your captions.

```bash
# 5. Check the setup. Fix everything it reports before training.
python scripts/preflight.py

# 6. Train (2000 steps: measured 3h52m on an M5/32GB with 192 images; a checkpoint every 200)
mkdir -p runs/my_character
caffeinate -dims python sd-scripts/sdxl_train_network.py \
  --config_file configs/char_template.toml \
  --dataset_config configs/dataset_template.toml \
  > runs/my_character/train.log 2>&1

# 7. A/B comparison across checkpoints, same seed
bash scripts/overnight_ab.sh   # measured 51 min for 10 checkpoints x 2 prompts; result: runs/my_character/ab/ab_sheet.jpg
```

Memory matters: on a 32GB Mac, close browsers and other apps first. In our run, swap use
slowed training from about 6 s/step to 16 s/step until other apps were closed.

In a second terminal, `tail -f runs/my_character/train.log` shows progress and
`bash scripts/sentinel.sh` prints a heartbeat every 15 minutes.

For a quick smoke test first, set `max_train_steps = 200`, `save_every_n_steps = 100`
and `sample_every_n_steps = 100` in `configs/char_template.toml` (about 10 minutes of
training). This proves the pipeline works, not that the character looks right.

`save_state = true` keeps a resumable state folder next to every checkpoint. Set it to
`false` if disk space is tight.

## The method in one page

1. **Base model**: any SDXL-family anime checkpoint (e.g. Animagine XL 4.0). The base sets your art style; the LoRA only teaches identity.
2. **Data**: 30–150 images, **reviewed one by one by eye**. Tier them: golden face crops ×5 repeats, cross-artist faces ×3, full bodies ×1.
3. **Train**: rank 16 / alpha 8, lr 5e-5 AdamW cosine, min-SNR-5, bf16, 2000 steps, checkpoint every 200.
4. **Evaluate**: fixed seed, fixed stress-test prompts, every checkpoint side by side on a contact sheet. Pick by curve, not by loss.
5. **Iterate**: one variable per run. Every failure becomes a permanent exclusion rule.

Key lesson from four iterations: **LoRA is a mirror — it learns exactly what you feed it, including what you didn't mean to.** Data governance is 70% of the work. See `docs/DATA_GOVERNANCE.md`.

## Requirements

- macOS Apple Silicon (M1–M5, 32GB recommended) or any 24GB+ CUDA GPU
- Python 3.11 and [kohya-ss/sd-scripts](https://github.com/kohya-ss/sd-scripts) (cloned in step 1)
- No API keys, no cloud accounts, no paid tokens

## License & ethics

- Code: MIT.
- You are responsible for your training data: use only images you have the right to use, and design **original** characters. Do not train on artists' work to clone their style, and never ship generated signatures/watermarks.

## Author

Built as the production pipeline for a one-person brand studio ([technical report](docs/)).
