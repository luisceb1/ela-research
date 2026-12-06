# E-MTAB-15433 second completion interruption — 6 December 2026

[Run 47670679089](https://github.com/luisceb1/ela-research/actions/runs/47670679089), commit `1a452096112f4f998f941e57cb58273ea38111fb`. A3 and A4 succeeded; B2 failed; eight subsequent jobs skipped. All individual and final independent cleanup checks succeeded; final cleanup 20:18:38 UTC. No matching resources remained.

Retrieved all three ZIPs; archive CRC and SHA-256 verified against GitHub.

| Label | Run | UNC13A canonical/left/right | STMN2 canonical/cryptic | Eligible groups |
|---|---|---|---|---:|
| A3 | ERR15368329 | 86/0/0 | 6650/1 | 51208999 |
| A4 | ERR15368330 | 92/0/0 | 7165/1 | 42408756 |

A3 artifact 16001465614 SHA-256 `009a9e9727de248364388a4b56601a5d02061cf6943590e062ff8f6afd30cdc3`; A4 artifact 16005571364 SHA-256 `22f82e61431247ecd4f2d22ee475b674ec2e8c127726237eab38f8828b40b9d6`. Both result identities and recorded input MD5/length receipts match the sealed manifest. No independent rehash of deleted FASTQs. Internal runtimes 6252.599720647 and 6054.008314515 seconds. A4 has more rejected groups than A3 (6959168 vs 3435603); retain QC variation. Seven libraries measured, five controls and two KD; no verified independent biological units.

B2 failure artifact 16007572423 SHA-256 `d1d778e22d8e38498096c7393db49ffdaf7e533b92aea95de84bfdefbcd44dd2`. Execution log: curl exit 28, timed out after 2400000 ms with 3538823745 of 3801763383 bytes received from the first mate. No result or complete input receipts; no alignment. Partial bytes deleted with host. The earlier recovery intentionally retries only connection establishment failures, not partial transfers. This was a transfer timeout, not a scientific outcome.

Last successful cumulative rounded budget EUR 1.886269. Failed B2 controller-to-cleanup interval ~46 min at verified EUR 0.269467/h; reserve one rounded hour EUR 0.269467. Updated conservative cumulative estimate EUR 2.155736, remaining EUR 4.844264 under EUR 7 nominal. Not provider invoice. Nine outstanding fixed libraries: B2/B3/B4/C2/C3/C4/D2/D3/D4. At unchanged rate, nine two-hour rounded charges would reach EUR 7.006142; last three-hour admission would require EUR 7.275609. Do not waive the admission guard.

Proposed recovery: allow bounded HTTP Range continuation of a partial timeout within the same lease, only after confirming range semantics, preserve exact length/MD5 validation and original outer deadline; never restart completed libraries or silently treat truncated inputs as valid. Test simulated timeout, resume, ignored Range and integrity failure before paid execution. Consider EUR 8 nominal completion-phase cap only with explicit operator approval. No new paid launch or retry authorized by this record. No complete study publication yet.

## Authorized second recovery — 6 December 2026

Operator approved the proposed bounded Range recovery and increase to EUR 8 nominal cumulative completion-phase allocation. Carry forward EUR 2.155736, including the two failed leases. Nine outstanding fixed runs only; exclude all seven completed libraries. [Preflight run 47698928826](https://github.com/luisceb1/ela-research/actions/runs/47698928826): 33/33 offline tests passed; first range preflight failed on connection establishment, one free retry succeeded with HTTP 206 and exact total sizes for both B2 mates. This does not guarantee connectivity from Hetzner. Range transport retains only validated partial bytes, checks exact Content-Range and Content-Length on each continuation, admits at most three attempts per mate for connection or partial transfer failures, preserves final exact byte length and MD5 checks, and retains original 138-minute remote deadline and three-hour lease reserve. No checksum or nonrecoverable response retry. Original counting and QC unchanged. At historical rate, nine two-hour rounded charges reach EUR 7.006142; estimate not provider invoice. Stop on failure, cleanup or budget gate; no automatic lease retries or scope increases. No new biological outcomes at preflight.
