# Spend ledger — three-library pilot

Estimates, not invoices. Rate used for estimates: the code's gross cap of EUR 0.56/h (`cloud.check_price`); the net reference in the README is EUR 0.4423/h and was not verified. IPv4 and traffic are not included. The owner must check the Hetzner console. Rules: [AGENTS.md](../AGENTS.md#spending-authorisation--three-library-pilot-owner-decision-15-december-2026).

Envelope: EUR 5.00.

| Date | Run | Workflow | Duration | Outcome | Estimated cost (EUR) | Remaining (EUR) |
|---|---|---|---|---|---|---|
| 2026-12-15 | [49511117506](https://github.com/luisceb1/ela-research/actions/runs/49511117506) | private-three | 52 min | Failed in transport before alignment (cause in the sealed log; no library processed) | 0.49 | 4.51 |
| 2026-12-15 | [49532808725](https://github.com/luisceb1/ela-research/actions/runs/49532808725) | private-three | 15 min | Failed at stage `prefetch`: canary passed on FTP and HTTPS; first mate reached about 84 % over 5 resumed attempts, then `FAILURE CalledProcessError rc=18` (transfer closed); cleanup job succeeded | 0.14 | 4.37 |

Earlier four-library pilots on 13 and 14 December ran under separate approvals and are not counted here.
