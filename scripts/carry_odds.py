# Odds for CP VII carry at 31 Dec 2026 from option prices on Medline and StandardAero, moving together
# with their historical daily correlation. These are risk-neutral probabilities (what options price),
# not forecasts. The private book is held flat. Also the Medline hedge ratio for a Carlyle holder.
import csv, os, random, datetime as dt
from math import log, sqrt, exp, erf
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
N = lambda x: 0.5 * (1 + erf(x / sqrt(2)))
def bs(S, K, T, r, v, put=False):
    d1 = (log(S / K) + (r + v * v / 2) * T) / (v * sqrt(T)); d2 = d1 - v * sqrt(T)
    c = S * N(d1) - K * exp(-r * T) * N(d2)
    return (c - S + K * exp(-r * T), N(d1) - 1) if put else (c, N(d1))
def iv(S, K, T, r, p):
    lo, hi = 0.01, 3.0
    for _ in range(100):
        m = (lo + hi) / 2
        if bs(S, K, T, r, m)[0] > p: hi = m
        else: lo = m
    return m
r, t0 = 0.045, dt.date(2026, 11, 27)
def avg_iv(file, S):
    v = []
    for o in csv.DictReader(open(os.path.join(D, file))):
        T = (dt.date.fromisoformat(o['expiry']) - t0).days / 365
        v.append(iv(S, float(o['strike']), T, r, (float(o['call_bid']) + float(o['call_ask'])) / 2))
    return sum(v) / len(v), len(v)
sM, nM = avg_iv('mdln_options_2026_11_27.csv', 41.19); sS, nS = avg_iv('saro_options_2026_11_27.csv', 28.09)
def rets(f):
    p = {x['date']: float(x['close']) for x in csv.DictReader(open(os.path.join(D, f)))}; return p
m, s = rets('mdln_daily_yahoo.csv'), rets('saro_daily_yahoo.csv')
days = sorted(set(m) & set(s)); rm = [log(m[b] / m[a]) for a, b in zip(days, days[1:])]; rs = [log(s[b] / s[a]) for a, b in zip(days, days[1:])]
mm, ms = sum(rm) / len(rm), sum(rs) / len(rs)
cov = sum((x - mm) * (y - ms) for x, y in zip(rm, rs)); rho = cov / sqrt(sum((x - mm) ** 2 for x in rm) * sum((y - ms) ** 2 for y in rs))
print(f'implied vol: Medline {sM:.1%} ({nM} quotes), StandardAero {sS:.1%} ({nS} quotes); daily correlation {days[0]} to {days[-1]}: {rho:.2f} ({len(rm)} days)')
print('quotes are 27 Nov closing bids and asks, several wide and thinly traded')
T = (dt.date(2026, 12, 31) - t0).days / 365
# model B from carry_model.py, refit here so this file stands alone
q = list(csv.DictReader(open(os.path.join(D, 'cp_vii_quarterly.csv'))))
tv = lambda x: float(x['realized_value_m']) + float(x['remaining_fair_value_m'])
rows = [(float(a['remaining_fair_value_m']), tv(bq) - tv(a), float(bq['net_accrued_carry_m']) - float(a['net_accrued_carry_m'])) for a, bq in zip(q, q[1:]) if bq['net_irr_pct'] == '8']
s11 = sum(x * x for x, _, _ in rows); s22 = sum(y * y for _, y, _ in rows); s12 = sum(x * y for x, y, _ in rows)
t1 = sum(x * c for x, _, c in rows); t2 = sum(y * c for _, y, c in rows); det = s11 * s22 - s12 * s12
h = (t1 * s22 - t2 * s12) / det; b = (t2 * s11 - t1 * s12) / det
carry_now = 1 + h * 15136 + b * 1546.0
cpM, cpS = 149840271, 84587035
random.seed(7); n = 200000; below = zero = 0; tot = 0.0
for _ in range(n):
    z1 = random.gauss(0, 1); z2 = rho * z1 + sqrt(1 - rho * rho) * random.gauss(0, 1)
    pM = 41.19 * exp((r - sM * sM / 2) * T + sM * sqrt(T) * z1); pS = 28.09 * exp((r - sS * sS / 2) * T + sS * sqrt(T) * z2)
    c = max(0.0, carry_now + b * (cpM * (pM - 41.19) + cpS * (pS - 28.09)) / 1e6)
    tot += c; below += c < 100; zero += c == 0
print(f'carry at 31 Dec if prices hold: ${carry_now:.0f}m (model B)')
print(f'joint Medline/StandardAero, {n:,} draws: P(carry < $100m) {below/n:.1%}, P(carry = 0) {zero/n:.2%}, expected ${tot/n:.0f}m')
# hedge ratio
sh = 353.914742
mdln_per_cg = cpM * b / 1e6 / sh
print(f'\nMedline exposure through carry: {cpM:,} x {b:.3f} / {sh:.1f}m = {mdln_per_cg:.3f} Medline shares per Carlyle share (pre-tax)')
print(f'a 10% Medline move = ${mdln_per_cg*4.119:.2f} per Carlyle share = {mdln_per_cg*4.119/40.70:.1%} of the price')
Tp = (dt.date(2027, 2, 19) - t0).days / 365
put, dlt = bs(41.19, 40, Tp, r, sM, put=True)
k = mdln_per_cg * 1000 / (100 * abs(dlt))
print(f'Feb 19 2027 $40 put at {sM:.0%} vol: model value ${put:.2f}, delta {dlt:.2f}; per 1,000 Carlyle shares {k:.1f} contracts, quoted bid/ask $2.00/$2.35 -> about ${k*100*2.35:,.0f} at the ask, {k*100*2.35/40700:.2%} of a $40,700 position')
