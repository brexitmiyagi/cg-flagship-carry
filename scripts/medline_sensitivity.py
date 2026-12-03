# What a Medline move does to CP VII's value and to Carlyle's carry at the Q3 slope.
# A margin loan doesn't change these dollar amounts. The fund's equity in the shares moves
# dollar for dollar with the price either way. The loan matters if the price falls far enough
# for the lender to act, and the size and trigger aren't disclosed.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
q = {r['quarter_end']: r for r in csv.DictReader(open(os.path.join(D, 'cp_vii_quarterly.csv')))}
tv = lambda r: float(r['realized_value_m']) + float(r['remaining_fair_value_m'])
slope = (float(q['2026-09-30']['net_accrued_carry_m']) - float(q['2026-06-30']['net_accrued_carry_m'])) / (tv(q['2026-09-30']) - tv(q['2026-06-30']))
sh_cg = 353914742
cp7_mdln = 149840271; p = 41.19
print(f'CP VII Medline after the November sale: {cp7_mdln:,} shares, ${cp7_mdln*p/1e6:,.0f}m at ${p}')
for m in (-0.25, -0.10, 0.10):
    dv = cp7_mdln * p * m / 1e6
    print(f'   Medline {m:+.0%}: CP VII value {dv:+,.0f}m, carry {dv*slope:+,.0f}m, {dv*slope*1e6/sh_cg:+.2f} a share (slope {slope:.1%})')
