"""Single streaming traversal; historical pair eligibility and gene-specific event functions."""
from collections import Counter
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
import run_gse252892_local as unc
import stmn2_paired_control_counts as st

def count_records(records,targets):
    counts={g:{k:0 for k in t} for g,t in targets.items()}
    qc=Counter({k:0 for k in ("sam_records","alignment_groups","eligible_groups","marked_duplicate_records","rejected_groups")})
    group=[];name=None
    def consume():
        qc["alignment_groups"]+=1
        # Both historic pair filters are identical; use UNC13A filter once.
        u=unc.pair_hits(group,targets["UNC13A"])
        if u is None:
            qc["rejected_groups"]+=1
            return
        qc["eligible_groups"]+=1
        qc["marked_duplicate_records"]+=sum(r.is_duplicate for r in group)
        s=st.events(group[0],targets["STMN2"])|st.events(group[1],targets["STMN2"])
        for gene,hits in (("UNC13A",u),("STMN2",s)):
            for event in hits: counts[gene][event]+=1
    for r in records:
        qc["sam_records"]+=1
        if group and r.query_name!=name:
            consume();group=[]
        name=r.query_name;group.append(r)
        if len(group)>8: raise ValueError("Unexpected query group >8 records; stop")
    if group: consume()
    return {"counts":counts,"qc":dict(qc),"unit":"contiguous paired query group/event/library; anchor 15"}
