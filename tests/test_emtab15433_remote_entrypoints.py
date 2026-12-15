"""Pin what each E-MTAB-15433 remote entry point wires into the shared body.

The seven entry points differ only in their contract module, input transfer and
roster check. These offline tests check that wiring and the shared input path
without PySAM, network or a paid host.
"""
import importlib,runpy,sys,tempfile,unittest
from pathlib import Path
from unittest import mock
HZ=Path(__file__).resolve().parents[1]/"infrastructure/hetzner"
sys.path.insert(0,str(HZ))
import emtab15433_remote_common as common

# entry -> (contract module, transfer module or None, staged?)
WIRING={
    "pilot":("emtab15433_contract",None,False),
    "complete":("emtab15433_complete_contract",None,False),
    "followup":("emtab15433_followup_contract",None,False),
    "final":("emtab15433_complete_contract","emtab15433_final_transport",False),
    "recovery":("emtab15433_complete_contract","emtab15433_range_transport",False),
    "resume":("emtab15433_complete_contract","emtab15433_transport",False),
    "staged":("emtab15433_complete_contract",None,True),
}
class Wiring(unittest.TestCase):
    def test_entry_points(self):
        for name,(contract,transport,staged) in WIRING.items():
            with self.subTest(name=name), mock.patch.object(common,"main") as main:
                runpy.run_path(str(HZ/f"emtab15433_{name}_remote.py"),run_name="__main__")
                args,kw=main.call_args
                self.assertEqual(args[0].__name__,contract)
                if transport: self.assertIs(kw["transfer"],importlib.import_module(transport).download)
                elif staged:
                    self.assertIs(kw["transfer"],common.staged_transfer)
                    stage=importlib.import_module("emtab15433_stage")
                    self.assertIs(kw["roster"],stage.RUNS)
                else: self.assertEqual(kw,{})

class SharedBody(unittest.TestCase):
    def row(self,md5,size):
        return {"run":"R1","mates":[{"mate":"1","url":"https://example.invalid/a","bytes":size,"md5":md5}]}
    def run_fetch(self,payload,md5,transfer=None):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); (d/"input").mkdir(); (d/"report").mkdir(); (d/"staged").mkdir()
            with mock.patch.object(common,"INPUT",d/"input"),mock.patch.object(common,"REPORT",d/"report"),mock.patch.object(common,"WORK",d):
                calls=[]
                def fake(url,file,size): calls.append((url,file.name,size)); file.write_bytes(payload)
                out=common.fetch_inputs(self.row(md5,len(payload)),transfer or fake)
                return calls,out
    def test_transfer_receives_url_name_size_and_identity_checked(self):
        import hashlib
        data=b"abc"
        calls,out=self.run_fetch(data,hashlib.md5(data).hexdigest())
        self.assertEqual(calls,[("https://example.invalid/a","R1_1.fastq.gz",3)])
        self.assertEqual(out[0]["gsm"],"R1")
    def test_identity_mismatch_refused(self):
        with self.assertRaises(ValueError): self.run_fetch(b"abc","0"*32)
    def test_staged_transfer_requires_staged_file(self):
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.object(common,"WORK",Path(d)):
                (Path(d)/"staged").mkdir()
                with self.assertRaises(ValueError): common.staged_transfer("u",Path(d)/"x.fastq.gz",1)
                (Path(d)/"staged"/"x.fastq.gz").write_bytes(b"z")
                common.staged_transfer("u",Path(d)/"x.fastq.gz",1)
                self.assertEqual((Path(d)/"x.fastq.gz").read_bytes(),b"z")
    def test_roster_and_arguments_enforced_before_any_work(self):
        c=mock.Mock()
        for argv in (["x"],["x","a","b"]):
            with mock.patch.object(sys,"argv",argv),self.assertRaises(ValueError): common.main(c)
        with mock.patch.object(sys,"argv",["x","D9"]),self.assertRaises(ValueError): common.main(c,roster={"D1"})
        c.select.assert_not_called()
if __name__=="__main__": unittest.main()
