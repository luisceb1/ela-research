"""Offline regression tests; synthetic alignments are not biological evidence."""
import copy,json,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"infrastructure/hetzner"))
import emtab15433_followup_contract as c
import emtab15433_counter as dual
from test_prjdb19918_pilot import Cloud,pricing

TARGETS={g:json.loads((ROOT/f"research/references/{g.lower()}_targets_sealed.json").read_text())["junctions"] for g in c.EVENTS}

def pair(name,gene,event,anchor=15,mapq=60,strand=None,duplicate=False):
    chrom,ref,xs=("chr19",19,"-") if gene=="UNC13A" else ("chr8",8,"+")
    a,b=TARGETS[gene][event]
    def make(read1,pos,matepos,cigar):
        tags={"NH":1,"XS":xs if strand is None else strand}
        return SimpleNamespace(query_name=name,reference_name=chrom,reference_id=ref,reference_start=pos,
          next_reference_id=ref,next_reference_start=matepos,cigartuples=cigar,
          is_read1=read1,is_read2=not read1,is_paired=True,is_proper_pair=True,is_unmapped=False,
          mate_is_unmapped=False,is_secondary=False,is_supplementary=False,is_qcfail=False,
          mapping_quality=mapq,is_duplicate=duplicate,has_tag=lambda k:k in tags,get_tag=lambda k:tags[k])
    p=a-anchor;q=b+100
    return [make(True,p,q,[(0,anchor),(3,b-a),(0,20)]),make(False,q,p,[(0,50)])]

class Tests(unittest.TestCase):
    def test_roster(self):
        self.assertEqual(sum(m["bytes"] for run in c.ROSTER for m in c.select(run)["mates"]),16846343770)
        with self.assertRaises(ValueError):c.select("ERR15368327")
    def test_tamper(self):
        data=json.loads(c.MANIFEST.read_text())
        data["libraries"][0]["mates"][0]["md5"]="0"*32
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"manifest.json";p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):c.select("ERR15368331",p)
    def test_rate(self):
        self.assertEqual(c.combined_rate(Cloud(pricing()))["combined_rate_gross"],"0.269499")
        with self.assertRaises(RuntimeError):c.combined_rate(Cloud(pricing(ip="0.1")))
    def test_equivalence(self):
        records=[]
        for gene,targets in TARGETS.items():
            for event in targets: records+=pair(gene+event,gene,event)
        records+=pair("lowanchor","UNC13A","cryptic_left",anchor=14)
        records+=pair("wrongstrand","STMN2","cryptic",strand="-")
        records+=pair("lowmapq","STMN2","cryptic",mapq=10)
        records+=pair("markedduplicate","STMN2","cryptic",duplicate=True)
        records+=pair("single","UNC13A","cryptic_right")[:1]
        result=dual.count_records(iter(records),TARGETS)
        for gene,old in (("UNC13A",dual.unc),("STMN2",dual.st)):
            expected=old.count_records(iter(records),TARGETS[gene])
            self.assertEqual(result["counts"][gene],expected["counts"])
            self.assertEqual(result["qc"],{k:expected["qc"].get(k,0) for k in c.QC})
        self.assertEqual(result["counts"],{"UNC13A":{"canonical":1,"cryptic_left":1,"cryptic_right":1},"STMN2":{"canonical":1,"cryptic":2}})
        self.assertEqual(result["qc"]["rejected_groups"],2)
        self.assertEqual(result["qc"]["marked_duplicate_records"],2)
    def test_invalid_result(self):
        row=c.select("ERR15368331")
        obj=dual.count_records(iter(pair("u","UNC13A","canonical")+pair("s","STMN2","canonical")),TARGETS)
        obj.update(run=row["run"],label=row["label"],condition=row["condition"],complete=True)
        c.validate_result(obj,row)
        for gene in c.EVENTS:
            bad=copy.deepcopy(obj);bad["counts"][gene]["canonical"]=0
            with self.assertRaises(ValueError):c.validate_result(bad,row)
        bad=copy.deepcopy(obj);bad["qc"]["alignment_groups"]+=1
        with self.assertRaises(ValueError):c.validate_result(bad,row)
    def test_group_overflow(self):
        with self.assertRaises(ValueError):dual.count_records(iter(pair("x","STMN2","canonical")*5),TARGETS)

if __name__=="__main__":unittest.main()
