# Integrated depth pilot: artificial end-to-end validation

10 December 2026. **Software verification, not new biological evidence.**

## Executed result

[depth_pipeline.py](../../scripts/depth_pipeline.py) now runs the fixed fastp 0.23.4,
HISAT2 2.2.3 and unchanged E-MTAB counter, followed by the same-mask comparison.
[depth_synthetic_control.py](../../scripts/depth_synthetic_control.py) constructs
300 artificial paired FASTQ records, an artificial reference and an index. The
reference deliberately uses the counter's chromosome labels, lengths and event
coordinates, but is mostly N with deterministic artificial flank sequence. It is
not the human hg38 sequence, a disease model or experimental observations.

The actual tools recovered 60 eligible groups for each of the five events. The
full-depth QC was 600 SAM records, 300 groups, 300 eligible, zero marked duplicates
and zero rejected groups. Across seeds 101–105 at hash-retention fraction 1/2,
all 25 event-count differences were zero between reduced-input processing and
the corresponding mask on the full-depth alignment. This verifies the integration
for this fixture only. It is not evidence that real data have equal behavior.

An intentional negative control changed the expected STMN2 cryptic baseline from
60 to 61. The actual baseline remained 60 and execution stopped before any seed
directory or final comparison result was created. Cleanup reported no error.
See [native control evidence](synthetic-validation.json), the exact frozen
[successful plan](synthetic-execution-plan.json) and
[negative-control plan](synthetic-negative-plan.json).

The official fastp binary URL, digest, HISAT2 source commit/archive digest, native
tool identities and versions are recorded in the evidence. HISAT2 was compiled
from commit `0d244324f98de541bce04d45c75e83bc3522f7f4` using
`make -j2 hisat2-align-s hisat2-build-s`. Native binary hashes may differ after a
fresh build; every new execution freezes and verifies its actual binaries.

## Admission, execution and guards

The preparation command writes an exclusive, frozen execution plan. It does not
run fastp/HISAT2 or certify the large input files. Launch requires that plan's
SHA-256 and creates a single-use claim. The worker verifies all input, tool,
counter/helper, target and index identities under supervision before processing.
The public pilot's input MD5/size must agree with the archived pilot manifest;
its eight index identities must agree with the sealed hg38 index record.

Only A1/C1 are admitted in E-MTAB mode. The full-depth run must reproduce **all five
event counts and all five QC fields** from final_matrix.csv before any reduced
analysis. The original options and count definitions are preserved. Each library
has one full run and five serial reduced runs; no alternate libraries or seeds
are substituted. All intermediates remain in the new run root for inspection.
Existing inputs, reference and old outputs are neither overwritten nor deleted.

CPU affinity and per-process address-space limits are hard process restrictions.
The supervisor checks the combined process-group RSS, run-root size, free-space
reserve and elapsed wall time every 0.1 seconds. RSS and disk are sampled guards,
not kernel quotas, and may overshoot between samples. Python and native temporary
files are directed into the monitored run root. Failure or surviving descendants
blocks completion and triggers process-group termination; partial files remain
available for review. These controls are not isolation against hostile programs.

The synthetic execution limits were two CPUs, 180 seconds, 2 GiB sampled group
RSS, 4 GiB per-process address space, 1 GiB output and a 256 MiB free-space reserve.
Its observed runtime and peaks in the evidence do not predict real-study costs,
memory or runtime. Index construction was supervised separately under the same
limits; no biological raw inputs or paid cloud resources were acquired.

## Entry points

```sh
python scripts/depth_synthetic_control.py --directory /run/new-artificial-fixture --fastp /tools/fastp.0.23.4 --hisat2 /tools/hisat2 --builder /tools/hisat2-build
python scripts/depth_pipeline.py prepare /run/request.json /run/new-plan.json
python scripts/depth_pipeline.py run /run/new-plan.json PLAN_SHA256_FROM_PREPARATION
```

The synthetic constructor needs both small-index native executables beside the
HISAT2 wrappers, and PySAM 0.23.3. Replace path/hash placeholders before use. The
request has schema `ela-depth-request-v1`, mode `synthetic` or `emtab15433`, an
absolute input-manifest path, fastp/HISAT2 paths, index prefix and eight file
size/SHA-256 records, a new run root, expected baseline counts/QC and every limit
named in the supervisor. [Component input schema](SOFTWARE.md) describes the two
mate records; E-MTAB mode additionally requires their public-source MD5 values.
The archived synthetic plans illustrate the schema with observed local paths;
regenerate a plan for another environment rather than reusing those paths or
editing an already claimed plan. There is no downloader or paid resource launcher.

## Offline verification and real-data readiness

[39 local controls](integration-tests.json) pass with zero skips, failures or errors
on Python 3.12.16 / PySAM 0.23.3. These include the previous 26 pair-mask controls
and 13 plan/resource controls: changed inputs, incomplete index/expected QC,
wrong plan identity, single-use execution, CPU affinity, wall/RSS/disk stops,
leftover-child detection and cleanup. The actual native positive/negative controls
above are separate from the offline suite; ordinary CI does not download tools
or run those native controls.

[Workspace inventory](readiness.json): no exact A1/C1 source FASTQ filenames found
here. Their compressed total is 17,006,579,423 bytes and the eight reference shards
add 4,664,041,946 bytes: **21,670,621,369 bytes before any working files**. Observed
free space was 17,083,535,360 bytes. This comparison concerns holding both libraries
and the index simultaneously; it is not an estimate of the full working-set size
or a claim about renamed files or another host. Streaming/sequential acquisition
has not been implemented. Real execution still requires local exact inputs, the
sealed index, a verified environment and a justified resource allocation on a
host with sufficient capacity. No study-data reacquisition or paid launch has
been performed. The public 16-library measurement remains closed.
