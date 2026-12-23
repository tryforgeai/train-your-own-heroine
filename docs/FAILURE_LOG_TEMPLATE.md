# Single-variable experiment log — template

The loop that converges: one variable per run, every failure attributed.
This template is the postmortem format from a real eight-launch battle
(2× data poison, sleep-state process kill, a shell-glob bug, silent MPS death —
all resolved by keeping the training command frozen and changing only data).

```
## Run N — <date/time>
CONFIG      : <hash or note — should be IDENTICAL across runs unless the
              variable under test is a training parameter>
DATASET     : <tier counts: faces_gold ×5 / faces_ext ×3 / ...>
VARIABLE    : <the ONE thing changed this run>
RESULT      : <steps reached / poisoned? / crashed? / clean>
DIAGNOSIS   : <root cause, with evidence: log tail, vm_stat, sample image>
ACTION      : <exactly one change for the next run>
PERMANENT   : <any new standing rule discovered>
```

## Evaluation protocol (fixed-seed A/B)

- Every version is judged on the **same seed**, same prompts, same sampler.
- Two test scenes minimum: a known-hard scene (stress test) + the flagship scene.
- Review a contact sheet of all checkpoints side by side; pick by the
  face-evolution curve, not by training loss.
- Acceptance criteria are written down *before* the run (e.g. "no color blobs,
  four canonical facial features present, resembles the reference character").

## Poison register (append-only)

| Date | Image class | Poison type | Evidence | Rule adopted |
|---|---|---|---|---|
| | | | | |
