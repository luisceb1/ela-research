import gzip,sys,pathlib
base=pathlib.Path(sys.argv[1])
runs=["SRR12165711","SRR12165782","SRR12167460"]
roles={"SRR12165711":"positive control (ALS)","SRR12165782":"negative control (non-neuro)","SRR12167460":"candidate (ALS)"}
# STAR SJ.out.tab intron coordinates (1-based first/last intron base)
TARGETS={
 ("STMN2","cryptic"):("chr8",79611215,79616821),
 ("STMN2","canonical"):("chr8",79611215,79636801),
 # authors' table coords are exon-inclusive; STAR intron = start+1 / end-1
 ("AARS1","j1 (cryptic 5' side)"):("chr16",70271973,70272795),
 ("AARS1","j2 (cryptic 3' side)"):("chr16",70272883,70276485),
 ("AARS1","j3 (canonical skip)"):("chr16",70271973,70276485),
}
data={}
for r in runs:
    d={}
    with gzip.open(base/r/"SJ.out.tab.gz","rt") as fh:
        for line in fh:
            f=line.split("\t")
            d[(f[0],int(f[1]),int(f[2]))]=(int(f[6]),int(f[7]),int(f[8]),f[4],f[5])
    data[r]=d
print("=== STMN2 recovery gate (checked first) ===")
for key in [("STMN2","cryptic"),("STMN2","canonical")]:
    c=TARGETS[key]
    print(f"\n{key[0]} {key[1]}  {c[0]}:{c[1]}-{c[2]}")
    for r in runs:
        v=data[r].get(c)
        print(f"  {r:12s} {roles[r]:28s} unique={v[0] if v else 0:6d}  multi={v[1] if v else 0}  motif={v[3] if v else '-'} annot={v[4] if v else '-'}")
print("\n=== AARS1 target junctions (STAR intron convention) ===")
for key in [("AARS1","j1 (cryptic 5' side)"),("AARS1","j2 (cryptic 3' side)"),("AARS1","j3 (canonical skip)")]:
    c=TARGETS[key]
    print(f"\n{key[0]} {key[1]}  {c[0]}:{c[1]}-{c[2]}")
    for r in runs:
        v=data[r].get(c)
        print(f"  {r:12s} {roles[r]:28s} unique={v[0] if v else 0:6d}  multi={v[1] if v else 0}  motif={v[3] if v else '-'} annot={v[4] if v else '-'}")
print("\n=== All junctions in the AARS1 window chr16:70,271,000-70,277,000 ===")
for r in runs:
    print(f"\n{r} ({roles[r]}):")
    rows=[(k,v) for k,v in data[r].items() if k[0]=="chr16" and 70271000<=k[1]<=70277000 and 70271000<=k[2]<=70277000]
    for k,v in sorted(rows,key=lambda x:-x[1][0])[:12]:
        print(f"   {k[1]}-{k[2]}  unique={v[0]:6d} multi={v[1]} motif={v[3]} annot={v[4]}")
    if not rows: print("   (none)")
