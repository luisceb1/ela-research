"""Validate experiment completion separately from its frozen scientific gate.

The underlying CLI exit contract is preserved: 0 = gate met, 1 = gate not met
(or a technical failure). Only a complete, internally consistent report with
a recomputed gate permits exit 1 to be classified as scientific nonacceptance.
No acquisition or retry is performed by this adapter itself.
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from collections import Counter

# profile: positive count, negative count, report gate key, rows filename,
# label key, primary version key (None means row itself).
SPECS = {
    "synthetic-v01": (96,80,"passes_gate","pairs.json","expected_duplicate",None),
    "synthetic-v02": (160,170,"passes_gate","pairs.json","expected_duplicate","v02"),
    "partial-v05": (24,46,"gate","pairs.json","expected","result"),
    "copymove-v06": (36,30,"gate","cases.json","expected","result"),
    "bbbc007": (320,496,"gate",None,"expected","v02"),
    "bbbc001": (60,15,"gate",None,"expected","v04"),
}
STATUSES = {"candidate","no_candidate","abstain","structural_review"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def validate(profile, report, rows, exit_code):
    p,n,gate_key,_,label,key = SPECS[profile]
    require(isinstance(report,dict) and isinstance(rows,list),"Invalid report schema")
    require(type(report.get(gate_key)) is bool,"Missing boolean scientific gate")
    require(len(rows)==p+n,"Incomplete case roster")
    if profile.startswith("bbbc"):
        require(report.get("status")=="completed","Acquisition or execution not complete")
    ids=set()
    counts=Counter()
    groups=Counter()
    localized=0
    direct_localized=0
    bad_shift=[]
    for row in rows:
        require(isinstance(row,dict) and type(row.get(label)) is bool,"Invalid label")
        group=row.get("group")
        require(isinstance(group,str) and group,"Missing case group")
        identity=row.get("case") if not profile.startswith("bbbc") else (row.get("a"),row.get("b"),group)
        require(identity is not None and (not isinstance(identity,tuple) or None not in identity),"Missing identity")
        require(identity not in ids,"Duplicate case")
        ids.add(identity)
        value=row if key is None else row.get(key)
        require(isinstance(value,dict) and value.get("status") in STATUSES,"Invalid status")
        positive=row[label]
        status=value["status"]
        counts[(positive,status)]+=1
        groups[(group,positive,status)]+=1
        if profile in ("synthetic-v02","bbbc007"):
            require(isinstance(row.get("v01"),dict) and row["v01"].get("status") in STATUSES,"Missing baseline")
        if profile=="partial-v05" and group=="plain" and positive and status=="candidate":
            m=value.get("transform_b_to_a")
            require(isinstance(m,list) and len(m)==2 and all(isinstance(z,list) and len(z)==3 for z in m),"Missing translation")
            if not all(math.isfinite(x) for x in (m[0][2],m[1][2])) or abs(m[0][2]-96)>2 or abs(m[1][2]-48)>2:
                bad_shift.append(identity)
        if profile=="copymove-v06":
            require(type(row.get("localized")) is bool,"Missing localization result")
            def contained(box,left,top):
                return isinstance(box,list) and len(box)==4 and box[2:]==[48,48] and box[0]>=left and box[1]>=top and box[0]+48<=left+96 and box[1]+48<=top+96
            cs=value.get("candidates")
            require(isinstance(cs,list),"Missing localization candidates")
            found=positive and any(c.get("displacement_xy")==[112,112]
                and contained(c.get("first_square",{}).get("source_xywh"),32,32)
                and contained(c.get("first_square",{}).get("target_xywh"),144,144) for c in cs)
            require(found==row["localized"] and (not found or status=="candidate"),"Localization disagreement")
            localized+=found
            direct_localized+=found and group=="direct"
    require(sum(v for (positive,_),v in counts.items() if positive)==p,"Positive roster mismatch")
    tp=counts[(True,"candidate")]
    fp=counts[(False,"candidate")]
    exact=groups[("exact",True,"candidate")]
    if profile=="synthetic-v01":
        require(report.get("tp")==tp and report.get("fp")==fp and report.get("fn")==p-tp,"Summary count mismatch")
        gate=exact==12 and tp/p>=.9 and fp/n<=.05
    elif profile=="synthetic-v02":
        base_fp=sum(not r[label] and r["v01"]["status"]=="candidate" for r in rows)
        require(report.get("v02",{}).get("tp")==tp and report["v02"].get("fp")==fp and report.get("v01",{}).get("fp")==base_fp,"Summary count mismatch")
        gate=exact==16 and tp/p>=.9 and fp/n<=.05 and fp<=base_fp
    elif profile=="partial-v05":
        require(report.get("tp")==tp and report.get("fp")==fp and report.get("bad_plain_shift")==bad_shift,"Summary count mismatch")
        gate=tp>=18 and fp<=2 and groups[("plain",True,"candidate")]>=6 and not bad_shift
    elif profile=="copymove-v06":
        require(report.get("localized")==localized and report.get("fp")==fp,"Summary count mismatch")
        gate=localized>=30 and direct_localized==12 and fp<=1
    elif profile=="bbbc007":
        base_fp=sum(not r[label] and r["v01"]["status"]=="candidate" for r in rows)
        scores=report.get("v02",{})
        require(sum(v["candidate"] for k,v in scores.items() if k!="distinct_file_proxy")==tp and scores["distinct_file_proxy"]["candidate"]==fp,"Summary count mismatch")
        gate=exact==32 and tp>=288 and fp<=24 and fp<=base_fp
    else:
        scores=report.get("scores",{}).get("v04",{})
        require(sum(v["candidate"] for k,v in scores.items() if k!="distinct_file_proxy")==tp and scores["distinct_file_proxy"]["candidate"]==fp and scores["distinct_file_proxy"]["structural_review"]==counts[(False,"structural_review")],"Summary count mismatch")
        gate=exact==6 and tp>=54 and fp==0 and counts[(False,"structural_review")]<=1
    require(report[gate_key] is gate,"Scientific gate disagreement")
    require(exit_code==(0 if gate else 1),"Unexpected experiment exit status")
    return {"execution":"completed","scientific_gate":"passed" if gate else "failed",
            "profile":profile,"original_exit_code":exit_code,"positive_cases":p,
            "negative_cases":n,"positive_candidates":tp,"negative_candidates":fp,
            "positive_structural_review":counts[(True,"structural_review")],
            "negative_structural_review":counts[(False,"structural_review")],
            "positive_abstain":counts[(True,"abstain")],"negative_abstain":counts[(False,"abstain")],
            "localized_positives":localized if profile=="copymove-v06" else None}

def run(profile, report_path, command):
    require(not report_path.exists(),"Report path already exists")
    require(not (report_path.parent/"execution_status.json").exists(),"Status path already exists")
    require(bool(command),"Missing experiment command")
    code=subprocess.run(command,check=False).returncode
    _,_,_,rows_file,_,_=SPECS[profile]
    report=read_json(report_path)
    rows=read_json(report_path.parent/rows_file) if rows_file else report["pairs"]
    return validate(profile,report,rows,code)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--profile",choices=SPECS,required=True)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("command",nargs=argparse.REMAINDER)
    args=parser.parse_args()
    command=args.command[1:] if args.command[:1]==["--"] else args.command
    try:
        result=run(args.profile,args.report,command)
        exit_code=0
    except Exception as exc:
        result={"execution":"failed","scientific_gate":"unresolved","profile":args.profile,
                "error_type":type(exc).__name__,"error":str(exc)}
        exit_code=1
    args.report.parent.mkdir(parents=True,exist_ok=True)
    (args.report.parent/"execution_status.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print("EXPERIMENT_EXECUTION "+json.dumps(result,sort_keys=True))
    summary="## Experiment execution: "+result["execution"]+"\n\n**Scientific gate: "+result["scientific_gate"].upper()+"**\n\n"
    if result["execution"]=="completed" and result["scientific_gate"]=="failed":
        print("::warning title=Scientific gate NOT MET::Experiment completed; scientific result remains negative.")
        summary+="The experiment completed, but its frozen scientific acceptance criterion was NOT MET. This is not a validated result.\n\n"
    summary+="```json\n"+json.dumps(result,indent=2)+"\n```\n"
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f:
            f.write(summary)
    return exit_code

if __name__=="__main__":
    raise SystemExit(main())
