# Local controlled blot feasibility — gate failed

10 December 2026. Frozen protocol commit 50f49c403098a45239fdf8254e4582fc82617598; all eight checks passed on that commit. Full local JSON independently reopened in the current container: 51,727 bytes, SHA-256 642613f08cff81075dd7f5eee5f4ba56ee6726e1b0a0c92011112c6a397d2b2c, 30 rows, execution completed, scientific gate false. Exact PDF and both resource identities checked by the executed runner. No cross-original comparison, no source/pixel distribution.

| Version | Positive candidates | Positive abstentions | Positive structural review | Negative candidates |
|---|---:|---:|---:|---:|
| v0.1 | 11/20 | 9 | 0 | 0/10 |
| v0.2 | 2/20 | 18 | 0 | 0/10 |
| v0.4 | 10/20 | 5 | 5 | 0/10 |

v0.4 detected both exact, flip, rotation, crop and flipped-crop pairs. All JPEG70, JPEG50, resize, intensity and combined resize/flip/JPEG positives remained unverified. Eight synthetic shared-layout negatives returned no_candidate; two blanks abstained. The 18/20 positive-candidate gate failed. Source luminance SD/highpass SD: upper 13.779083/4.004686, lower 9.023174/1.951680. Lower fails initial highpass threshold for non-byte-identical pairs, upper non-exact pairs return residual_low_information at stage 2. Two distinct bottlenecks. No tuning on this bank. Local Python 3.13.5, OpenCV 4.13.0, NumPy 2.3.5, Pillow 12.3.0, pypdfium2 5.8.0. Original local run used extracted verbatim helper functions, not full helper-module blob verification. This is a feasibility pilot on two compressed rasters of one paper, not independent validation or real-blot specificity. Do not admit Zeng to forensic screening. Metadata only; full report supplied separately to user.

