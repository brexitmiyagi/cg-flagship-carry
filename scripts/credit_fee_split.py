# Turning Credit's fee-earning AUM split into fees. Carlyle doesn't disclose a fee rate for each part, so I estimate
# one from 11 quarters of its own published ex-catch-up fee rate, then bound it with what the filings do say.
# The three parts move together (correlation about -0.96 to 0.98), so the answer is a range, not a number.
import csv, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data'); R = os.path.join(HERE, '..', 'results')
comp = {r['period_end']: r for r in csv.DictReader(open(os.path.join(D, 'credit_feaum_components.csv')))}
rate = {r['period_end']: float(r['credit_rate_pct']) for r in csv.DictReader(open(os.path.join(D, 'segment_feaum_rate_2023_2026.csv')))}
ks = sorted(comp)
def parts(r):
    return np.array([float(r['commitments_m']) + float(r['invested_capital_m']) + float(r['nav_m']), float(r['clo_collateral_par_m']), float(r['fair_value_and_other_m'])])
P = {k: parts(comp[k]) for k in ks}
NAMES = ['funds (commitments, invested capital, NAV)', 'CLOs (collateral at par)', 'fair value and gross assets (Fortitude, BDCs)']

# Carlyle's rate is year to date, on the average of the start of year and each quarter end, so the mix is averaged the same way
X, Y = [], []
for k in ks[1:]:
    y = int(k[:4]); pts = [f'{y-1}-12-31'] + [p for p in ks if p.startswith(str(y)) and p <= k]
    avg = np.mean([P[p] for p in pts], axis=0); X.append(avg / avg.sum()); Y.append(rate[k])
X, Y = np.array(X), np.array(Y)
b = np.linalg.lstsq(X, Y, rcond=None)[0]
rng = np.random.default_rng(7); draws = []
for _ in range(20000):   # Carlyle rounds the rate to 0.01 points, so each observation is +/- 0.005
    draws.append(np.linalg.lstsq(X, Y + rng.uniform(-0.005, 0.005, len(Y)), rcond=None)[0])
draws = np.array(draws); lo, mid, hi = np.percentile(draws, [5, 50, 95], axis=0)
print('1) Fee rate on each part, % a year (least squares on 11 year-to-date rates; 5th to 95th percentile under rounding)')
for n, c, l, h in zip(NAMES, b, lo, hi): print(f'   {n:<48} {c:5.2f}%   range {l:5.2f}% to {h:5.2f}%')
print(f'   correlation of the parts\' shares: {np.corrcoef(X.T)[0,1]:.2f}, {np.corrcoef(X.T)[1,2]:.2f}. The split is weakly identified.')
print('   checks from the filings: Carlyle Secured Lending (CGBD) pays 1.50% on gross assets, 1.00% above its leverage threshold;')
print('   those assets sit in the fair-value part with Fortitude, so Fortitude\'s own rate is below that part\'s average. No Fortitude fee rate is disclosed.')

print('\n2) Run-rate fees by part (rate x fee-earning AUM), Q3 2025 against Q3 2026, $m, central rates')
a, z = b / 100 * P['2025-09-30'], b / 100 * P['2026-09-30']
for n, x, y in zip(NAMES, a, z): print(f'   {n:<48} {x:6.0f} -> {y:6.0f}  ({y-x:+.0f})')
print(f'   total {a.sum():.0f} -> {z.sum():.0f} ({z.sum()/a.sum()-1:+.1%}); fee-earning AUM {P["2026-09-30"].sum()/P["2025-09-30"].sum()-1:+.1%}')
yoy = np.array([(d / 100 * P['2026-09-30']).sum() / (d / 100 * P['2025-09-30']).sum() - 1 for d in draws])
print(f'   across the rounding draws: {np.percentile(yoy,5):+.1%} to {np.percentile(yoy,95):+.1%}, positive in {np.mean(yoy>0):.0%} of draws')

# 3) Forward: each part on its own trend since the end of 2023, with the Q3 2026 aviation activation taken out of the funds trend
AV = float(comp['2026-09-30']['commitments_m']) - float(comp['2026-06-30']['commitments_m'])
gF = ((P['2026-09-30'][0] - AV) / P['2023-12-31'][0]) ** (1 / 2.75) - 1
gC = (P['2026-09-30'][1] / P['2023-12-31'][1]) ** (1 / 2.75) - 1
print(f'\n3) Funds grew {P["2026-09-30"][0]/P["2023-12-31"][0]-1:+.0%} since end-2023, {(P["2026-09-30"][0]-AV)/P["2023-12-31"][0]-1:+.0%} without the ${AV:,.0f}m Q3 2026 jump in commitment-based AUM')
print(f'   (the 10-Q lists fee-paying capital raised in aviation among Q3 inflows). Trends: funds {gF:+.1%} a year, CLOs {gC:+.1%} a year.')
for lab, gV in (('fair-value part flat', 0.0), ('fair-value part -5% a year (rates up)', -0.05)):
    g = np.array([gF, gC, gV]); out = []
    for d in draws:
        f0 = d / 100 * P['2026-09-30']; out.append((f0 * (1 + g)).sum() / f0.sum() - 1)
    out = np.array(out); c = (b / 100 * P['2026-09-30'] * (1 + g)).sum() / (b / 100 * P['2026-09-30']).sum() - 1
    print(f'   next 12 months, {lab}: central {c:+.1%}, range {np.percentile(out,5):+.1%} to {np.percentile(out,95):+.1%}, positive in {np.mean(out>0):.0%} of draws')
# break-even: the funds growth that offsets CLO shrinkage, at central rates, fair-value part flat
f = b / 100 * P['2026-09-30']; be = -f[1] * gC / f[0]
print(f'   at central rates, funds need to grow {be:.1%} a year to offset the CLO trend; their trend is {gF:.1%}')
with open(os.path.join(R, 'credit_fee_split.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['part', 'rate_central_pct', 'rate_p5_pct', 'rate_p95_pct', 'runrate_fees_q3_2025_m', 'runrate_fees_q3_2026_m'])
    for n, c, l, h, x, y in zip(NAMES, b, lo, hi, a, z): w.writerow([n, f'{c:.2f}', f'{l:.2f}', f'{h:.2f}', f'{x:.0f}', f'{y:.0f}'])
