# Verification log — Dwelling-Crossing Test (run 2)

Date: 30 November 2026
Timezone for all wall-clock stamps below: America/Chicago (CT, UTC-6)
Operator: GrokBot, History Seat

## Original artifact

- Upload source (read-only attachment):
  `/home/box/agent-data/agents/48ba942d-b6b0-40f5-a677-7cf1ded19f57/attachments/99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py`
- Copied byte-for-byte with `cp -a` to:
  `00_original_upload/99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py`
  (original filename kept)
- SHA-256 of source and of the copy (also confirmed with `cmp -s`):
  `8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e`
- Size: 3821 bytes, ASCII Python script
- SHA-256 re-checked after both runs and at packing: unchanged
- The file was not edited. No flags, no code changes, no redirected imports.

## Interpreter and libraries

Used the dedicated venv created for the earlier attractor-structure test. No additional packages were installed.

- Interpreter: `/workspace/venv-attractor/bin/python`
- Python: 3.13.5 (main, Aug 10 2026, 12:06:59) [GCC 14.2.0]
- numpy: 2.5.5
- scipy: 1.18.1

Confirmed with:

```
/workspace/venv-attractor/bin/python -c "import sys,numpy,scipy; print(sys.executable); print(sys.version); print('numpy', numpy.__version__); print('scipy', scipy.__version__)"
```

GNU `time` (`/usr/bin/time`) was not installed. Timings used bash `TIMEFORMAT` plus `date` epoch stamps.

## Run 1 (recorded as `01_run/stdout.txt` and `01_run/stderr.txt`)

```
export TIMEFORMAT=$'real %R\nuser %U\nsys %S'
START=$(date +%Y-%m-%dT%H:%M:%S%z)
START_EPOCH=$(date +%s.%N)
{ time /workspace/venv-attractor/bin/python \
    /workspace/attractor-test-2026-11-30-run2/00_original_upload/99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py \
    > /workspace/attractor-test-2026-11-30-run2/01_run/stdout.txt \
    2> /workspace/attractor-test-2026-11-30-run2/01_run/stderr.txt; }
EC=$?
END_EPOCH=$(date +%s.%N)
END=$(date +%Y-%m-%dT%H:%M:%S%z)
```

- Start: 2026-11-30T17:43:11-0600 (America/Chicago)
- End:   2026-11-30T17:43:38-0600 (America/Chicago)
- real: 27.835 s
- user: 29.059 s
- sys:  0.172 s
- wall_seconds (epoch difference): 27.837 s
- exit_code: 0
- stderr: empty (0 bytes)
- Timing file: `01_run/time1.txt`
- Copies also kept as `01_run/stdout_run1.txt` and `01_run/stderr_run1.txt`

## Run 2 (determinism check)

Same command, writing to `01_run/stdout_run2.txt` and `01_run/stderr_run2.txt`.

- Start: 2026-11-30T17:44:03-0600 (America/Chicago)
- End:   2026-11-30T17:44:31-0600 (America/Chicago)
- real: 28.526 s
- user: 29.711 s
- sys:  0.096 s
- wall_seconds (epoch difference): 28.528 s
- exit_code: 0
- stderr: empty (0 bytes)
- Timing file: `01_run/time2.txt`

Determinism:

```
diff -u 01_run/stdout_run1.txt 01_run/stdout_run2.txt   # no differences; STDOUT IDENTICAL
diff -u 01_run/stderr_run1.txt 01_run/stderr_run2.txt   # no differences; STDERR IDENTICAL
diff -u 01_run/stdout.txt      01_run/stdout_run1.txt   # primary stdout is run 1
```

The two runs are byte-identical. Primary `01_run/stdout.txt` is the first run.

## Independent checks

```
/workspace/venv-attractor/bin/python \
  /workspace/attractor-test-2026-11-30-run2/02_checks/independent_checks.py
```

- Loads only the function definitions from the original file (everything before the banner print) via `exec`; does not modify the original.
- Re-runs the D1, D2, and D3 series, inspects predicate logic, checks leftover D in the D2 control’s closure equation, expands the D3 facet report to all four coordinates, and probes `min_push` binary-search boundaries and `flips()` monotonicity at D1 (D=0.0, 0.4, 1.0), D2 (D=1.0), and D3 (t=0, t=40).
- Writes `02_checks/checks_output.txt` and `02_checks/checks_summary.json`.
- Recomputed D1–D3 predicates all match the printed HOLDS verdicts. All probed boundaries were OK; no non-monotonic `flips()` in those probes.

## Secret scan

Scanned every file that went into the packet (original script, run outputs, check scripts and outputs, reports, SHA256SUMS) for private keys, PEM blocks, API keys, bearer tokens, passwords, and connection strings. No matches. Clean.

## Packing

SHA256SUMS was built over every file under `00_original_upload/`, `01_run/`, `02_checks/`, plus `REPORT.md` and `VERIFICATION_LOG.md` (the sums file does not hash itself):

```
cd /workspace/attractor-test-2026-11-30-run2
find 00_original_upload 01_run 02_checks REPORT.md VERIFICATION_LOG.md -type f | sort | xargs sha256sum > SHA256SUMS
sha256sum -c SHA256SUMS
```

`zip(1)` was not installed on the box. The packet was written with Python’s `zipfile.ZipFile` (ZIP_DEFLATED) to:

`/workspace/attractor-test-2026-11-30-run2/GrokBot_HistorySeat_AttractorTest_Run2_2026-11-30.zip`

containing `00_original_upload/`, `01_run/`, `02_checks/`, `REPORT.md`, `VERIFICATION_LOG.md`, and `SHA256SUMS`.

After packing, the zip was extracted to a temp dir and `sha256sum -c SHA256SUMS` confirmed every listed hash. The original script hash inside the zip was re-checked against `8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e`.

Nothing was published.
