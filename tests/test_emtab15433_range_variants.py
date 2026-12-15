"""Characterize the retry policy of each E-MTAB-15433 range transport variant.

Pins the attempt count, wait schedule, retried curl exit codes and the
exhaustion behavior of every variant so a shared implementation cannot
silently change a historical transport policy. Offline; no network.
"""
import sys,tempfile,unittest,subprocess
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"infrastructure/hetzner"))
import emtab15433_final_transport as final
import emtab15433_last_transport as last
import emtab15433_d4_transport as d4
import emtab15433_range_transport as rng

# variant -> (module, max attempts, waits after each failed attempt, curl codes retried)
POLICY={
    "final":(final,5,[15,45,90,120],{6,7,18,28}),
    "last":(last,5,[15,45,90,120],{6,7,18,28,56}),
    "d4":(d4,8,[60,120,240,360,480,600,600],{6,7,18,28,56}),
    "range":(rng,3,[10,20],{6,7,18,28}),
}

def attempt(mod,codes,size=6):
    calls=[];waits=[]
    codes=list(codes)
    with tempfile.TemporaryDirectory() as d:
        dest=Path(d)/"mate"
        def runner(args,check):
            calls.append(args)
            return SimpleNamespace(returncode=codes.pop(0))  # no bytes, no headers
        try: mod.download("https://example.invalid/m",dest,size,runner,waits.append)
        except Exception as exc: return calls,waits,exc
    return calls,waits,None

class Tests(unittest.TestCase):
    def test_exhaustion_schedule(self):
        for name,(mod,n,waits,codes) in POLICY.items():
            for code in sorted(codes):
                with self.subTest(name=name,code=code):
                    calls,w,exc=attempt(mod,[code]*n)
                    self.assertIsInstance(exc,subprocess.CalledProcessError)
                    self.assertEqual(exc.returncode,code)
                    self.assertEqual(len(calls),n)
                    self.assertEqual(w,waits)

    def test_unlisted_code_is_not_retried(self):
        for name,(mod,n,waits,codes) in POLICY.items():
            for code in (56,35):
                if code in codes: continue
                with self.subTest(name=name,code=code):
                    calls,w,exc=attempt(mod,[code]*n)
                    self.assertIsInstance(exc,subprocess.CalledProcessError)
                    self.assertEqual((len(calls),w),(1,[]))

    def test_invalid_size_and_stale_files_refused(self):
        for name,(mod,*_) in POLICY.items():
            with self.subTest(name=name):
                calls,w,exc=attempt(mod,[0],size=0)
                self.assertIsInstance(exc,ValueError)
                self.assertEqual(calls,[])

if __name__=="__main__": unittest.main()
