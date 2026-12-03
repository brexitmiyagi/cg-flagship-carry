# Quarterly change in CP VII net accrued carry against the change in total value (realized + remaining),
# for every quarter the fund's net IRR printed at 8%. The intercept is what the hurdle costs per quarter
# when nothing moves, the slope is carry per dollar of value.
import csv, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
r = list(csv.DictReader(open(os.path.join(D, 'cp_vii_quarterly.csv'))))
tv = lambda x: float(x['realized_value_m']) + float(x['remaining_fair_value_m'])
P = [(b['quarter_end'], tv(b) - tv(a), float(b['net_accrued_carry_m']) - float(a['net_accrued_carry_m'])) for a, b in zip(r, r[1:]) if b['net_irr_pct'] == '8']
def ols(P):
    x = [p[1] for p in P]; y = [p[2] for p in P]; mx, my = st.mean(x), st.mean(y)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x); a = my - b * mx
    res = [c - (a + b * xx) for xx, c in zip(x, y)]; s = (sum(e * e for e in res) / (len(x) - 2)) ** 0.5
    return a, b, s / sum((xx - mx) ** 2 for xx in x) ** 0.5, 1 - sum(e * e for e in res) / sum((c - my) ** 2 for c in y), len(x)
print('quarter      dTV($m)  dCarry($m)')
for q, dv, dc in P: print(f'{q}  {dv:8.0f}  {dc:8.0f}')
for lab, sel in [('all quarters at 8%', P), ('last 8 quarters', P[-8:])]:
    a, b, se, r2, n = ols(sel)
    print(f'{lab}: n={n}, intercept {a:.0f}m a quarter, slope {b:.3f} (s.e. {se:.3f}), R2 {r2:.2f}')
