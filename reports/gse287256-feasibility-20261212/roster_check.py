"""Reconcile public accession labels without exporting donor identifiers."""
import csv
import gzip
import re
import sys
from pathlib import Path

with gzip.open(sys.argv[1], 'rt') as f:
    geo = {r[0]:r[1:] for r in csv.reader(f, delimiter='\t') if r}
labels = dict(zip(geo['!Sample_geo_accession'], geo['!Sample_title']))
rows = []
with open(sys.argv[2]) as f:
    for row in csv.DictReader(f, delimiter='\t'):
        code = re.search(r'GSM\d+', row['experiment_title'])[0]
        group = re.search('_(ALS|control)', labels[code])[1]
        sizes = row['fastq_bytes'].split(';')
        if ('_'+group not in row['experiment_title'] or
                row['library_layout'] != 'PAIRED' or len(sizes) != 2):
            raise ValueError('Metadata mismatch')
        rows.append([code, 'Control' if group == 'control' else group,
                     row['run_accession'], str(sum(map(int, sizes)))])
with Path(__file__).with_name('roster.csv').open() as f:
    expected = list(csv.reader(f))[1:]
if sorted(rows) != expected or len(labels) != 12 or len(set(r[2] for r in rows)) != 12:
    raise ValueError('Review accession roster before analysis')
print('Matched 12 paired-end runs')
