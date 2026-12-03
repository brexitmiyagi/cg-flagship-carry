# CP VII carry, three ways, on every quarter its net IRR printed 8%:
#  A) change in carry = a + b x change in total value (a fixed quarterly toll)
#  B) change in carry = h x remaining value at the start of the quarter + b x change in total value
#     (the toll scales with what is still compounding against the hurdle)
# Carry can't go below zero, so projections are floored at zero.
# Out of sample: fit on Q4 2022 to Q4 2024, predict Q1 2025 to Q3 2026 quarter by quarter.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
r = list(csv.DictReader(open(os.path.join(D, 'cp_vii_quarterly.csv'))))
tv = lambda x: float(x['realized_value_m']) + float(x['remaining_fair_value_m'])
rows = [dict(q=b['quarter_end'], dtv=tv(b) - tv(a), rv0=float(a['remaining_fair_value_m']), c0=float(a['net_accrued_carry_m']), c1=float(b['net_accrued_carry_m']))
        for a, b in zip(r, r[1:]) if b['net_irr_pct'] == '8']
def solve2(X, y):   # least squares with two regressors
    s11 = sum(a * a for a, _ in X); s22 = sum(b * b for _, b in X); s12 = sum(a * b for a, b in X)
    t1 = sum(a * v for (a, _), v in zip(X, y)); t2 = sum(b * v for (_, b), v in zip(X, y)); det = s11 * s22 - s12 * s12
    return (t1 * s22 - t2 * s12) / det, (t2 * s11 - t1 * s12) / det
def fitA(rs): return solve2([(1.0, x['dtv']) for x in rs], [x['c1'] - x['c0'] for x in rs])
def fitB(rs): return solve2([(x['rv0'], x['dtv']) for x in rs], [x['c1'] - x['c0'] for x in rs])
def r2(rs, pred):
    y = [x['c1'] - x['c0'] for x in rs]; m = sum(y) / len(y)
    return 1 - sum((v - p) ** 2 for v, p in zip(y, pred)) / sum((v - m) ** 2 for v in y)
a, b = fitA(rows); h, bB = fitB(rows)
print(f'A, all {len(rows)} quarters: {a:.0f}m a quarter + {b:.3f} x dTV, R2 {r2(rows,[a+b*x["dtv"] for x in rows]):.2f}')
print(f'B, all {len(rows)} quarters: {h:.4f} x remaining value + {bB:.3f} x dTV, R2 {r2(rows,[h*x["rv0"]+bB*x["dtv"] for x in rows]):.2f}; toll at $15,136m remaining = {h*15136:.0f}m a quarter (at $22,117m it was {h*22117:.0f}m)')
train = [x for x in rows if x['q'] <= '2024-12-31']; test = [x for x in rows if x['q'] > '2024-12-31']
aT, bT = fitA(train); hT, bBT = fitB(train)
print(f'\nOut of sample, fit on {len(train)} quarters to Q4 2024: A {aT:.0f} + {bT:.3f}x, B {hT:.4f} x RV + {bBT:.3f}x')
print('quarter     actual   A (floored)   B (floored)')
eA = eB = 0
for x in test:
    pA = max(0, x['c0'] + aT + bT * x['dtv']); pB = max(0, x['c0'] + hT * x['rv0'] + bBT * x['dtv'])
    eA += abs(pA - x['c1']); eB += abs(pB - x['c1'])
    print(f'{x["q"]}  {x["c1"]:6.0f}   {pA:8.0f}     {pB:8.0f}')
print(f'mean absolute error over {len(test)} quarters: A {eA/len(test):.0f}m, B {eB/len(test):.0f}m (carry level, one quarter ahead)')
q4 = 1144.0   # CP VII value change 30 Sep to 2 Dec (calls_support.py)
print(f'\n31 Dec 2026 if 2 Dec prices hold (CP VII value +{q4:,.0f}m so far in Q4): A {max(0,1+a+b*q4):.0f}m, B {max(0,1+h*15136+bB*q4):.0f}m')

# residuals of model B against realized value in the quarter (does distribution timing explain the misses?)
res = [(x['q'], float(x['c1'] - x['c0'] - (h * x['rv0'] + bB * x['dtv']))) for x in rows]
real = {b2['quarter_end']: float(b2['realized_value_m']) - float(a2['realized_value_m']) for a2, b2 in zip(r, r[1:])}
xs = [real[q] for q, _ in res]; ys = [e for _, e in res]; mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
corr = sum((p - mx) * (v - my) for p, v in zip(xs, ys)) / (sum((p - mx) ** 2 for p in xs) * sum((v - my) ** 2 for v in ys)) ** 0.5
print('\nbiggest misses: ' + ', '.join(f'{q} {e:+.0f}m' for q, e in sorted(res, key=lambda t: -abs(t[1]))[:4]))
print(f'correlation of the miss with realized value that quarter: {corr:.2f}')
