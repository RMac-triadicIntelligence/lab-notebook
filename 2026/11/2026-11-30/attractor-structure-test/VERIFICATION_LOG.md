# Verification log — Attractor-Structure Test

Date: 30 November 2026
Timezone for all wall-clock stamps below: America/Chicago (CT, UTC-6)
Operator: GrokBot, History Seat

## Original artifact

- Path: `00_original_upload/attractor_structure_test.py`
- SHA-256 (before run, after run, and at packing):
  `aad5835cde296fd3fd7f2670bd245111c35d519ccd23a63828d5af663024cc5a`
- The file was not edited. No flags, no code changes, no redirected imports.

## Interpreter and libraries

System Python 3.13.5 (`/usr/bin/python3`) and `/workspace/venv-room/bin/python` both had numpy 2.5.5 but not scipy. GNU `time` (`/usr/bin/time`) was not installed.

A dedicated venv was created for this test only (not used to alter the original script):

```
python3 -m venv /workspace/venv-attractor
/workspace/venv-attractor/bin/pip install --upgrade pip
/workspace/venv-attractor/bin/pip install numpy scipy
```

- Interpreter: `/workspace/venv-attractor/bin/python`
- Python: 3.13.5 (main, Aug 10 2026, 12:06:59) [GCC 14.2.0]
- numpy: 2.5.5
- scipy: 1.18.1

Confirmed with:

```
/workspace/venv-attractor/bin/python -c "import sys,numpy,scipy; print(sys.executable); print(sys.version); print('numpy', numpy.__version__); print('scipy', scipy.__version__)"
```

## Run 1 (recorded as `01_run/stdout.txt` and `01_run/stderr.txt`)

Commands (GNU time unavailable; bash `TIMEFORMAT` plus `date` epoch stamps):

```
export TIMEFORMAT=$'real %R\nuser %U\nsys %S'
START=$(date +%Y-%m-%dT%H:%M:%S%z)
START_EPOCH=$(date +%s.%N)
{ time /workspace/venv-attractor/bin/python \
    /workspace/attractor-test-2026-11-30/00_original_upload/attractor_structure_test.py \
    > /workspace/attractor-test-2026-11-30/01_run/stdout.txt \
    2> /workspace/attractor-test-2026-11-30/01_run/stderr.txt; }
EC=$?
END_EPOCH=$(date +%s.%N)
END=$(date +%Y-%m-%dT%H:%M:%S%z)
```

- Start: 2026-11-30T10:57:02-0600 (America/Chicago)
- End:   2026-11-30T10:57:28-0600 (America/Chicago)
- real: 25.954 s
- user: 27.015 s
- sys:  0.117 s
- wall_seconds (epoch difference): 25.956 s
- exit_code: 0
- stderr: empty (0 bytes)
- Timing file: `01_run/time1.txt`
- A copy of this stdout/stderr is also kept as `01_run/stdout_run1.txt` and `01_run/stderr_run1.txt`

## Run 2 (determinism check)

Same command, writing to `01_run/stdout_run2.txt` and `01_run/stderr_run2.txt`.

- Start: 2026-11-30T10:58:03-0600 (America/Chicago)
- End:   2026-11-30T10:58:29-0600 (America/Chicago)
- real: 26.017 s
- user: 27.166 s
- sys:  0.128 s
- wall_seconds (epoch difference): 26.019 s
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
  /workspace/attractor-test-2026-11-30/02_checks/independent_checks.py
```

- Loads only the function definitions from the original file (everything before the banner print) via `exec`; does not modify the original.
- Re-runs the 120-init census with seed 20261130, the C4 LOW/nudge tests, and the C5 genesis grid and min-nudge series.
- Writes `02_checks/checks_output.txt`, `02_checks/checks_summary.json`, and `02_checks/census_terminals.npy`.
- Recomputed C1–C5 predicates all match the printed HOLDS verdicts.

Settlement addendum:

```
/workspace/venv-attractor/bin/python \
  /workspace/attractor-test-2026-11-30/02_checks/settlement_addendum.py
```

- Inspects residuals of the saved terminals in both logit space and state space.
- Continues the three LOW t=90 points for +200 time units with the same `solve_ivp` settings (Radau, rtol=1e-8, atol=1e-10, max_step=0.5).
- Output: `02_checks/settlement_addendum_output.txt`.

## Secret scan

Scanned every file that went into the packet (original script, run outputs, check scripts and outputs, reports, SHA256SUMS) for private keys, PEM blocks, API keys, bearer tokens, passwords, and connection strings. No matches. Clean.

## Packing

SHA256SUMS was built over every file under `00_original_upload/`, `01_run/`, `02_checks/`, plus `REPORT.md` and `VERIFICATION_LOG.md` (the sums file does not hash itself):

```
cd /workspace/attractor-test-2026-11-30
find 00_original_upload 01_run 02_checks REPORT.md VERIFICATION_LOG.md -type f | sort | xargs sha256sum > SHA256SUMS
sha256sum -c SHA256SUMS
```

`zip(1)` was not installed on the box. The packet was written with Python's `zipfile.ZipFile` (ZIP_DEFLATED) to:

`/workspace/attractor-test-2026-11-30/GrokBot_HistorySeat_AttractorStructure_Test_2026-11-30.zip`

containing `00_original_upload/`, `01_run/`, `02_checks/`, `REPORT.md`, `VERIFICATION_LOG.md`, and `SHA256SUMS`.

After packing, the zip was extracted to a temp dir and `sha256sum -c SHA256SUMS` confirmed every listed hash. The original script hash inside the zip was re-checked against `aad5835cde296fd3fd7f2670bd245111c35d519ccd23a63828d5af663024cc5a`.

Nothing was published.
