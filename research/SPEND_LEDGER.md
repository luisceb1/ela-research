# Spend ledger — three-library pilot

Estimates, not invoices. Rate used for estimates: the code's gross cap of EUR 0.56/h (`cloud.check_price`); the net reference in the README is EUR 0.4423/h and was not verified. IPv4 and traffic are not included. The owner must check the Hetzner console. Rules: [AGENTS.md](../AGENTS.md#spending-authorisation--three-library-pilot-owner-decision-15-december-2026).

Envelope: EUR 5.00.

| Date | Run | Workflow | Duration | Outcome | Estimated cost (EUR) | Remaining (EUR) |
|---|---|---|---|---|---|---|
| 2026-12-15 | [49511117506](https://github.com/luisceb1/ela-research/actions/runs/49511117506) | private-three | 52 min | Failed in transport before alignment (cause in the sealed log; no library processed) | 0.49 | 4.51 |
| 2026-12-15 | [49532808725](https://github.com/luisceb1/ela-research/actions/runs/49532808725) | private-three | 15 min (11:47:31–12:02:17 UTC, job times) | Failed at stage `prefetch` (`CalledProcessError rc=18`) with a `CONTROLLER RuntimeError` line; cleanup job succeeded; no library processed | 0.14 | 4.37 |
| 2026-12-15 | [49541962870](https://github.com/luisceb1/ela-research/actions/runs/49541962870) | private-three | 6 min (12:39:21–12:45:12 UTC, job times) | Failed at stage `prefetch` (`CalledProcessError rc=63`) with a `CONTROLLER RuntimeError` line; cleanup job succeeded; no library processed. Cause: the chunked download passed `--max-filesize` over FTP, where curl compares it with the whole file | 0.06 | 4.31 |
| 2026-12-15 | [49544649742](https://github.com/luisceb1/ela-research/actions/runs/49544649742) | private-three | about 112 min: server created 12:54:14 UTC, deleted by the agent at 14:46 UTC | Failed at stage `prefetch` (`ValueError`, `CONTROLLER RuntimeError`): both mates of the positive-control library were fetched in 71 chunks each; mate 1 passed MD5, mate 2 failed MD5. No library aligned. The controller's cleanup and the verification job failed (Hetzner API HTTP 504), and the server, its primary IP and SSH key stayed up for about 47 more minutes until the agent deleted them through the API with `launch.py cleanup`; zero matching resources remained afterwards | 1.04 | 3.27 |

Earlier four-library pilots on 13 and 14 December ran under separate approvals and are not counted here.
