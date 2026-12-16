#!/usr/bin/env python3
"""Replay the locked E-MTAB-15433 conditional retention experiment."""

import csv
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from retained_support import bounds, retained_rows, tail

CONFIG = ROOT / "research/experiments/emtab15433-retention.json"
CONFIG_SHA256 = "06afa8a54258954f79f7a1729eb16780e540f9f3f77f6fcb0b21f43c74e9d582"
COLUMNS = {
    "single_count": "stmn2_count",
    "p_single": "p_stmn2",
    "log10_failure_single": "log10_failure_stmn2",
}


def checks():
    expected = sum(sum(x) >= 2 for x in itertools.product((0, 1), repeat=4)) / 16
    fractions = (0.25, 0.5, 0.75, 1.0)
    tests = [
        abs(tail(4, 0.5, 2)[0] - expected) < 1e-14,
        tail(19, 0.75, 20)[0] == 0
        and tail(20, 1, 20)[0] == 1
        and tail(20, 0, 20)[0] == 0,
        abs(tail(20, 0.5, 20)[0] - 2**-20) < 1e-14,
        all(
            tail(30, a, 20)[0] <= tail(30, b, 20)[0]
            for a, b in zip(fractions, fractions[1:])
        ),
        abs(bounds(0.8, 0.7)[0] - 0.5) < 1e-14 and bounds(0.8, 0.7)[1] == 0.7,
        bounds(0.0, 1.0) == (0.0, 0.0),
        tail(1501, 0.5, 20)[0] == 1 and tail(1501, 0.5, 20)[1] < -300,
    ]
    if not all(tests):
        raise ArithmeticError("Retention self-check failed")
    return len(tests)


def read_config(path):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != CONFIG_SHA256:
        raise ValueError("Unexpected experiment configuration")
    return json.loads(raw)


def read_matrix(raw, config):
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\x00" + raw).hexdigest()
    if blob != config["git_blob"]:
        raise ValueError("Unexpected matrix blob")
    rows = list(csv.DictReader(raw.decode().splitlines()))
    roster = {
        label: condition
        for condition, labels in config["conditions"].items()
        for label in labels
    }
    if len(rows) != len(roster) or {r["label"]: r["condition"] for r in rows} != roster:
        raise ValueError("Library roster or condition mismatch")
    if sum(int(r["eligible_groups"]) for r in rows) != config["eligible_groups"]:
        raise ValueError("Eligible group count mismatch")
    return rows


def calculate(config, raw):
    rows = read_matrix(raw, config)
    probabilities = retained_rows(
        rows, config["fields"], config["threshold"], config["fractions"]
    )
    output = [{COLUMNS.get(k, k): v for k, v in row.items()} for row in probabilities]
    for condition, expected in config["full_retention"].items():
        full = [r for r in output if r["condition"] == condition and r["fraction"] == 1]
        for key, target in (
            ("p_stmn2", "single"),
            ("p_both_lower", "both"),
            ("p_both_upper", "both"),
        ):
            if sum(r[key] for r in full) != expected[target]:
                raise ValueError("Full retention diagnostic changed")
    if any(
        r["p_stmn2"] or r["p_both_upper"] for r in output if r["condition"] == "control"
    ):
        raise ValueError("Unexpected control signal")
    return output


def run(destination=HERE / "probabilities.csv"):
    count_checks = checks()
    config = read_config(CONFIG)
    output = calculate(config, (ROOT / config["matrix"]).read_bytes())
    with destination.open("w", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=output[0].keys(), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(output)
    print("CHECKS", count_checks, "plus matrix identity/roster/diagnostics")
    kd = [r for r in output if r["condition"] == "TDP43_KD"]
    for f in config["fractions"]:
        subset = [r for r in kd if r["fraction"] == f]
        print(
            "SUMMARY",
            f,
            math.fsum(r["p_stmn2"] for r in subset),
            math.fsum(r["p_both_lower"] for r in subset),
            math.fsum(r["p_both_upper"] for r in subset),
        )
    print(
        "PREDICTION",
        all(
            r["p_stmn2"] > r["p_both_upper"]
            for r in kd
            if r["fraction"] == config["prediction_fraction"]
        ),
    )


if __name__ == "__main__":
    run()
