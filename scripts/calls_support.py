# The support for two of the four calls: Q4 2026 DE above $0.80, and CP VII net accrued carry above $100m at 31 December.
import csv, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))

# 1) Q4 DE. Over five quarters DE has tracked segment revenue closely. Consensus revenue and consensus DE don't fit together.
q = [(782.5, 368.4), (1091.8, 436.4), (750.9, 327.0), (1112.2, 472.3), (994.5, 432.5)]   # Q3 2025..Q3 2026, $m (de_quarterly.csv, presentation)
xs, ys = [a for a, _ in q], [c for _, c in q]; mx, my = st.mean(xs), st.mean(ys)
b = sum((a - mx) * (c - my) for a, c in q) / sum((a - mx) ** 2 for a in xs); a0 = my - b * mx
r2 = 1 - sum((c - (a0 + b * a)) ** 2 for a, c in q) / sum((c - my) ** 2 for c in ys)
cons = {(r['period'], r['source'].split()[0]): r for r in rd('consensus_2026_12_02.csv')}
rev = float(cons[('Q4 2026', 'Seeking')]['revenue_consensus_m']); SH = 352.4; TAX = 0.16
de = a0 + b * rev; lo_m = min(c / a for a, c in q)
print(f'1) DE = {a0:.0f} + {b:.3f} x segment revenue (R2 {r2:.2f}, five quarters)')
print(f'   at the ${rev:.1f}m Q4 revenue consensus: DE ${de:.0f}m pre-tax, ${de*(1-TAX)/SH:.2f} a share at {TAX:.0%} tax')
print(f'   at the weakest DE margin of the five quarters ({lo_m:.1%}): ${lo_m*rev*(1-TAX)/SH:.2f}')
print(f'   consensus DE ${cons[("Q4 2026","Seeking")]["eps_consensus"]} (SA, {cons[("Q4 2026","Seeking")]["n"]} analysts) and ${cons[("Q4 2026","Nasdaq")]["eps_consensus"]} (Nasdaq, {cons[("Q4 2026","Nasdaq")]["n"]})')
fy25 = sum(float(r['fre_fy_2025']) for r in rd('segment_fre.csv')); ytd = sum(float(r['fre_9m_2026']) for r in rd('segment_fre.csv'))
fre_lo = fy25 * 1.02 - ytd
print(f'   management\'s FRE guidance alone (bottom of the range, Q4 FRE ${fre_lo:.0f}m, less $24m net interest, no carry): ${(fre_lo-24)*(1-TAX)/SH:.2f}')

# 2) CP VII carry at 31 December, model B from carry_model.py, with 1 December prices
r = rd('cp_vii_quarterly.csv'); tv = lambda x: float(x['realized_value_m']) + float(x['remaining_fair_value_m'])
rows = [(float(a['remaining_fair_value_m']), tv(b) - tv(a), float(b['net_accrued_carry_m']) - float(a['net_accrued_carry_m'])) for a, b in zip(r, r[1:]) if b['net_irr_pct'] == '8']
Sxx = sum(x1 * x1 for x1, _, _ in rows); Syy = sum(x2 * x2 for _, x2, _ in rows); Sxy = sum(x1 * x2 for x1, x2, _ in rows)
Sx1y = sum(x1 * y for x1, _, y in rows); Sx2y = sum(x2 * y for _, x2, y in rows); det = Sxx * Syy - Sxy ** 2
h = (Sx1y * Syy - Sx2y * Sxy) / det; k = (Sx2y * Sxx - Sx1y * Sxy) / det
mkt = {(x['item'], x['date']): float(x['value']) for x in rd('market.csv')}
mf = {x['item']: float(x['value']) for x in rd('medline_nov2026_carlyle_holdings.csv')}
saro_sh = float(rd('carlyle_13f_top2.csv')[1]['shares_2026_09_30'])
cp_sold = mf['cp_circle_class_a_sold_or_repurchased'] + mf['common_units_repurchased']
m3, s3 = mkt[('mdln_close', '2026-09-30')], mkt[('saro_close', '2026-09-30')]
def gain(m, s): return (mf['cp_circle_after'] * (m - m3) + cp_sold * (mf['price_to_sellers'] - m3) + saro_sh * (s - s3)) / 1e6
RV, C0 = 15136.0, 1.0
def carry(m, s): return max(0.0, C0 + h * RV + k * gain(m, s))
m4, s4 = mkt[('mdln_close', '2026-12-02')], mkt[('saro_close', '2026-12-02')]
print(f'\n2) Carry rule: change in carry = {h:.4f} x remaining value + {k:.3f} x change in total value (16 quarters at an 8% net IRR)')
print(f'   2 Dec: Medline ${m4} ({m4/m3-1:+.1%} since 30 Sep), StandardAero ${s4} ({s4/s3-1:+.1%}); CP VII value change ${gain(m4,s4):,.0f}m')
print(f'   carry at 31 Dec if prices hold: ${carry(m4,s4):,.0f}m (quarterly toll {h*RV:,.0f}m already taken)')
lo, hi = 20.0, m4
for _ in range(60):
    mid = (lo + hi) / 2; (lo, hi) = (lo, mid) if carry(mid, s4) > 100 else (mid, hi)
print(f'   with StandardAero where it is, carry falls to $100m at Medline ${mid:.2f} ({mid/m4-1:+.0%} from 1 Dec)')
lo, hi = 0.3, 1.0
for _ in range(60):
    f = (lo + hi) / 2; (lo, hi) = (lo, f) if carry(m4 * f, s4 * f) > 100 else (f, hi)
print(f'   if both fall together: carry reaches $100m after a {f-1:+.0%} move in both (Medline ${m4*f:.2f}, StandardAero ${s4*f:.2f})')
print('   the out-of-sample error of this rule was about $26m a quarter (carry_model.py)')
