"""Fixed admission and QC contract for E-MTAB-15433; no cloud access."""
import hashlib
import json
from pathlib import Path
from prjdb19918_contract import combined_rate, MAX_RATE

ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/"reports/emtab15433-metadata-intake-20261126/followup_input_manifest.json"
MANIFEST_SHA="4268b29a920522101e056857b02ed8be87abf50df0c3e72881012322eebe8afa"
LEASE_SECONDS=3*3600
REMOTE_SECONDS=140*60
ROSTER={
 "ERR15368331": ("B1","control",(4147330926,4306339003),("b92f15b667df4d1aa43a6e75d1c35670","da531b950614f0b9237c8a8f62966110")),
 "ERR15368339": ("D1","TDP43_KD",(4093834296,4298839545),("2f4021bbdfdc0f466f73965002a9e889","e0d9dfd968192060919675f785475be6")),
}
EVENTS={"UNC13A":{"canonical","cryptic_left","cryptic_right"},"STMN2":{"canonical","cryptic"}}
QC={"sam_records","alignment_groups","eligible_groups","marked_duplicate_records","rejected_groups"}

def manifest_sha():
    return hashlib.sha256(MANIFEST.read_bytes()).hexdigest()

def select(run,path=MANIFEST):
    if run not in ROSTER: raise ValueError("Unapproved library")
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=MANIFEST_SHA: raise ValueError("Manifest digest mismatch")
    data=json.loads(raw)
    rows=data["libraries"]
    if len(rows)!=2 or {r["run"] for r in rows}!=set(ROSTER) or data["compressed_fastq_bytes"]!=16846343770:
        raise ValueError("Unexpected manifest roster")
    for row in rows:
        accession=row["run"]
        label,condition,sizes,md5s=ROSTER[accession]
        if (row["label"],row["condition"])!=(label,condition): raise ValueError("Identity mismatch")
        if len(row["mates"])!=2: raise ValueError("Mate count mismatch")
        for i,m in enumerate(row["mates"],1):
            url=f"https://ftp.sra.ebi.ac.uk/vol1/fastq/ERR153/0{accession[-2:]}/{accession}/{accession}_{i}.fastq.gz"
            if m!={"mate":i,"url":url,"md5":md5s[i-1],"bytes":sizes[i-1]} or not 0<m["bytes"]<5_000_000_000:
                raise ValueError("Mate identity mismatch")
    return next(r for r in rows if r["run"]==run)

def validate_result(obj,row):
    if obj.get("run")!=row["run"] or obj.get("label")!=row["label"] or obj.get("condition")!=row["condition"] or obj.get("complete") is not True:
        raise ValueError("Result identity mismatch")
    counts,qc=obj["counts"],obj["qc"]
    if set(counts)!=set(EVENTS) or set(qc)!=QC: raise ValueError("Unexpected result fields")
    if any(type(v) is not int or v<0 for v in qc.values()): raise ValueError("Invalid QC")
    if qc["alignment_groups"]!=qc["eligible_groups"]+qc["rejected_groups"] or qc["eligible_groups"]<=0 or qc["sam_records"]<2*qc["eligible_groups"] or qc["marked_duplicate_records"]>2*qc["eligible_groups"]:
        raise ValueError("QC mismatch")
    for gene,keys in EVENTS.items():
        if set(counts[gene])!=keys or any(type(v) is not int or not 0<=v<=qc["eligible_groups"] for v in counts[gene].values()):
            raise ValueError("Invalid event counts")
        if counts[gene]["canonical"]==0: raise ValueError("Canonical control failed")
    return obj
