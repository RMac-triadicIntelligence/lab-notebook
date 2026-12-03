# Verification log — Engine rebuild from equations

Date: 30 November 2026
Timezone for all wall-clock stamps below: America/Chicago (CT, UTC-6)
Operator: GrokBot, History Seat

## Sources packed in `00_original_upload/`

Copied with `cp -a` from the already-verified run folders, then re-hashed:

- `99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py`
  SHA-256 `8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e`
  (Dwelling-Crossing, last build)
- `attractor_structure_test.py`
  SHA-256 `aad5835cde296fd3fd7f2670bd245111c35d519ccd23a63828d5af663024cc5a`
  (Attractor-Structure, earlier build)

Neither source was edited. The rebuild does not modify them.

## What was written from the equations

- `01_EQUATIONS.md` — mathematics only, with a line citation on each equation, a plain-English line, the D2 control, the \(D^*(m)\) derivation, and a term-by-term comparison of the two sources. Genesis noted as out of scope.
- `02_rebuild/engine_rebuild.py` — a fresh implementation (own names and structure) of those equations. Provides natural-space rates, logit-space rates, logit integration (the original method), and natural-coordinate integration with clipping to \((10^{-9},1-10^{-9})\) as a cross-check.
- `03_verify/verify_rebuild.py` — loads original function definitions by `exec`-ing only the code above each script’s banner print, then compares. The rebuild was not changed after seeing the results.

## Interpreter and libraries

- Interpreter: `/workspace/venv-attractor/bin/python`
- Python: 3.13.5 (main, Aug 10 2026, 12:06:59) [GCC 14.2.0]
- numpy: 2.5.5
- scipy: 1.18.1
- No additional packages were installed.

Integrator settings in the rebuild match both sources: `solve_ivp`, method Radau, `rtol=1e-8`, `atol=1e-10`, `max_step=0.5`.

## Commands

```
/workspace/venv-attractor/bin/python \
  /workspace/engine-rebuild-2026-11-30/03_verify/verify_rebuild.py
```

That run started during this session on 30 November 2026 and finished at 18:02 America/Chicago, writing:

- `03_verify/verify_output.txt`
- `03_verify/verify_summary.json`
- `03_verify/census_rebuild.npy`
- `03_verify/census_original.npy`

Wall time for the verification script was about 146 seconds.

## Results (short)

- The two original free-running engines agree exactly (max RHS difference 0) at 1,000 random states.
- Rebuild vs either original: max logit RHS difference \(1.455192\times10^{-11}\) (median 0); max natural RHS difference \(5.329071\times10^{-15}\). Helpers agree with difference 0.
- Census, C4, and D1/D2/D3 tables match the originals exactly at the printed resolution. 120-init and 20-init logit terminals agree to at most one unit in the last place (\(2.22\times10^{-16}\)).
- Natural-coordinate cross-check: same C4 and D1 endpoint thresholds; terminal differences ~\(10^{-12}\) (HIGH) to \(1.8\times10^{-9}\) (C4 LOW).

Full numbers are in `REPORT.md` and `03_verify/verify_output.txt`.

## Secret scan

Scanned every file that went into the packet (both source scripts, equations note, rebuild, verify script and outputs, reports, SHA256SUMS) for private keys, PEM blocks, API keys, bearer tokens, passwords, and connection strings. No matches. Clean.

## Packing

SHA256SUMS was built over every file under `00_original_upload/`, `01_EQUATIONS.md`, `02_rebuild/`, `03_verify/`, `REPORT.md`, and `VERIFICATION_LOG.md` (the sums file does not hash itself):

```
cd /workspace/engine-rebuild-2026-11-30
find 00_original_upload 01_EQUATIONS.md 02_rebuild 03_verify REPORT.md VERIFICATION_LOG.md -type f | sort | xargs sha256sum > SHA256SUMS
sha256sum -c SHA256SUMS
```

`zip(1)` was not installed on the box. The packet was written with Python’s `zipfile.ZipFile` (ZIP_DEFLATED) to:

`/workspace/engine-rebuild-2026-11-30/GrokBot_HistorySeat_EngineRebuild_FromEquations_2026-11-30.zip`

containing `00_original_upload/`, `01_EQUATIONS.md`, `02_rebuild/`, `03_verify/`, `REPORT.md`, `VERIFICATION_LOG.md`, and `SHA256SUMS`.

After packing, the zip was extracted to a temp dir and `sha256sum -c SHA256SUMS` confirmed every listed hash. Both original script hashes inside the zip were re-checked against the values above.

Nothing was published.
