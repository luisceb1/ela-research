"""Aggregate-only checks for the fixed GSE287256 feasibility pilot."""
import csv
import json
import math
import sys
from pathlib import Path
from scipy.stats import fisher_exact

FIELDS = 'code group st_crypt st_canon a_left a_right a_canon'.split()
GROUPS = ('ALS', 'Control')
with Path(__file__).with_name('roster.csv').open() as fh:
    ROSTER = {r['code']: r['group'] for r in csv.DictReader(fh)}
if ROSTER != {f'GSM{i}': 'Control' if i < 8742355 else 'ALS'
              for i in range(8742351, 8742363)}:
    raise ValueError('Roster mismatch')


def evaluate(rows):
    if len(rows) != 12 or {r.get('code') for r in rows} != set(ROSTER):
        raise ValueError('Expected exactly one row per public sample')
    for r in rows:
        if set(r) != set(FIELDS) or ROSTER[r['code']] != r['group']:
            raise ValueError('Unexpected fields or group mismatch')
        if not all(str(r[k]).isascii() and str(r[k]).isdigit() for k in FIELDS[2:]):
            raise ValueError('Missing or invalid junction count')
    result = {}
    for st, side in [(30, 1), (30, 2), (100, 1)]:
        table = {g: [0, 0] for g in GROUPS}
        excluded = {g: [0, 0, 0] for g in GROUPS}
        for row in rows:
            x, c, left, right, a = (int(row[k]) for k in FIELDS[2:])
            reasons = [x > 0, c < st, a < 100]
            if any(reasons):
                excluded[row['group']][reasons.index(True)] += 1
            else:
                table[row['group']][int(min(left, right) < side)] += 1
        t = list(table.values())
        n, m = map(sum, t)
        result[f'S{st}_A{side}'] = dict(
            positive_negative=table, excluded=excluded,
            difference=t[0][0]/n-t[1][0]/m if n*m else None,
            p=float(fisher_exact(t, alternative='two-sided').pvalue) if n*m else None)
    return result


def success(n, m, case_rate, control_rate):
    """Probability of a positive two-sided Fisher result under assumed rates."""
    def prob(k, i, rate):
        return math.comb(k, i)*rate**i*(1-rate)**(k-i)
    return sum(prob(n, i, case_rate)*prob(m, j, control_rate)
               for i in range(n+1) for j in range(m+1)
               if i*m > j*n and fisher_exact([[i, n-i], [j, m-j]]).pvalue <= .05)


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[2] != '--qc-confirmed':
        raise SystemExit('Check cohort, coordinates and count provenance first')
    with open(sys.argv[1], encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError('Expected fixed header and order')
        print(json.dumps(evaluate(list(reader)), indent=2))
