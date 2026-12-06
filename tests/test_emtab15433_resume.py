"""Regression tests for bounded ENA transport recovery."""
import sys,tempfile,unittest,subprocess
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"infrastructure/hetzner"))
from emtab15433_transport import download
import emtab15433_complete_budget as budget
class Tests(unittest.TestCase):
    def exercise(self, codes, nonempty=False):
        self.calls=[];self.waits=[]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"mate.fastq.gz"
            def runner(args,check):
                self.calls.append(args)
                code=codes.pop(0)
                if nonempty or code==0:p.write_bytes(b"x")
                return SimpleNamespace(returncode=code)
            download("https://example.invalid/mate",p,123,runner,self.waits.append)
    def test_connection_retry(self):
        self.exercise([7,6,0])
        self.assertEqual(len(self.calls),3)
        self.assertEqual(self.waits,[10,20])
        self.assertTrue(all("--max-filesize" in c and "123" in c for c in self.calls))
    def test_exhaustion(self):
        with self.assertRaises(subprocess.CalledProcessError): self.exercise([7,7,7])
        self.assertEqual(len(self.calls),3)
    def test_other_error(self):
        with self.assertRaises(subprocess.CalledProcessError): self.exercise([22,0])
        self.assertEqual(len(self.calls),1)
    def test_nonempty_failure(self):
        with self.assertRaises(RuntimeError): self.exercise([7,0],True)
        self.assertEqual(len(self.calls),1)
    def test_budget_carried(self):
        self.assertEqual(budget.charge("0.808401","0.269467",5000)["cumulative_estimate_eur"],"1.347335")
        with self.assertRaises(ValueError):budget.admit("6.197741","0.269467")
if __name__=="__main__":unittest.main()
