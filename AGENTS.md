# Instructions for coding agents

Goal: get a user from a fresh clone to a trained character LoRA.

1. Follow the "Quick start" in README.md in order, from the repo root.
2. Run `python scripts/preflight.py` and fix what it reports before training.
3. Do a 200-step smoke test first (see README), then the full 2000 steps.
4. Training and image generation cannot share the GPU. Run one at a time.

Rules:
- Test prompts must reuse the tags from the training captions. Quality tags such as "masterpiece" that are not in the captions change the look.
- The user supplies the images. Do not download or scrape training data.
- Keep tokens (for example HF_TOKEN) in environment variables, never in files inside this repo.
- Never commit images, captions, models or run outputs, and never use `git add -f`.
- After changing code: `uv pip install -r requirements-dev.txt && python -m pytest`.
