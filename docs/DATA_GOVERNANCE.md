# Data Governance for Character LoRA — the poison taxonomy

LoRA adapters learn with ~1.6% of the base model's parameters (57M of 3.47B, measured from the safetensors headers). That makes them
**mirrors**: they learn exactly what you feed them — including what you didn't
mean to feed them. Data governance is 70%+ of the total effort. These rules come
from four real training iterations; each entry was paid for with a failed run.

## The poison table

| Poison source | Symptom in output | What worked / didn't |
|---|---|---|
| Pixel-art style images | Collage-like doll heads with lantern hair by step 200 | Caption rewrite + 2× down-weighting: **both failed, twice, identically**. Only physical removal worked |
| Artist signatures / watermarks | Model generates signatures | Remove image |
| Source-work logos / text | Copyright elements leak into generations | Remove image |
| Multi-character frames | `2girls` drift into solo prompts | Remove image |
| Sheer / see-through material | Leaks into every full-body generation | Crop face only; never admit the body |
| Off-spec features (wrong eye color, black hair without blue tint) | Identity dilution — faces average toward mush | Reject at curation, don't hope training will average it out |

## The core law

> **The toxicity is in the pixels, not the semantics.**
> Caption text cannot reach pixel-distribution-level contamination. Rewriting
> captions and re-weighting samples *cannot* cure a style-level poison. Once a
> poison is confirmed, deletion is the only cure.

## Caption rules

- Danbooru-tag style, **≤75 tokens** (longer prompts trigger *silent* crashes on some inference backends).
- An **isolated trigger word** that never mixes with semantic tags.
- **Human-verify every caption against its image** on numbered contact sheets
  (`scripts/make_contact_sheet.py`). In one real pass, ~15% of captions had
  drifted to the wrong image. Batch pipelines miss this; eyes don't.

## Curation workflow

1. Collect candidates; **review every image full-size** — hair length and eye
   color are unreliable at thumbnail size (a whole batch of 152 images passed
   thumbnail review and was rejected wholesale at full size: wrong hair length).
2. Build numbered contact sheets with captions printed under each image.
3. Reject poisons at curation time; log every rejection with a reason.
4. Only after the audit passes does anything enter a training directory.
