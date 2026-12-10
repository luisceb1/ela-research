# Zeng source data Fig. 5c — rendered-placement diagnostic inconclusive

10 December 2026. Run [48582414662](https://github.com/luisceb1/ela-research/actions/runs/48582414662), job 149279483526, frozen commit af4bc5a0e779bba03b057611be7362845fd5e092. Technical execution success; all 18 PDF software controls passed. Exact 53,293-byte PDF hash and both decoded resource IDs/PNG hashes matched frozen receipts. Two unrotated placements, 157,320 sampled native pixel centers each. Both RGB mean absolute errors below 12 and luminance SDs above 8; neither Pearson correlation reaches the frozen .95 threshold. The diagnostic is inconclusive for both, not a software failure or a finding about the publication.

| Position | RGB MAE | Luminance Pearson r | Native SD | Rendered SD | Diagnostic |
|---|---:|---:|---:|---:|---|
| upper | 2.20582 | 0.54733 | 13.91838 | 25.45891 | inconclusive |
| lower | 1.04535 | 0.53311 | 9.11376 | 16.75100 | inconclusive |

Metadata artifact 16423251188 retrieved locally. Actual ZIP 995 bytes SHA-256 a9755d3b0d5fdacd6f61bc671c5491c0dd7e5d45437d5bb87cb16aea54fc3eb8, CRC passed, report.json SHA-256 12f48adc694ffaac007528f680eb3ffbf047bf10555af92704866a2d8fb611f0, both match receipts. Full report inspected independently of log summary; source PDF bytes not independently rehashed. JSON receipt is a log reconstruction.

## Posthoc algebraic diagnostic (not a new pixel experiment)

Given native/rendered population SDs sx,sy and correlation r, slope beta=r*sy/sx and centered residual SD=sy*sqrt(1-r^2) for least-squares rendered-on-native regression with intercept. Variance ratio=(sy/sx)^2, R^2=r^2. No means, masks or raw pixels available from metadata, so intercept, spatial localization, contribution of overlay vs interpolation or clipping, and actual pixel identity cannot be determined.

| Position | OLS slope | Rendered/native variance | Residual SD | R^2 |
|---|---:|---:|---:|---:|
| upper | 1.001162 | 3.345819 | 21.306914 | 0.299575 |
| lower | 0.979846 | 3.378209 | 14.172151 | 0.284203 |

Near-unit slopes with increased rendered variance are compatible with additional uncorrelated variation. Small mean absolute RGB differences can coexist with substantial correlation loss. Neither observation establishes the source or spatial concentration of differences. Possible explanations include page text/graphics overlay, compositing, interpolation, incorrect native-pixel sampling, and background dominance. No cause established. Do not select alternate metrics or lower the .95 cutoff after inspecting this result.

## Disposition

Both resources remain mechanically eligible but are not admitted for forensic screening. Manual review of the exact source PDF and corresponding rendered/native fields is still missing, as are an adequately validated real-blot detector and source-data rights review. Prior visual reference was not tied to exact source bytes. Close this automated diagnostic as inconclusive; no repeat download, no pairwise detector calls, no source/pixel distribution, no new claim of scientific irregularity. Reopen only on concrete input: a lawful exact source copy for local visual inspection with matching SHA-256, documented mapping and discrepancy assessment, or a separate suitable independent real-blot benchmark with known positive/negative ground truth and clear rights. Two original fields are not certified negatives. Even visual correspondence would not validate detector accuracy. Historical workflow manual-only. No new costs, contact, merge or publication.
