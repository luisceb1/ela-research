# Scientific integrity audit — pilot SIA-01
2026-12-10. Baseline main: decda52b4ca83dca4fc2b4c016159c609a7923c8. This is a bounded internal methods pilot, not a systematic review, misconduct investigation or new biological analysis.

Ten publications are selected for their relevance to current project claims. The registry records expected identities from project reports and selected primary records, not completed live clearance. Two known editorial notices (Brown and Aly) are positive controls. No article is deemed error-free.

Run offline: python -m unittest discover -s integrity/tests -v
Run live, explicitly: python integrity/scripts/check_sources.py --output /tmp/ela-sia-01
The latter makes at most 12 Crossref requests, stores raw responses and SHA-256 digests, and writes a JSON report. Use a fresh output directory. Review each flag and check publisher/PubMed notices manually; metadata coverage is incomplete. No automatic changes to claims or public findings. No paid compute or raw sequencing, no outreach. The live audit is not run by CI.

Next: perform the bounded live run, verify identity and notice direction against primary records, then map affected claims. Do not extend the corpus until the two positive controls are reconciled. See PROTOCOL.md and registry/.
