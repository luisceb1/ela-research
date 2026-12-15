# Spent one-shot workflow archive

These 21 workflow definitions each ran their single authorised job and cannot
usefully run again. Most were gated on an exact one-time commit subject on a pull request; the PRJDB19918 Hetzner
pilot on a one-time launch-marker push; the rest were manual or path-triggered.
The first 20 are unchanged snapshots of the definitions at commit
[29b25b4](https://github.com/luisceb1/ela-research/tree/29b25b4601cc9e29798873ac9b7e658fe703b546/.github/workflows).

GitHub Actions only discovers workflows under .github/workflows, so moving them here
retires their triggers. The Zeng NMD source-gate definition (added later, triggered once when its pull request opened)
is an unchanged snapshot of
[8954bd2](https://github.com/luisceb1/ela-research/tree/8954bd2263fa6b965deaca3c5fd13fdeda9dc20f/.github/workflows).

Past runs, reports and historical branches keep their original
definitions. No script, input, report or result moved, and no analysis was re-run.

The two Hetzner definitions (hetzner-prjdb19918-pilot, hetzner-stmn2-pilot) can incur
cloud charges; they are kept for review only. To reuse one, review it and copy it back
under .github/workflows in a reviewed pull request.

Integrity check from the repository root:

```sh
(cd reproduction/spent-workflows && sha256sum -c SHA256SUMS)
```

Workflows kept active: tests, daily source watch, public-findings validation,
scientific-integrity checks, the two audit workflows, hetzner-expire, hetzner-smoke
and the private three/four-library pilots.
