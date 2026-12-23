# Apple Silicon (MPS) training notes — what the docs don't tell you

Hard-won operational knowledge from running SDXL LoRA training and inference on
a 32GB M-series laptop. None of this is in official documentation.

## 1. Silent process death

Training processes can vanish with **no traceback** (signal-level kill). Detect
it with a watchdog, not by noticing your loss curve stopped:

- Monitor **wired memory** (`vm_stat`): sustained growth then a dead process is
  the signature. Practical ceiling: **~15GB wired = machine needs a restart**
  before the next run.
- Pair every long run with `caffeinate -dims` (display/idle/disk/system sleep
  locks) — one unexplained death was traced to a system sleep event.
- Run `scripts/sentinel.sh`: periodic heartbeat + wired-memory alarm.

## 2. The 7-second / 6-minute asymmetry

The 32 denoising steps of an 832×1216 image take **~7 seconds**. Saving the
image can then take **~6 minutes** at 0.5% CPU. This is memory-pressure paging,
not deadlock. The rule: **observe, don't kill** — give a post-diffusion idle
process several minutes before judging it dead.

## 3. GPU exclusivity

Training and inference cannot share the GPU; running both loses both ways.
One GPU job at a time, enforced by convention or by a lock script.

## 4. Prompt-length crash

Prompts beyond ~75 tokens trigger **silent death** on MPS inference — no error,
just a vanished process. Keep prompts short; move detail into negative prompts
or the model itself.

## 5. GUI vs CLI

A native Swift/Metal frontend (e.g. Draw Things) loads the same LoRA and
generates in seconds — use it for rapid parameter experiments. The Python CLI
is for batch production. Same diffusion math; use each where it is strong.
