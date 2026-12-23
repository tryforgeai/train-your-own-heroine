# dataset_template/ — bring your own references

**No images are shipped in this repo.** Populate these tiers with material you
have the right to use (your own art, licensed assets, or properly collected
references for an *original* character).

```
dataset/
  faces_gold/     5–10 best face crops      → num_repeats 5   (identity anchor)
  faces_ext/      faces by OTHER artists of  → num_repeats 3   (generalization —
                  the same character traits                     prevents style capture)
  faces/          remaining face crops       → num_repeats 2
  full/           full-body scenes           → num_repeats 1   (outfits/poses/scenes)
```

Rules:
- Every image gets a sibling `.txt` caption (Danbooru tags, ≤75 tokens) starting
  with your isolated trigger word.
- Face crops: square-ish, face fills ≥60% of frame, short edge ≥768px.
- Review every image and caption full-size before it enters a tier
  (see ../docs/DATA_GOVERNANCE.md).
- One variable per training run: change the dataset OR the hyperparameters,
  never both.
