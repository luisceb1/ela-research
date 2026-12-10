# BBBC001 held-out real-texture pilot — failed gate

10 December 2026. Run [48539236536](https://github.com/luisceb1/ela-research/actions/runs/48539236536), job 149126673351, frozen commit `fb8225b15cf83b7b0a0cace90f490f9bcb8bf11c`. HTTP 200, 854168-byte archive SHA-256 d6d4ad4743dc8dfdec23d6c769cbbfe495563221e37353f272617838bfddcd48. Six distinct original 512x512 single-frame grayscale TIFFs, source hashes and all 75 pair outcomes in BBBC001_RESULTS_FROM_LOG.json. CC BY-NC-SA 3.0; David Root and Anne Carpenter, BBBC001v1, Carpenter et al. 2006, Broad Bioimage Benchmark Collection. Noncommercial research; no pixel redistribution. Report hash from log, not independently rehashed artifact.

| Version | Controlled positives detected / 60 | Abstention | Structural review | Rejected | Distinct-file proxy alerts / 15 |
|---|---:|---:|---:|---:|---:|
| v0.1 | 60 | 0 | 0 | 0 | 0 |
| v0.2 | 38 | 20 | 0 | 2 | 0 |
| v0.4 | 38 | 0 | 20 | 2 | 0 |

All exact, flip, rotation, crop and crop-flip cases pass already in v0.2, so the exact fallback has no opportunity to improve them here. The other five transform groups account for 20 residual-low-information cases, relabelled structural_review (not candidates). Two JPEG cases remain residual_rejected. v0.4 fails the prespecified 54/60 candidate gate; both negative proxy alert limits pass. Review queue is an operational benefit only; no human verification performed. Six fields from one study; distinct-file pairs are not certified true negatives. No population inference or comparison of independent observations. This is a separate real-texture source from BBBC007 but still controlled transformations, not authentic publication reuse. Preserve failure, no retuning on this bank. Next: separate blot feasibility protocol, not a replacement for this result.
