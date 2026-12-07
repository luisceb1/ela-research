"""Exercise validated partial recovery without network or paid hosts."""
import hashlib,sys,tempfile,unittest,subprocess
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"infrastructure/hetzner"))
from emtab15433_last_transport import download
import emtab15433_last_budget as budget
class Tests(unittest.TestCase):
    def exercise(self, responses):
        self.calls=[]; self.waits=[]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"mate"
            def runner(args,check):
                self.calls.append(args)
                code,status,headers,data=responses.pop(0)
                if status:
                    Path(args[args.index("--dump-header")+1]).write_text(f"HTTP/1.1 {status} test\n"+headers+"\n\n")
                if data:
                    Path(args[args.index("--output")+1]).write_bytes(data)
                return SimpleNamespace(returncode=code)
            download("https://example.invalid/mate",p,6,runner,self.waits.append)
            return p.read_bytes()
    def test_partial_timeout_resume(self):
        actual=self.exercise([(28,200,"Content-Length: 6",b"abcd"),(0,206,"Content-Length: 2\nContent-Range: bytes 4-5/6",b"ef")])
        self.assertEqual(actual,b"abcdef")
        self.assertEqual(hashlib.md5(actual).hexdigest(),hashlib.md5(b"abcdef").hexdigest())
        self.assertIn("4-",self.calls[1])
        self.assertEqual(self.waits,[15])
    def test_ignored_range(self):
        with self.assertRaises(ValueError):self.exercise([(28,200,"Content-Length: 6",b"abcd"),(0,200,"Content-Length: 6",b"abcdef")])
    def test_wrong_range(self):
        with self.assertRaises(ValueError):self.exercise([(28,200,"Content-Length: 6",b"abcd"),(0,206,"Content-Length: 2\nContent-Range: bytes 3-4/6",b"ef")])
    def test_short_success(self):
        with self.assertRaises(ValueError):self.exercise([(0,200,"Content-Length: 6",b"abc")])
    def test_connection_retry(self):
        self.assertEqual(self.exercise([(7,0,"",b""),(0,200,"Content-Length: 6",b"abcdef")]),b"abcdef")
    def test_exhaustion(self):
        with self.assertRaises(subprocess.CalledProcessError):self.exercise([(7,0,"",b"")]*5)
    def test_unexpected_error(self):
        with self.assertRaises(subprocess.CalledProcessError):self.exercise([(22,404,"Content-Length: 0",b"")])
    def test_delayed_connection_recovery(self):
        self.assertEqual(self.exercise([(7,0,"",b"")]*4+[(0,200,"Content-Length: 6",b"abcdef")]),b"abcdef")
        self.assertEqual(self.waits,[15,45,90,120])
    def test_tls_eof_partial(self):
        actual=self.exercise([(56,200,"Content-Length: 6",b"abcd"),(0,206,"Content-Length: 2\nContent-Range: bytes 4-5/6",b"ef")])
        self.assertEqual(actual,b"abcdef")
        self.assertIn("4-",self.calls[1])
    def test_tls_eof_without_bytes(self):
        self.assertEqual(self.exercise([(56,0,"",b""),(0,200,"Content-Length: 6",b"abcdef")]),b"abcdef")
    def test_tls_eof_wrong_range(self):
        with self.assertRaises(ValueError):self.exercise([(56,200,"Content-Length: 6",b"abcd"),(56,206,"Content-Length: 2\nContent-Range: bytes 3-4/6",b"e")])
    def test_tls_eof_exhaustion(self):
        with self.assertRaises(subprocess.CalledProcessError): self.exercise([(56,0,"",b"")]*5)
        self.assertEqual(len(self.calls),5)
    def test_budget(self):
        spent="6.736675"
        for _ in range(2):spent=budget.charge(spent,"0.269467",6500)["cumulative_estimate_eur"]
        self.assertEqual(spent,"7.814543")
        with self.assertRaises(ValueError):budget.admit("8.0","0.269467")
if __name__=="__main__":unittest.main()
