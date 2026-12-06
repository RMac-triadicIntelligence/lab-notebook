# 2026-12-06: hash commitment for a 126-word code, A(29,12,12)

This entry records a fingerprint only. The code itself is not published here.

On December 6, 2026, the open commons search (run2 shakedown, pilot village) found a
binary constant-weight code of length 29, minimum distance 12, and weight 12 with 126 words.
That is above the 124 that Brouwer's table lists for A(29,12,12) on the same day.

- File: `n29w12_126_8f397779f708.hex` (one hex word per line)
- SHA-256: `8246dc7f057c6f79db4351bdebf04825f9b5dcf6cb1436e4db30a2b4aa62e1ae`
- Checks: the packet's `check.py 29 12 12` reports VALID, and a separate check confirmed
  126 distinct words, each of weight 12, with every pair at distance 12 or more.
- Route in the search: pilot 124, then a climber step to 125, then a dweller step that moved 20 words to reach 126.

Recorded at 3:15 PM CT, December 6, 2026. Commit date = filing date. No priority is claimed.

Rusty Williams McMurray · Soulshine
