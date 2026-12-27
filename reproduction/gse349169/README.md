# GSE349169 · Whole-cell RNA sequencing in four motor neuron lines

[Full-depth AARS1 report](REPORT.md) · [Boundary study](PILOT.md) · [AARS1 extension plan](PLAN.md) · [Study](https://doi.org/10.1038/s41593-026-02524-5) · [GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE349169) · [ENA](https://www.ebi.ac.uk/ena/browser/view/PRJNA1537506)

This is an exploratory reanalysis of an existing perturbation experiment. It does not test efficacy, patient prognosis, or neuronal rescue. The sequences in junctions.tsv are local flanks from the public GRCh38 reference. The repository excludes donor-level clinical records, raw reads, positive read lists and read identifiers.

## Offline replay

Use Python 3.11 or newer, from this directory, without optimization (assertions are part of validation). The offline analysis uses the standard library only. Run these commands in a disposable checkout. For a boundary-only replay, pass --pilot to both analyse.py and audit.py and omit checks.py, which requires the full outputs. Rerun without this flag to restore all results.

    sha256sum --quiet -c SHA256SUMS
    python analyse.py
    python audit.py
    python checks.py
    sha256sum --quiet -c SHA256SUMS
    python test_rules.py
    g++ -O3 -std=c++17 paired.cpp -o paired
    python synthetic.py

The second calculation checks all within-line permutations using rational arithmetic, the coverage decisions, the line omissions, sample totals and the matrix summaries. Six rule tests and 325 synthetic paired reads exercise both strands, anchor thresholds, both mates, the artificial mate boundary and the response and coverage gates. No random seed is needed.

## Reading the tables

- design.tsv names the four run accessions per sample. PRJNA1537506.tsv supplies the public run metadata. The study has four paired biological lines, 20 GSM samples and 80 files. No line was discarded. Gene names refer to the target of siRNA treatment. Scramble is non-targeting siRNA and Untreated is a separate comparison.
- inputs/expression.tsv counts fragments in each first and last million pairs. RP5 uses v50_no_top. BEAN1 uses v50. These require two gene-specific 31-base windows in one mate, with starting positions separated by at least 10 bases. The v50 flag requires specificity in GENCODE 28, 44 and 50. The no_top rule removes any pair carrying one of 16 selected keys crossing the ENST00000641784 junction. The all rule uses 28 and 44. The RP5 comparison with untreated cells as the denominator was added for description. The two original internal plans are archived in Spanish.
- results/expression.tsv reports ratios of pooled counts with equal sampling denominators. Each row contains an effect, four ratios with one line omitted and numerators out of 16 sign assignments. The direction is up for RP5 and down for BEAN1. Some auxiliary RP5 counts can be zero in an individual line. None is used to replace the primary result.
- inputs/matrix.tsv and the two matrix effect tables summarize exonic features from the same material. R uses the median of ratios across rows positive in all samples. CPM uses column totals. The matrix and sequence methods differ, and both use the same samples.
- events.tsv specifies inclusive introns, one-based, in GRCh38. AL and AR are genomic left and right AARS1 cryptic edges. AB is the competing junction. S0 and SB are STMN2 cryptic and competing junctions. A, B, B2 and D are local and distal SYNE1 events. The junction reader counts one vote per pair and event if either mate matches exactly on both sides. Anchor 16 is primary. Anchor 12 checks sensitivity. A match does not establish unique placement. No 24- or 32-base signature matched contiguously in the UCSC hg38 assembly used for the pilot.
- inputs/junctions.tsv contains the two boundary tranches. inputs/interior.tsv contains the remaining pairs. Full is their union, with each pair counted once per event. results/samples.tsv gives both (one pair crossing both AL and AR), distinct (AL + AR − both), and VF = (AL + AR)/(AL + AR + 2 AB). This last quantity counts edges. It is not a molecule fraction. The column bilateral requires both coverage and at least two pairs per edge. SYNE_adequate requires A, at least one of B or B2, and D.
- results/control.tsv records the STMN2 response within line. results/contrasts.tsv gives the mean paired VF difference, conditional on coverage, and flips of the paired differences. With drop_both=1, subtract one vote from each cryptic edge for every shared pair. Only TARDBP vs Scramble at anchor 16 with drop_both=0 is primary. The three-line threshold, coverage rules and omission criteria are in PLAN.md. A blank effect means it was withheld. An empty cell must never be treated as zero.
- The pilot calculations were checked against 132 previous expression comparisons and 120 sample/filter rows from two archived private working packages. Results shared here are derived from public-source inputs. No paid resources were provisioned for this work.

## Optional reconstruction from sources

Use a separate working copy. Original environment on 27 December 2026 used Linux, Python 3.12, pandas 2.2.3, NumPy 2.3.5, GCC 14, zlib, curl, SRA Toolkit 3.4.1 and files supporting sparse writes. Put vdb-dump in PATH or set VDB to its absolute path. Downloads are large. Use the offline replay for a small review. Check source versions on a checksum mismatch. The ENA snapshot is bundled, and ena.py can refresh it in a separate directory.

    mkdir -p out
    python get.py 349169
    bash fetch.sh
    sha256sum --quiet -c sources.sha256
    python lock.py
    python targets.py
    cmp out/matrix.tsv inputs/matrix.tsv
    cmp out/matrix_effects.tsv inputs/matrix_effects.tsv
    python expression/targets.py
    cmp out/matrix_effects.tsv inputs/rp5_matrix_effects.tsv
    python ref.py
    sha256sum --quiet -c fixed.sha256
    python genome.py
    g++ -O3 -std=c++17 continuous.cpp -lz -o continuous
    ./continuous >out/genome_hits.tsv 2>out/genome_audit.txt
    cmp out/genome_hits.tsv inputs/genome_hits.tsv
    cmp out/genome_audit.txt inputs/genome_audit.txt

The fixed expression reader can be run separately using [GENCODE](https://www.gencodegenes.org/human/) and the [NCBI SRA public bucket](https://registry.opendata.aws/ncbi-sra/). It reads about 15 GB of blocks plus reference downloads. Keep out/ empty at the start inside expression/. The binary index order may depend on the compiler. Investigate any differences before running the reader.

    cd expression
    mkdir -p out
    cp ../design.tsv .
    python complete/setup_data.py
    python features.py
    g++ -O3 -std=c++17 complete/full.cpp -lz -o indexer
    g++ -O3 -std=c++17 complete/ref50.cpp -lz -o index50
    ./indexer
    ./index50
    g++ -O3 -std=c++17 paired.cpp -lz -o paired
    sha256sum --quiet -c fixed.sha256 protocol.sha256
    JOBS=2 CHUNKS=3 python raw.py
    cd ..
    python aggregate.py expression expression/out
    git diff --exit-code -- inputs/expression.tsv

For the junction scan, allocate about 70 GB of network traffic. Start with empty cache/ and scratch/ folders. scan.py checks the SRA container, the original boundary block hashes and the exact number and length of pairs. Partial SRA objects are temporary. Keep the positive match ledgers outside version control.

    mkdir -p baseline
    awk '{print > ("baseline/" $1 ".sha256")}' inputs/boundary_hashes.tsv
    g++ -O3 -std=c++17 paired.cpp -o paired
    python synthetic.py
    JOBS=2 CHUNKS=3 python scan.py
    python aggregate.py full scratch
    python analyse.py
    python audit.py

The boundary hashes cover selected byte ranges. For full depth a per-run digest covers the ordered block ledger (run, byte offset, length, SHA-256, tab separated, LF terminated). The ledger covers the container header block and the READ data column. These digests do not cover the whole SRA object. This analysis does not deduplicate molecular barcodes or perform a competitive alignment.


## Post hoc rechecks

The full-depth scan and the reference extraction must finish before these optional commands. Run them in the same working directory. They read public blocks again. Pair rechecks use temporary sparse files and retain only aggregate summaries. The literal check reloads the four CTRL3 TARDBP libraries and requires identical READ block hashes and identical positive ordinals at the primary canonical junction. It needs approximately 3.5 GB of traffic.

    python pair_check.py
    g++ -O3 -std=c++17 literal.cpp -o literal
    python literal.py

The double-edge review pools matching paired strings across all primary samples before summarizing within line. The short table omits lines with zero such pairs. Pair identity refers to equality of both 101-base reads in sequencing order, without quality scores. The smallest quality reported is over the complete pair. Both reads were compared in each orientation with an ungapped 317-base template from the fixed GRCh38 flanks and intervening segment. The literal check independently searches for the canonical 16+16 signature and its reverse complement in the two mates separately. It verifies the counter on the same input and does not add biological replication.

## Execution notes

The original private work area was cleared during a pause. The two boundary analysis packages were restored from saved copies and their manifests verified. The depth scan restarted at zero. The internal decision rules were restored before the new run. The public commit records that restoration, not a prospective public registration. Secondary rechecks initially encountered HTTP 503 and interrupted transfers. They were repeated with independent range validation. No raw sample data is in the repository. Only the original boundary tranches were used for RP5 and BEAN1.
