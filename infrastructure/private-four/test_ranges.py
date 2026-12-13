import os,tempfile,hashlib,subprocess
from unittest.mock import patch
from pathlib import Path
import ranges
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    source=b'abcdefghij'
    seen=[]
    def mock(args,**kw):
        key=args[args.index('--range')+1]
        seen.append(key)
        a,b=map(int,key.split('-'))
        Path(args[args.index('-D')+1]).write_text('Content-Range: bytes '+('0-3' if len(seen)==1 else key)+'/10\r\n')
        Path(args[args.index('-o')+1]).write_bytes(source[a:b+1])
        return subprocess.CompletedProcess(args,0,b'206')
    with patch('subprocess.run',side_effect=mock),patch('time.sleep'):
        Path('data.partial').write_bytes(source[:4])
        args=['https://ftp.sra.ebi.ac.uk/vol1/fastq/test','data',10]
        ranges.fetch(*args,hashlib.md5(source).hexdigest(),lambda *a:None,4)
        assert seen==['4-7','4-7','8-9'] and Path('data').read_bytes()==source
        Path('data').unlink()
        try:ranges.fetch(*args,'0'*32,lambda *a:None,4)
        except ValueError:pass
        else:raise AssertionError
        assert not Path('data').exists() and not Path('data.partial').exists()
print('Resume, invalid range, final short block and digest rejection passed')
