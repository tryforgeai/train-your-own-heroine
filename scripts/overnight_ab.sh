#!/bin/bash
# overnight_ab.sh — wait for training to exit, then generate a fixed-seed A/B
# comparison grid across checkpoints and build a contact sheet for review.
#
# Usage:  bash overnight_ab.sh
# Edit the CONFIG block below once per character.

### CONFIG — edit these four lines ###
RUN_DIR="runs/YOUR_CHARACTER"                       # where checkpoints land
BASE="models/YOUR_BASE_MODEL.safetensors"
PROMPTS="eval/prompt_stress.txt eval/prompt_flagship.txt"   # one prompt per file
SEED=600                                            # fixed across ALL versions
### END CONFIG ###

OUT="$RUN_DIR/ab"
mkdir -p "$OUT"

echo "=== waiting for training to exit $(date '+%F %T') ==="
while pgrep -f sdxl_train_network > /dev/null; do sleep 60; done
sleep 30   # let the last checkpoint flush to disk

# One image per (checkpoint × prompt); ~6 min/image on MPS (see APPLE_SILICON_NOTES.md)
for CKPT in "$RUN_DIR"/*-step*.safetensors; do
  [ -f "$CKPT" ] || continue
  STEP_TAG=$(basename "$CKPT" | sed 's/.*-step0*//;s/.safetensors//')
  STEP_TAG=$(printf '%04d' "$((10#$STEP_TAG))")
  for P in $PROMPTS; do
    NAME=$(basename "$P" .txt)
    echo "=== $(date '+%T') $(basename "$CKPT") $NAME ===" >> "$OUT/ab.log"
    BEFORE=$(ls -t "$OUT"/*.png 2>/dev/null | head -1)
    python sd-scripts/sdxl_gen_img.py \
      --ckpt "$BASE" \
      --network_module networks.lora --network_weights "$CKPT" --network_mul 1.0 \
      --from_file "$P" --steps 32 --sampler euler_a --seed "$SEED" \
      --outdir "$OUT" >> "$OUT/ab.log" 2>&1
    # sdxl_gen_img names files by timestamp only; rename so the sheet is legible
    AFTER=$(ls -t "$OUT"/*.png 2>/dev/null | head -1)
    if [ -n "$AFTER" ] && [ "$AFTER" != "$BEFORE" ]; then
      mv "$AFTER" "$OUT/ab_${STEP_TAG}_${NAME}.png"
    fi
  done
done

# Build the review sheet
python scripts/ab_sheet.py "$OUT" "$OUT/ab_sheet.jpg"
echo "=== done $(date '+%T') — review $OUT/ab_sheet.jpg ==="
