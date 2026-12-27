"""Convert transient match ledgers to run counts without releasing read identifiers."""
import csv
import hashlib
import sys
from collections import defaultdict, Counter
from pathlib import Path

K = 1_000_000
KEYS = 'AL AR AB S0 SB A B B2 D'.split()
RUNS = list(csv.DictReader(open('design.tsv'), delimiter='\t'))
assert len(RUNS) == len({row['run_accession'] for row in RUNS}) == 80
assert sum(int(row['read_count']) for row in RUNS) == 1_348_939_856
assert set(Counter(row['library_name'] for row in RUNS).values()) == {4}


def write(name, columns, rows):
    with open(name, 'w', newline='') as f:
        out = csv.writer(f, delimiter='\t', lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(rows)


def segment(i, n):
    assert 0 < i <= n
    return 'first' if i <= K else 'last' if i > n-K else 'interior'


def tally_junctions(folder, full):
    for row in RUNS:
        run, n = row['run_accession'], int(row['read_count'])
        hits = defaultdict(set)
        seen = set()
        for line in (folder / (run+'.matches')).read_text().splitlines():
            key, spot, event, width, mate = line.split()
            i = int(spot)
            part = segment(i, n)
            assert full or part != 'interior'
            assert key == run and event in KEYS and (i,event) not in seen
            assert 12 <= int(width) <= 32 and int(mate) in (1,2,3)
            seen.add((i,event))
            for w in [16,12]:
                if int(width) >= w:
                    hits[part,w,event].add(i)
        for part in (['first','last','interior'] if full else ['first','last']):
            for w in [16,12]:
                sets = [hits[part,w,k] for k in KEYS]
                yield [run,part,w,n-2*K if part=='interior' else K,
                       *map(len,sets),len(sets[0] & sets[1])]


def tally_expression(folder):
    for row in RUNS:
        run, n = row['run_accession'], int(row['read_count'])
        counters = Counter()
        previous = 0
        for line in (folder / (run+'.matches')).read_text().splitlines():
            key, spot, gene, newest, bridge, top, twice = line.split()
            i = int(spot)
            part = segment(i,n)
            assert key == run and previous < i and part != 'interior'
            previous = i
            if gene in ('RP5','BEAN1'):
                counters[part,gene,'all'] += 1
                if newest == '1':
                    counters[part,gene,'v50'] += 1
                    if top == '0':
                        counters[part,gene,'v50_no_top'] += 1
                if top == '0':
                    counters[part,gene,'no_top'] += 1
                if twice == '1':
                    counters[part,gene,'top2'] += 1
        for part in ['first','last']:
            yield [run,part,*[counters[part,'RP5',m] for m in ['all','v50','no_top','v50_no_top','top2']],
                   counters[part,'BEAN1','all'],counters[part,'BEAN1','v50']]


if __name__ == '__main__':
    mode, folder = sys.argv[1:]
    folder = Path(folder)
    assert len(list(folder.glob('SRR*.matches'))) == 80
    if mode == 'expression':
        write('inputs/expression.tsv','run part RP5_all RP5_v50 RP5_no_top RP5_v50_no_top RP5_top2 BEAN1_all BEAN1_v50',tally_expression(folder))
    else:
        assert mode in ('boundary','full')
        rows = list(tally_junctions(folder,mode=='full'))
        header = 'run part anchor pairs '+' '.join(KEYS)+' both'
        if mode == 'boundary':
            write('inputs/junctions.tsv',header,rows)
        else:
            old = list(csv.reader(open('inputs/junctions.tsv'), delimiter='\t'))[1:]
            assert old == [list(map(str,r)) for r in rows if r[1] != 'interior']
            hashes = []
            for r in RUNS:
                run = r['run_accession']
                raw = (folder/(run+'.sha256')).read_bytes()
                segments = [s.split() for s in raw.decode().splitlines()]
                assert all(x[0]==run and len(bytes.fromhex(x[3]))==32 for x in segments)
                assert all(int(x[1])+int(x[2])==int(y[1]) for x,y in zip(segments[1:],segments[2:]))
                hashes.append([run,len(segments),sum(int(s[2]) for s in segments),hashlib.sha256(raw).hexdigest()])
            write('inputs/ledger.tsv','run blocks bytes sha256_of_block_ledger',hashes)
            write('inputs/interior.tsv',header,[r for r in rows if r[1]=='interior'])
