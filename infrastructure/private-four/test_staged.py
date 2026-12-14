import hashlib, tempfile, os
from pathlib import Path
from unittest.mock import patch
import worker
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    data=[b'first', b'second']
    row={'run_accession':'sim','fastq_ftp':';'.join('ftp.sra.ebi.ac.uk/vol1/fastq/sim_'+str(i)+'.fastq.gz' for i in [1,2]),'fastq_bytes':'5;6','fastq_md5':';'.join(hashlib.md5(b).hexdigest() for b in data)}
    for i,b in enumerate(data,1):Path(f'mate{i}.gz').write_bytes(b)
    with patch('ranges.fetch',side_effect=AssertionError('unexpected network request')) as fetch:
        worker.pair(row,True)
        for bad in [b'second'[:3],b'edited',None]:
            path=Path('mate2.gz')
            if bad is None:path.unlink()
            else:path.write_bytes(bad)
            try:worker.pair(row,True)
            except ValueError:pass
            else:raise AssertionError('bad input accepted')
        fetch.assert_not_called()
    assert worker.digest('mate1.gz')==hashlib.sha256(data[0]).hexdigest()
print('Staged validation passed')
