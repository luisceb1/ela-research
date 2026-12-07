# E-MTAB-15433 third interruption and final four recovery — 7 December 2026

[Run 47699062764](https://github.com/luisceb1/ela-research/actions/runs/47699062764), commit `7d9eab8e5a9ef7f75189b5f68f3a4b7c23e67103`. B2, B3, B4, C2, C3 succeeded. C4 failed; D2–D4 skipped. Independent final cleanup succeeded at 05:45:16 UTC; no matching pilot resources remained.

Retrieved ZIPs and checked CRC and SHA-256 against GitHub; the following are actual per-library result values, not independently rehashed raw FASTQs.

| Label | Run | UNC13A canonical/left/right | STMN2 canonical/cryptic | Eligible groups |
|---|---|---|---|---:|
| B2 | ERR15368332 | 97/0/0 | 7968/4 | 43536700 |
| B3 | ERR15368333 | 91/0/0 | 8132/2 | 42697806 |
| B4 | ERR15368334 | 91/0/0 | 8431/1 | 45975846 |
| C2 | ERR15368336 | 7/21/33 | 507/2199 | 53161390 |
| C3 | ERR15368337 | 8/24/29 | 406/1611 | 40778661 |

| Artifact ID | SHA-256 |
|---|---|
| 16013097916 | 21d3e43dfcf05420921db56c6d230d1ec170a5d7855d21d77dc43bba8532dfbc |
| 16017531331 | f637e3bb2c727059d0e28b50f39878d8e5d2c5cfe8d2cd212eb3d4869bf1f35c |
| 16022052759 | a5a83a53beb7feea47e75c30be45517be8e2d5ac35b4b43fb949a3c08fcd9d73 |
| 16027757097 | 701053b35de6876cae0dd4c48d35a67e08c33bd756b3ec8adc893a2ea3ff6e66 |
| 16031393632 | f9e772ef957879c7addc6e7a618b9559b9b2dfb4f89d9b914768118e60b04ded |
| 16033257555 (failed C4) | 7c7ff89ab5692feccd1973bf78471f53aac4eb88da6b8b7642ed8b09cbddd228 |

C4: curl 18 on second mate; retained 576967745/4062185751 bytes; two subsequent curl 7 connection failures; no result. Partial bytes deleted with host. Last successful cumulative nominal ledger EUR 4.850406; failed C4 controller-through-cleanup interval ~29 minutes at EUR 0.269467/h, reserve one rounded hour. Updated conservative cumulative estimate EUR 5.119873; EUR 2.880127 remains under EUR 8 nominal completion-phase cap. Not invoice. Four two-hour rounded charges at historical rate yield EUR 7.275609; three-hour admission reserve before final lease would require EUR 7.545076. No increase.

Operator authorized recovery of C4, D2, D3, D4 only, retaining the original methods, fixed thresholds, source integrity checks and stop/cleanup gates. Up to five attempts per mate, progressive 15/45/90/120-second waits for recoverable transport errors only; existing Range semantics, size and MD5 checks, 138-minute remote deadline and 3-hour lease reserve unchanged. No automatic paid lease retry. All previous completed libraries excluded. Twelve libraries measured (eight control, four KD); all eight controls zero for both UNC13A edges, three KD pass both 20-group diagnostics, C1 partial. Technical descriptive observations, not biological replicates or causal conclusions. Publication of complete study pending final results and audit.

## Preflight — 7 December 2026

[Run 47788449856](https://github.com/luisceb1/ela-research/actions/runs/47788449856): 42/42 offline tests passed, including five-attempt progressive waits, partial continuation, invalid response rejection and budget carry-forward. First range probe encountered curl 7; one free retry succeeded on both C4 mates (HTTP 206 and exact sealed total sizes). This verifies source range semantics from GitHub Actions, not connectivity from a paid host. Ready for the authorized four-library one-time launch. No new raw outcomes.
