"""Reconcile public accession and library metadata for the Brown UPF1 factorial."""

import argparse
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path


LIBRARY = re.compile(r"i3Neuron_(CTRL|TDP43)_(CTRL|UPF1)_([1-4])")
TREATMENTS = ("non-targeting control gRNA", "TARDBP-targeting gRNA", "UPF1-targeting gRNA")
ARMS = ("control", "UPF1_KD", "TDP43_KD", "double_KD")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def geo_samples(path):
    records = {}
    for block in re.split(r"(?m)^\^SAMPLE = ", path.read_text(encoding="utf-8"))[1:]:
        gsm = block.splitlines()[0].strip()
        experiment = re.search(r"(?m)^!Sample_relation = SRA: .*?\b(SRX\d+)\b", block)[1]
        biosample = re.search(r"(?m)^!Sample_relation = BioSample: .*?\b(SAMN\d+)\b", block)[1]
        require(experiment not in records, f"Duplicate experiment in {path.name}")
        records[experiment] = (gsm, biosample)
    require(len(records) == 8, f"Expected eight GEO records in {path.name}")
    return records


def audit(source_dir):
    biosamples = {
        entry.get("accession"): {tag.get("attribute_name"): tag.text for tag in entry.findall("./Attributes/Attribute")}
        for entry in ET.parse(source_dir / "biosample.xml").findall(".//BioSample")
    }
    with (source_dir / "ena.tsv").open(encoding="utf-8", newline="") as handle:
        ena = {row["run_accession"]: row for row in csv.DictReader(handle, delimiter="\t")}
    with (source_dir / "runinfo.csv").open(encoding="utf-8", newline="") as handle:
        runs = [row for row in csv.DictReader(handle) if LIBRARY.fullmatch(row["LibraryName"])]
    geo = {series: geo_samples(source_dir / f"{series}.txt") for series in ("GSE296063", "GSE296710")}
    require(len(runs) == 16 and len(biosamples) == 16, "Expected sixteen factorial libraries and BioSamples")
    for field in ("Run", "Experiment", "BioSample", "LibraryName"):
        require(len({row[field] for row in runs}) == 16, f"Nonunique {field}")

    expected_series = ({"GSE296063", "GSE296710"}, {"GSE296063"}, {"GSE296710"}, set())
    results = []
    group_sizes = defaultdict(list)
    for row in runs:
        tdp, upf1, suffix = LIBRARY.fullmatch(row["LibraryName"]).groups()
        tdp_kd, upf1_kd = tdp == "TDP43", upf1 == "UPF1"
        arm_index = 2 * tdp_kd + upf1_kd
        arm = ARMS[arm_index]
        run, experiment, sample = row["Run"], row["Experiment"], row["BioSample"]
        attrs = biosamples[sample]
        expected_treatment = f"{TREATMENTS[tdp_kd]}, {TREATMENTS[2 if upf1_kd else 0]}"
        require(attrs["treatment"] == expected_treatment, f"Treatment mismatch for {sample}")
        require(attrs["replicate"] == suffix and attrs["cell_line"] == "WTC11", f"Unexpected cell line or label for {sample}")
        tdp_status = "knockdown" if tdp_kd else "control"
        upf1_status = "knockdown" if upf1_kd else "control"
        expected_title = f"i3Neuron TDP-43/UPF1 knockdown - TDP-43 {tdp_status} UPF1 {upf1_status} - {suffix}"
        require(ena[run]["sample_title"] == expected_title, f"ENA label mismatch for {run}")
        experiment_xml = ET.parse(source_dir / "experiments" / f"{experiment}.xml").find(".//EXPERIMENT")
        require(experiment_xml.get("accession") == experiment, f"Experiment XML mismatch for {run}")
        require(experiment_xml.findtext(".//LIBRARY_NAME") == row["LibraryName"], f"Experiment library mismatch for {run}")
        model = experiment_xml.findtext(".//INSTRUMENT_MODEL")
        require(row["LibraryLayout"] == "PAIRED" and row["Model"] == model == "Illumina HiSeq 2500", f"Unexpected sequencing layout for {run}")
        aliases = {series: records[experiment] for series, records in geo.items() if experiment in records}
        require(aliases.keys() == expected_series[arm_index], f"Unexpected GEO coverage for {run}")
        require(all(geo_sample == sample for _, geo_sample in aliases.values()), f"GEO BioSample mismatch for {run}")
        mates = list(map(int, ena[run]["fastq_bytes"].split(";")))
        require(len(mates) == 2 and min(mates) > 0, f"Expected two sized FASTQ mates for {run}")
        size = sum(mates)
        group_sizes[arm].append(size)
        gsm = ";".join(f"{series}:{value[0]}" for series, value in aliases.items())
        results.append((arm_index, suffix, arm, run, experiment, sample, gsm, *mates, size))

    require(Counter((row[2], row[1]) for row in results) == Counter((arm, str(i)) for arm in ARMS for i in range(1, 5)), "Expected labels 1–4 in each arm")
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(["arm", "replicate_label", "run", "experiment", "biosample", "geo_aliases", "mate_1_bytes", "mate_2_bytes", "total_bytes"])
    for _, suffix, arm, *fields in sorted(results):
        writer.writerow([arm, suffix, *fields])
    print(f"Full roster: {sum(map(sum, group_sizes.values()))} bytes", file=sys.stderr)
    print(f"Minimum one per arm, ignoring blocks: {sum(map(min, group_sizes.values()))} bytes", file=sys.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path, help="Directory with public metadata inputs")
    audit(parser.parse_args().source_dir)
