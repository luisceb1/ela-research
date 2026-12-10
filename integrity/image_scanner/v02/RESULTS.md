# SIA-05 v0.2 — held-out synthetic evaluation

10 December 2026. **Synthetic gate passed in local execution; not a real-image admission decision.** Protocol and code frozen in commit `fac5e48b336f1d6a8208dbc5172ad7f35d8381fc` before the new bank was generated. Local Git blob hashes for all four Python files matched the repository. Development used the previously failed 12-base v0.1 bank; the new seed and all derived seed ranges are disjoint. Both versions compared identical generated input bytes.

| Metric | v0.1 | v0.2 |
|---|---:|---:|
| Positive pairs | 160 | 160 |
| True-positive candidates | 157 | 157 |
| False negatives | 3 | 3 |
| Recall | 98.125% | 98.125% |
| Negative pairs | 170 | 170 |
| False-positive candidates | 16 | 0 |
| Negative candidate rate | 9.4118% | 0% |
| Negative no candidate | 152 | 168 |
| Negative abstention | 2 | 2 |
| Positive abstention | 0 | 0 |

All exact copies, JPEG70, resize, flip, rotation, intensity, crop, crop flip and resize+flip+JPEG70 positives were found (16/16 each). JPEG50: 13/16, with identical three stage-1 misses in both versions (cases 8, 11, 14). No additional positive loss due to residual verification. All 16 v0.1 false-positive candidates (8 shared layout and 8 shared layout transformed) rejected, residual correlations -0.0112462 to 0.0331522. Verified positive residual scores: JPEG70 0.4132–0.4256, detected JPEG50 0.2798–0.3019, resize+flip+JPEG70 0.3288–0.3547. Two low-information negatives abstain, not correct negative classifications. No candidate on the 16 independently generated shared-layout crop negatives in either version. All per-group counts and rejected scores recorded.

## Reproducibility

Local execution: Python 3.13.5, NumPy 2.3.5, Pillow 12.3.0, OpenCV 4.13.0, single-thread BLAS/OMP. Exit 0. Local pair and summary SHA-256 receipts retained in local_benchmark.json. Run with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python integrity/image_scanner/benchmark_v02.py <new-output-dir>`. GitHub [v0.2 run 48532920873](https://github.com/luisceb1/ela-research/actions/runs/48532920873) was still installing dependencies at last observation; pinned-environment outcome not yet verified.

The earlier [v0.1 runner 48531292196](https://github.com/luisceb1/ela-research/actions/runs/48531292196) has now finished: logs confirm 96/96 positives, 6/80 false-positive candidates, 2 abstentions, failure of the gate, matching local classification outcomes. Python 3.14.4 / NumPy 2.2.6 / Pillow 12.0.0 / OpenCV 4.12.0. This supersedes its pending runner status only, not its failed outcome.

## Limits and decision

The bank uses only 16 base panels from the same synthetic generator family as development; pair outcomes are dependent. Zero observed false positives does not estimate a zero population rate. No validation against real scientific images, no complete PDF/panel extraction, no copy-move within a single panel, no arbitrary-angle rotation or scale search for crops, no calibrated noise-source attribution. The verifier only checks the first selected geometry returned by v0.1; other geometries could be missed. Heavy compression missed at retrieval stage. Grayscale 8-bit conversion can lose information in high-bit-depth/color scientific images. No batch CLI/corpus admission enforcement yet. No misconduct classifier.

Next gate: separately approve and freeze a small lawful, annotated real-image benchmark (e.g. documented BioFors subsets or other openly licensed panels with verifiable ground truth); validate licensing and class definitions, cap acquisition, compare positives and hard negatives, retain failures, require human review. No real paper corpus scan or claim of scientific error from synthetic success. No threshold tuning on held-out bank, merge, website change, paid compute or contact.
