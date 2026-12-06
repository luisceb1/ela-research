"""Fixed admission and QC contract for E-MTAB-15433; no cloud access."""
import hashlib
import json
from pathlib import Path
from prjdb19918_contract import combined_rate, MAX_RATE

ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/"reports/emtab15433-metadata-intake-20261126/completion_input_manifest.json"
MANIFEST_BLOB="568d8c5d93d6931b966ebc95cab3d2ad9daa98f1"
LEASE_SECONDS=3*3600
REMOTE_SECONDS=140*60
ROSTER={
 "ERR15368328": ("A2","control",(4000732816,4162551428),("5357716b9835459304d5f2536bc71293","4b4b882d581f474ecc9f03b6d86194c4")),
 "ERR15368329": ("A3","control",(4439526766,4593943014),("f21e6541607e0ef2d90e023491ba38a5","bda246c3a44d3adf9f64fb9f1c125ffb")),
 "ERR15368330": ("A4","control",(4050169336,4231149740),("1c1410a4ec36ec4b474ac9f606d8b515","a41461e40f1eaecddfa6a30fa4f3487f")),
 "ERR15368332": ("B2","control",(3801763383,3964772901),("94dbbc74a98d5b1c893e324a86d4b915","707ae670bfde5b464f62496e3fc22639")),
 "ERR15368333": ("B3","control",(3756544055,3961134581),("7480a31ff53b48a52bc3835c72ec307b","cf068d9aafb7adea2309e76d558a7908")),
 "ERR15368334": ("B4","control",(4017352323,4197951625),("801301a619a8fd3ce3135de65d6427e5","65961f717f2538c8b322a34fdaecdda9")),
 "ERR15368336": ("C2","TDP43_KD",(4621731374,4855292344),("bdeb435218bfb2c080bc16b597cd6d72","4ea276c870a9307148803164b217074f")),
 "ERR15368337": ("C3","TDP43_KD",(3563792106,3681406105),("0005ac4a0a9bcd131036d56757bef8e8","4d2058ab9ecd1e44f1e652e308dfb37f")),
 "ERR15368338": ("C4","TDP43_KD",(3854348398,4062185751),("0387a377603d81a5ef32929369cb23bc","b6fb704e7eb9d6a5c516062c4385873b")),
 "ERR15368340": ("D2","TDP43_KD",(4317232272,4529789082),("6a62a2743932f137c1aafbb93185f116","a32123fac7adafa350f1e096b9379c77")),
 "ERR15368341": ("D3","TDP43_KD",(3873533152,3996706152),("40a420810f45b2854c6dae67ee14e947","d5da636f42e87da3769b2e96046e6d30")),
 "ERR15368342": ("D4","TDP43_KD",(3718823228,3866466345),("4d3237fbbd14fa6f2ca07b5e2561ff0a","7f5ac90a2a9ad8427461239f30edc58b")),
}
EVENTS={"UNC13A":{"canonical","cryptic_left","cryptic_right"},"STMN2":{"canonical","cryptic"}}
QC={"sam_records","alignment_groups","eligible_groups","marked_duplicate_records","rejected_groups"}

def manifest_sha():
    return hashlib.sha256(MANIFEST.read_bytes()).hexdigest()

def select(run,path=MANIFEST):
    if run not in ROSTER: raise ValueError("Unapproved library")
    raw=Path(path).read_bytes()
    if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()!=MANIFEST_BLOB: raise ValueError("Manifest blob mismatch")
    data=json.loads(raw)
    rows=data["libraries"]
    if len(rows)!=12 or {r["run"] for r in rows}!=set(ROSTER) or data["compressed_fastq_bytes"]!=98118898277:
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
