"""Synthetic tests only. No study outcomes."""
from pilot import evaluate, FIELDS, ROSTER, success
rows = [dict(zip(FIELDS, [k, g, 0, 30, 1, int(g == 'ALS'), 100]))
        for k, g in ROSTER.items()]
z = evaluate(rows)
assert z['S30_A1']['difference'] == 1
assert z['S30_A2']['difference'] == 0
assert z['S100_A1']['p'] is None
assert evaluate(rows[::-1]) == z
for key, value in [('code','other'), ('code',rows[1]['code']), ('group','ALS'),
                   ('a_left','NA'), ('a_right',-1), ('a_canon','')]:
    try:
        evaluate([{**rows[0],key:value}]+rows[1:])
    except ValueError:
        continue
    raise AssertionError(key)
swapped = [dict(r) for r in rows]
swapped[0]['group'], swapped[-1]['group'] = 'ALS', 'Control'
try:
    evaluate(swapped)
except ValueError:
    pass
else:
    raise AssertionError('Group swap accepted')
assert abs(success(8,4,.5,0)-9/256)<1e-10
for n,m in [(8,4),(4,4),(3,3)]:
    for rate in [.3,.5,.7]:
        print(n,m,rate,0,success(n,m,rate,0))
