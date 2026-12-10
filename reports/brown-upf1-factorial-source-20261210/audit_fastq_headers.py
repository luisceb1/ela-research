"""Read bounded public FASTQ prefixes and retain only sequencing identifiers."""

import argparse
import csv
import gzip
import io
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


PREFIX_BYTES = 65536
HEADERS = 64
HEADER = re.compile(rb"^@(SRR\d+)\.\d+ ([A-Z0-9]+):(\d+):([A-Z0-9]+):(\d+):")


def probe(job):
    run, mate, ftp = job
    expected_path = rf"ftp\.sra\.ebi\.ac\.uk/vol1/fastq/[0-9A-Za-z/]+/{run}_{mate}\.fastq\.gz"
    if not re.fullmatch(expected_path, ftp):
        raise ValueError(f"Unexpected ENA URL for {run} mate {mate}")
    request = urllib.request.Request("https://" + ftp, headers={"Range": f"bytes=0-{PREFIX_BYTES - 1}"})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(request, timeout=12) as response:
                content_range = response.headers.get("Content-Range", "")
                if response.status != 206 or not re.fullmatch(rf"bytes 0-{PREFIX_BYTES - 1}/[1-9][0-9]*", content_range):
                    raise ValueError(f"Range not honored for {run} mate {mate}")
                prefix = response.read(PREFIX_BYTES + 1)
            break
        except urllib.error.HTTPError as error:
            if attempt or error.code not in {502, 503, 504}:
                raise
            time.sleep(2)
    if len(prefix) != PREFIX_BYTES:
        raise ValueError(f"Incorrect prefix size for {run} mate {mate}")

    identifiers = set()
    with gzip.GzipFile(fileobj=io.BytesIO(prefix)) as fastq:
        for _ in range(HEADERS):
            match = HEADER.match(fastq.readline(2049))
            if not match or match[1].decode() != run:
                raise ValueError(f"Unexpected read header for {run} mate {mate}")
            identifiers.add(tuple(part.decode() for part in match.groups()[1:]))
            for _ in range(3):
                if not fastq.readline(2049).endswith(b"\n"):
                    raise ValueError(f"Incomplete record for {run} mate {mate}")
    return [(run, mate, HEADERS, *fields) for fields in sorted(identifiers)]


def probe_library(job):
    run, first, second = job
    try:
        return probe((run, 1, first))
    except (OSError, ValueError) as error:
        print(f"{run}: mate 1 unavailable ({error}). Trying mate 2.", file=sys.stderr)
    return probe((run, 2, second))


def main(path):
    with path.open(newline="", encoding="utf-8") as source:
        jobs = [(run, first, second) for run, first, second in csv.reader(source, delimiter="\t")]
    if len(jobs) != 16 or len({job[0] for job in jobs}) != 16:
        raise ValueError("Expected verified ENA URLs for each of the 16 audit runs")
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(["run", "mate", "headers_checked", "instrument_id", "instrument_run", "flowcell", "lane"])
    failed = False
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [(job, pool.submit(probe_library, job)) for job in jobs]
        for job, result in futures:
            try:
                writer.writerows(result.result())
                sys.stdout.flush()
            except (OSError, ValueError) as error:
                failed = True
                print(f"{job[0]}: {error}", file=sys.stderr)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", type=Path, help="Headerless TSV with run accession and the two ENA FASTQ FTP paths")
    main(parser.parse_args().urls)
