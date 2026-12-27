# AARS1 splice junctions after competitive genome alignment

27 December 2026 · GSE349169 · Exploratory reanalysis by Luis Cebrián Fraile with AI assistance

**Result.** Both junctions survive placement and exact sequence collapse in all four TARDBP knockdown lines. Four distinct paired sequences cover both junctions in the same fragment across three lines. The original four-line comparison remains withheld. The result supports local detection of a previously reported event in this model.

## Evidence

We replayed all 269,156,493 paired records in 16 technical runs of the TARDBP arm. All 16 block ledgers and the counts in each of 48 run segments matched the [parent analysis](../REPORT.md). At 16 exact bases on each side, 20 pairs matched AL and 15 matched AR. Five matched both, giving 30 candidate pairs. We aligned these 30 alongside 468 canonical AB pairs. The [parent screen](../results/samples.tsv) found no candidate in Scramble, untreated, FUS or SFPQ arms. Those arms were not remapped.

| Line | Initial | Passed | Distinct passing | AL | AR | Both on one pair | Original AB |
|---|---:|---:|---:|---:|---:|---:|---:|
| CTRL1 | 11 | 11 | 11 | 8 | 4 | 1 | 137 |
| CTRL3 | 4 | 4 | 3 | 2 | 2 | 1 | 99 |
| CTRL4 | 11 | 8 | 8 | 3 | 5 | 0 | 122 |
| CTRL5 | 4 | 4 | 4 | 4 | 2 | 2 | 110 |
| Total | 30 | 27 | 26 | 17 | 13 | 4 | 468 |

AL, AR and Both count distinct passing paired strings. AL and AR overlap. The original AB column precedes placement and sequence collapse. Each line is a biological unit. Technical runs and fragments do not add independent lines.

* **Failures.** Two CTRL4 pairs had no concordant alignment. One additional CTRL4 pair had equally scoring placements and MAPQ 1. All 27 passes retained aligned blocks of at least 16 bases on both sides of their required junctions. The canonical comparator retained 438/468.
* **Duplicates.** The two CTRL3 double-edge records had identical paired sequences across technical runs. After collapse, 26 distinct pairs of aligned 5′ endpoints remained, with no passing candidate sequence shared across lines. The canonical set had 388 distinct sequences, including nine groups shared across lines. Sequence identity alone cannot identify amplification duplicates.
* **Sensitivity.** Providing AL, AR and AB to HISAT2 retained 28/30 and 421/468 respectively. It recovered one additional candidate and introduced 17 tied canonical records. Excluding every primary pass with any soft clipping post hoc left 22 candidate records, 21 distinct. All four lines retained at least two distinct pairs on each edge. All four distinct double-edge pairs survived.
* **Repeat context.** The 87 bases at chr16:70,272,796–70,272,882 (GRCh38, inclusive, minus strand gene) fall inside an AluJo repeat. The two inner 16-mers have 206,819 and 235,956 exact hits in hg38 across orientations. The outer 20-mers each have one. None of the three joined 32-mers appears contiguously in the reference. The inner anchors are insufficient to localize this event by themselves.

## Interpretation and limitations

HISAT2 2.2.1 searched its genome-only GRCh38 index without learned temporary sites or supplied sites in the primary pass. Both mates had to form a proper pair on chromosome 16 with MAPQ of at least 20 on each mate (255 excluded). Each required intron had to be reproduced exactly as an N operation, and no reported alternative could equal or exceed the summed primary AS tags. We scored up to ten alignments per pair. Alternative placements can escape a bounded search. The FASTA replay lacks base qualities. Two double-edge records had a minimum Q12 in the parent check. Selection by exact signatures limits sensitivity. Neither unique molecules nor a full transcript are established here.

CTRL3 still has 99 canonical pairs before remapping against a fixed minimum of 100. Counting the 96 passing canonical pairs there cannot resolve that shortfall. No treatment effect, patient association, novelty or clinical utility is inferred.

## BEAN1 control sensitivity

This separate, post hoc calculation uses the [pilot](../PILOT.md) v50 boundary counts and the median-ratio exonic matrix from the same material. Percent change is the ratio of sums minus one, multiplied by 100. We repeated each contrast after omitting each line in turn.

| SFPQ knockdown compared with | v50 | Leave-one-line-out v50 | Matrix | Lines lower on both measures |
|---|---:|---:|---:|---:|
| Scramble | −51.7% | −55.1 to −43.3% | −57.7% | 4/4 |
| Untreated | −45.6% | −50.8 to −41.1% | −44.8% | 4/4 |
| TARDBP knockdown | −27.1% | −31.3 to −13.9% | −44.9% | 4/4 |

TARDBP versus untreated gives −25.3% by boundary counts and +0.1% by matrix. Against FUS, SFPQ is lower by boundary count in three lines and by matrix in all four. The comparisons do not establish direct regulation or specificity. [All contrasts](output/bean.tsv).

## Next test

Seek a separate motor neuron series with matched controls, adequate canonical coverage and independent lines. Keep the original anchor and coverage rule. A single background could answer a structural question but cannot reproduce a four-line effect. For BEAN1 retain both controls and both perturbations.

## Reproduction

Run from the parent directory in a clean, disposable checkout. Keep raw material private. Use Python 3.11+ with assertions enabled, GNU coreutils, curl, a C++17 compiler, zlib, SRA Toolkit 3.4.1 and HISAT2 2.2.1. The offline checks do not download data.

```sh
python placement/test_score.py
python placement/check.py
sha256sum -c placement/SHA256SUMS
```

For a complete replay, allow tens of GB of network traffic and disk space. Use an empty scratch directory. The recovery script reads the public SRA READ column and checks the existing block and boundary hashes. Keep intermediate FASTA, SAM, SRA and scratch files out of version control.

```sh
set -eu
mkdir -p baseline cache scratch placement/output
awk '{print > ("baseline/" $1 ".sha256")}' inputs/boundary_hashes.tsv
g++ -O3 -std=c++17 paired.cpp -o paired
python placement/recover.py
python placement/getindex.py
tar -xzf index.tar.gz --wildcards 'grch38/genome.*.ht2'
python placement/align.py
python placement/score.py
python genome.py
g++ -O3 -std=c++17 placement/flanks.cpp -lz -o flanks
./flanks >placement/output/flanks.tsv
curl -fsSL --retry 4 'https://api.genome.ucsc.edu/getData/track?genome=hg38;track=rmsk;chrom=chr16;start=70272795;end=70272882' -o repeat.json
python placement/repeat.py
python placement/bean.py
python placement/check.py
sha256sum -c placement/SHA256SUMS
```

The [plan](AUDIT_PLAN.md) predates the alignment. Working files were rebuilt from the execution log and pinned sources after scratch storage was cleared. Network interruptions required retries. The genome and index scripts validate SHA-256. The UCSC annotation is a live lookup and its track date is in [repeat.tsv](output/repeat.tsv). We used the [HISAT2 GRCh38 genome index](https://genome-idx.s3.amazonaws.com/hisat/grch38_genome.tar.gz) and independently searched all 455 UCSC hg38 reference sequences for exact flank matches.

[Study](https://doi.org/10.1038/s41593-026-02524-5) · [GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE349169) · [Recovery](output/recovery.tsv) · [Placements](output/placements.tsv) · [Repeats](output/repeats.tsv) · [Mode changes](output/transitions.tsv) · [Unclipped](output/unclipped.tsv) · [Flanks](output/flanks.tsv)
