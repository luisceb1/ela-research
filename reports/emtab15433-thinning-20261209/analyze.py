#!/usr/bin/env python3
"""Conditional binomial retention probabilities; no read-level downsampling."""
import csv
import hashlib
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "reports/emtab15433-metadata-intake-20261126/final_matrix.csv"
BLOB = "0342e0fdd69fa25f754613c9e1482e4351664525"
FIELDS = ["UNC13A_canonical", "UNC13A_cryptic_left", "UNC13A_cryptic_right",
          "STMN2_canonical", "STMN2_cryptic"]
THRESHOLD = 20
FRACTIONS = (.25, .5, .75, 1.)

def tail(n, f, k=THRESHOLD):
    """Return P(X>=k), log10 P(X<k); log tail avoids saturation ambiguity."""
    assert isinstance(n, int) and n >= 0 and 0 <= f <= 1 and k >= 1
    if n < k or f == 0:
        return 0., 0.
    if f == 1:
        return 1., -math.inf
    log_terms = [math.log(math.comb(n,j)) + j*math.log(f) +
                 (n-j)*math.log1p(-f) for j in range(k)]
    m = max(log_terms)
    log_failure = min(0., m + math.log(math.fsum(math.exp(x-m) for x in log_terms)))
    probability = -math.expm1(log_failure)
    if probability < .5:
        probability = math.fsum(math.comb(n,j)*f**j*(1-f)**(n-j) for j in range(k,n+1))
        log_failure = math.log1p(-probability)
    return probability, log_failure / math.log(10)

def bounds(l, r):
    return max(0., l+r-1.), min(l,r)

def checks():
    # Small exact enumeration with k=2, all 2^4 equiprobable outcomes.
    import itertools
    expected = sum(sum(x)>=2 for x in itertools.product((0,1), repeat=4))/16
    assert abs(tail(4,.5,2)[0]-expected)<1e-14
    assert tail(19,.75)[0]==0 and tail(20,1)[0]==1 and tail(20,0)[0]==0
    assert abs(tail(20,.5)[0]-2**-20)<1e-14
    assert all(tail(30,a)[0]<=tail(30,b)[0] for a,b in zip(FRACTIONS,FRACTIONS[1:]))
    lo, hi = bounds(.8,.7)
    assert abs(lo-.5)<1e-14 and hi==.7
    assert bounds(0.,1.)==(0.,0.)
    assert tail(1501,.5)[0]==1 and tail(1501,.5)[1]<-300
    return 7

def run():
    count_checks = checks()
    raw = SRC.read_bytes()
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()==BLOB
    rows = list(csv.DictReader(raw.decode().splitlines()))
    assert len(rows)==16 and {r["label"] for r in rows}=={a+str(i) for a in "ABCD" for i in range(1,5)}
    assert sum(int(r["eligible_groups"]) for r in rows)==737407030
    output=[]
    for r in rows:
        expected = "control" if r["label"][0] in "AB" else "TDP43_KD"
        assert r["condition"]==expected
        n,l,rr,m,s = (int(r[k]) for k in FIELDS)
        assert all(0<=x<=int(r["eligible_groups"]) for x in (n,l,rr,m,s))
        for f in FRACTIONS:
            pl,ll=tail(l,f); pr,lr=tail(rr,f); ps,ls=tail(s,f)
            low,high=bounds(pl,pr)
            output.append(dict(label=r["label"],condition=expected,fraction=f,
                               left_count=l,right_count=rr,stmn2_count=s,
                               p_left=pl,p_right=pr,p_both_lower=low,p_both_upper=high,
                               p_stmn2=ps,log10_failure_left=ll,
                               log10_failure_right=lr,log10_failure_stmn2=ls))
    kd=[r for r in output if r["condition"]=="TDP43_KD"]
    full=[r for r in kd if r["fraction"]==1]
    assert sum(r["p_stmn2"] for r in full)==8
    assert sum(r["p_both_lower"] for r in full)==sum(r["p_both_upper"] for r in full)==7
    assert all(r["p_stmn2"]==r["p_both_upper"]==0 for r in output if r["condition"]=="control")
    with (Path(__file__).parent/"probabilities.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=output[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    print("CHECKS",count_checks,"plus matrix identity/roster/diagnostics")
    for f in FRACTIONS:
        subset=[r for r in kd if r["fraction"]==f]
        print("SUMMARY",f,math.fsum(r["p_stmn2"] for r in subset),
              math.fsum(r["p_both_lower"] for r in subset),
              math.fsum(r["p_both_upper"] for r in subset))
    print("PREDICTION",all(r["p_stmn2"]>r["p_both_upper"] for r in kd if r["fraction"]==.5))

if __name__=="__main__":
    run()
