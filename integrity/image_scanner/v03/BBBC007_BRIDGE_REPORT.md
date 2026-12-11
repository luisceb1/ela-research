# Real-texture bridge — first local control

10 December 2026. Frozen protocol commit `e9498f734c9fa237d59ee784cfe16b6bbc803b5a`. The [BBBC007](https://bbbc.broadinstitute.org/BBBC007) 32-image fluorescence bridge has a documented public-domain waiver. Direct local download failed; bounded runner [48535384065](https://github.com/luisceb1/ela-research/actions/runs/48535384065) latest status in_progress/pending. No BBBC007 pixel result asserted.

## Executed independent fallback control

One CC0 quantitative-phase image from scikit-image 0.26.0, [cell](https://scikit-image.org/docs/0.26.x/api/skimage.data.html#skimage.data.cell), Müller et al. DOI 10.1364/OE.26.010729. Source PNG 74,183 bytes, 550x660, SHA-256 `8d23a7fb81f7cc877cd09f330357fc7f595651306e84e17252f6e0a1b3f61515`. Both copied detector files matched pinned repository Git blobs exactly. Local Python used the same fixed transformation recipe, not an execution of the runner script itself. Version and result receipts in local_cell_control.json. No image bytes committed.

Both v0.1 and v0.2 detected the exact byte duplicate, abstained on all nine non-exact positive variants (JPEG70/50, resize, flip, rotation, intensity, crop, crop flip, combined). Global SD 23.88955 >8; Gaussian high-pass SD 0.849689 <2, triggering stage-1 low-information guard prior to geometry or residual verification. This is a real-texture coverage failure for this image, not evidence that the v0.2 second stage rejects these duplicates. Abstention is not a negative classification. No negative pairs or population performance estimate. No new threshold, no retry/tuning.

Next: inspect BBBC007 run after completion. For future development, separate structurally informative smooth images from truly blank images, using a distinct development bank and separate held-out evaluation; maintain abstention where forensic evidence is insufficient. Neither the synthetic success nor this single-image failure certifies general real-world performance. BioFors original-pixel access remains unresolved. No merge, website change, paid infrastructure or contact.
