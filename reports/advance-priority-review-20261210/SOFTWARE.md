# Depth pilot software: offline components and limits

10 December 2026. Implemented selector, unchanged-counter adapter and comparison;
no study FASTQs acquired or processed. This is not a new biological result.

## Implemented behavior

[depth_pair_mask.py](../../scripts/depth_pair_mask.py) streams synchronized four-line
FASTQ records (plain or gzip), verifies complete original-byte SHA-256 and length,
and rejects malformed, mismatched or duplicate normalized pair identifiers. Only a
new output directory is written; failures remove that directory, and existing paths
are preserved. Two selected FASTQs, a disk-backed SQLite pair registry and a receipt
are produced. Both mates, order and qualities are retained unchanged.

The hash input is ASCII `ELA-depth-mask-v1`, a zero byte, decimal seed, a zero byte
and normalized pair identifier. Interpret SHA-256 as an unsigned big-endian integer
H. For fraction a/b, keep when `H*b < a*2**256`. The pilot CLI fixes a/b to 1/2 and
permits only seeds 101–105. The realized fraction need not equal exactly one half.
The algorithm is independent of Python's random-number generator. SQLite file-byte
identity is recorded per execution; it is not promised across SQLite versions.

The count adapter verifies the selection bundle, hg38 chromosome lengths and the
expected original counter hash, then passes whole retained query groups to the
unmodified E-MTAB counter. Unknown identifiers, repeated noncontiguous groups,
groups larger than eight records and unselected pairs in a reduced alignment stop
the operation. Raw names absent from the alignment are allowed because trimming
and `--no-unal` can remove pairs. Alignment QNAMEs must match the normalized raw
identifiers; no silent renaming is attempted. Counter-helper and target hashes,
alignment hash and PySAM version are recorded.

The comparison rejects mixed library/mask/code/target/version provenance and
invalid count shapes, and reports reduced-pipeline minus masked-full-alignment
support for each of the five events. Separate 20-group diagnostics are retained;
the two UNC13A edges are not summed. Full-depth baseline reproduction remains an
external prerequisite, not something proved by comparing these two result files.

## Entry points after input and resource admission

Prepare an input JSON with schema `ela-depth-inputs-v1`, a `library` identifier,
and `read1`/`read2` objects containing verified absolute `path`, complete original
`bytes` and lowercase `sha256`. A receipt records this manifest's hash. Supplying
a manifest does not certify its source or admit a biological design.

```sh
python scripts/depth_pair_mask.py sample --inputs /run/A1-inputs.json --output /run/A1-seed101 --seed 101
python scripts/depth_pair_mask.py count --alignment /run/A1-full.bam --bundle /run/A1-seed101 --kind full --counter-sha256 COUNTER_SHA256_FROM_EXECUTION_MANIFEST --output /run/A1-full-mask101.json
python scripts/depth_pair_mask.py count --alignment /run/A1-reduced101.bam --bundle /run/A1-seed101 --kind reduced --counter-sha256 COUNTER_SHA256_FROM_EXECUTION_MANIFEST --output /run/A1-reduced101.json
python scripts/depth_pair_mask.py compare --full /run/A1-full-mask101.json --reduced /run/A1-reduced101.json --output /run/A1-comparison101.json
```

Replace the uppercase hash placeholder with the pinned execution-manifest digest.
The reduced BAM must be generated separately by the frozen fastp/HISAT2 pipeline
from this bundle's selected FASTQs. The [integrated executor](PIPELINE.md) now provides supervised processing and has
passed native artificial-FASTQ controls. Real-study execution remains pending. The utility has no network or cloud-launch operation,
but it does not enforce disk, CPU or wall-time ceilings. All such limits, immutable
input/reference/code identities and environment checks belong in the future
execution manifest/runner before real use. One library/seed is processed per call.

## Verification actually performed

Python 3.12.16 and PySAM 0.23.3: [26 controls](../../tests/test_depth_pair_mask.py)
passed with zero skips, failures or errors; [machine-readable record](offline-tests.json).
They cover gzip integrity, complete hashes, pair identity/order/qualities, header
conventions, duplicate rejection, deterministic output, failure cleanup, preserved
existing outputs, group membership/contiguity, provenance compatibility and count
comparison. Generated BAMs exercise all five real target definitions through the
unchanged counter and retain its MAPQ rejection. A CLI smoke control covers sample,
count and compare. The original 26 BAM-component fixtures are constructed directly. The separate
[integrated validation](PIPELINE.md) now also runs actual fastp/HISAT2 on artificial
FASTQs; neither class of control is experimental evidence. Full-repository CI is a
separate check for the exact submitted commit.

```sh
python scripts/run_offline_tests.py test_depth_pair_mask.py --fail-on-skip --report /tmp/ela-depth-mask-tests.json
```

Runtime, storage growth and pair-identifier compatibility at real library scale
remain unmeasured. This component release does not establish pipeline equivalence,
biological independence, diagnostic accuracy or a new methodological discovery.
