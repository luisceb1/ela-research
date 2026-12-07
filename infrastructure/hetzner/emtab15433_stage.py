"""Acquire only remaining public ENA FASTQs on an ephemeral runner before paid compute."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time
import emtab15433_complete_contract as contract
from emtab15433_final_transport import download

RUNS=("ERR15368340","ERR15368341","ERR15368342","ERR15368338")

def verify(path,mate):
    md5=hashlib.md5(); sha=hashlib.sha256(); size=0
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            size+=len(chunk)
            if size>mate["bytes"]: raise ValueError("Staged input too large")
            md5.update(chunk); sha.update(chunk)
    if size!=mate["bytes"] or md5.hexdigest()!=mate["md5"]:
        raise ValueError("Staged FASTQ identity mismatch")
    return {"bytes":size,"md5":md5.hexdigest(),"sha256":sha.hexdigest()}

def acquire(run,directory,transfer=download):
    if run not in RUNS: raise ValueError("Outside outstanding roster")
    row=contract.select(run)
    dest=Path(directory); dest.mkdir(exist_ok=False)
    sizes=[m["bytes"] for m in row["mates"]]
    if shutil.disk_usage(dest).free < sum(sizes)+max(sizes)+1024**3:
        raise RuntimeError("Insufficient runner disk for bounded staging")
    start=time.monotonic(); receipts=[]
    for mate in row["mates"]:
        file=dest/f"{run}_{mate['mate']}.fastq.gz"
        transfer(mate["url"],file,mate["bytes"])
        receipts.append({**mate,**verify(file,mate)})
    evidence={"run":run,"manifest_sha256":contract.manifest_sha(),"source":"ENA HTTPS via GitHub hosted runner","mates":receipts,"seconds":time.monotonic()-start}
    (dest/"stage.json").write_text(json.dumps(evidence,indent=2)+"\n")
    print("Both exact staged FASTQ identities verified; ready for paid admission.",flush=True)
    return evidence

if __name__=="__main__":
    if len(sys.argv)!=3: raise ValueError("Expected fixed run and new staging directory")
    acquire(sys.argv[1],sys.argv[2])
