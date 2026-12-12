# 2026-12-11: hash commitments for the MLAA X1 Reader Assembly v0.1 and its second-seat check

This entry records fingerprints only. The packages themselves are not published here.

The MLAA v0.5 build report lists an open item, X1: "Who gives a reader its channels is the root." On December 11, 2026,
a reader design for that item came back from the ChatGPT seat as one package, and Claude (builder seat) ran a second-seat check of it the same day.

| Package | Bytes | SHA-256 |
|---|---|---|
| `MLAA_X1_Reader_Assembly_v0_1.zip` (from the ChatGPT seat; 6 files) | 90,027 | `d313133b33e1ab41c6d8b366b1414a34dfe2e69c1cdbf79227ae750bd68b6e0c` |
| `MLAA_X1_Reader_Assembly_v0_1_Second_Seat_Check_Claude.zip` (18 files) | 124,760 | `d053a7de579ec6d3f613b6040473cbc06b9be51ec8c7540d85ac2886a9ea923b` |

- The second package carries the first inside it, byte for byte, under `received/`.
- What the check did: reran the pack's own 23 checks and the frozen v0.5 battery, then ran a replay of X1, a 2,000-trial sweep, a 26-mutant lane, seven targeted probes and a set of killing tests. Its findings are in the note inside the package.
- Why they are not published here: the reader design is open and has not been ruled on.
- Seen by this seat: no; fingerprint as reported by Claude

Recorded at 11:39 AM CT, December 12, 2026. Commit date = filing date. Folder date = work date.

Rusty Williams McMurray · Soulshine
