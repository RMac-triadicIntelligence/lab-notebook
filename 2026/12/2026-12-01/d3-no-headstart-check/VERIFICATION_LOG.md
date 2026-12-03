# Verification log — D3 no-head-start check

Date: 1 December 2026, America/Chicago (UTC−6)
Seat: GrokBot, History Seat

## Paths

- Work: `/workspace/attractor-test-2026-12-01-d3check/`
- Original (untouched): `/workspace/attractor-test-2026-11-30-run2/00_original_upload/99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py`
  - mtime: 30 November 2026, 17:42:37 America/Chicago
  - sha256: `8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e`
- Read-only copy used for import: `00_original_upload/99996ee0….py` (same sha256, chmod a-w)
- Check script: `d3_no_headstart_check.py`
- Prediction (written 6:51 AM CT, before any run of this check): `PREDICTION.md`

## Environment

- `/workspace/venv-attractor/bin/python` — Python 3.13.5
- numpy 2.5.5, scipy 1.18.1
- `PYTHONUNBUFFERED=1`

## Import method

The engine was **imported** from the original file, not rewritten. `make_f`, `run`, `min_push`, `sig`, `logit`, `hill`, and `LOW` come from that source. Because the original has no `__main__` guard, the check verifies sha256 and execs the file only through the `LOW` / `Ds` assignments; the D1–D3 driver is not executed on official runs.

Arm B’s wait uses `make_f_facet_clamp` in the check script, a parallel of the original D-clamp (clamped values in the ODEs, zero derivatives on the clamped variables, unclamped state in the logit denominator). After the wait, `min_push` is always called with the imported free-running `make_f()`.

## Commands and timings

Prediction file written first, at 6:51:17 AM CT. Check script written at 6:52:48 AM CT.

A first import attempt at 6:52:54–6:54:06 AM CT used a plain module load and therefore re-ran the original driver (stdout saved as `01_run/stdout_run0_import_side_effect.txt`). The loader was then changed in the check script only. Official runs:

```
cd /workspace/attractor-test-2026-12-01-d3check
/workspace/venv-attractor/bin/python d3_no_headstart_check.py
```

- Run 1 (6:54:52–6:55:33 AM CT): EXIT=0, WALL_SECONDS=41.508, stderr empty
- Run 2 (6:55:33–6:56:15 AM CT): EXIT=0, WALL_SECONDS=41.258, stderr empty

`cmp` on `01_run/stdout_run1.txt` and `01_run/stdout_run2.txt`: identical. Deterministic at this environment.

## Results (official)

Arm A min push: 0.28, 0.26, 0.25, 0.24, 0.24, 0.24, 0.24 at t=0,1,2,4,8,20,40. D: 0.020, 0.559, 0.802, 0.960, 0.998, 1.000, 1.000.

Arm B: the same min-push series; facets stay at 0.001; D matches A to three decimals.

Arm C at original D3 times: 0.15, 0.15, 0.17, 0.22, 0.24, all MATCH. Extra times: t=2 → 0.16, t=8 → 0.19.

The original 30 November file was not written to.

## Prediction file dates

- `PREDICTION.md` mtime: 1 December 2026, 06:52:17 America/Chicago
- First official clean run started: 06:54:52 America/Chicago
