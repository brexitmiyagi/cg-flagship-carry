# Global Credit, taken apart with what Carlyle discloses: fee-earning AUM by fee basis each quarter,
# the quarterly rollforward of inflows, outflows and market moves, and how much of the fee revenue recurs.
# Carlyle does not publish fees by credit strategy, so the split here is by what the fee is charged on.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
comp = {r['period_end']: {k: float(v) for k, v in r.items() if k.endswith('_m')} for r in rd('credit_feaum_components.csv')}
roll = rd('credit_feaum_rollforward.csv')

def groups(c):
    return {'funds (commitments, invested capital, NAV)': c['commitments_m'] + c['invested_capital_m'] + c['nav_m'],
            'CLOs (collateral at par)': c['clo_collateral_par_m'],
            'Fortitude and other fair value': c['fair_value_and_other_m']}
print('1) Fee-earning AUM by what the fee is charged on, $m')
for a, b in (('2023-12-31', '2026-09-30'), ('2025-09-30', '2026-09-30')):
    ga, gb = groups(comp[a]), groups(comp[b])
    print(f'   {a} -> {b}')
    for k in ga: print(f'      {k:<44} {ga[k]:>8,.0f} -> {gb[k]:>8,.0f}  {gb[k]/ga[k]-1:+6.1%}  ({gb[k]-ga[k]:+,.0f})')
    print(f'      {"total":<44} {comp[a]["total_m"]:>8,.0f} -> {comp[b]["total_m"]:>8,.0f}  {comp[b]["total_m"]/comp[a]["total_m"]-1:+6.1%}')
for c in comp.values(): assert abs(sum(v for k, v in c.items() if k != 'total_m') - c['total_m']) < 2
f0, f1 = groups(comp['2023-12-31'])['funds (commitments, invested capital, NAV)'], groups(comp['2026-09-30'])['funds (commitments, invested capital, NAV)']
print(f'   fund-style fee-earning AUM compounded {(f1/f0)**(1/2.75)-1:.1%} a year over 11 quarters; its share of the total went {f0/comp["2023-12-31"]["total_m"]:.0%} -> {f1/comp["2026-09-30"]["total_m"]:.0%}')
print(f'   Q3 2026 alone: fair value and other {comp["2026-09-30"]["fair_value_and_other_m"]-comp["2026-06-30"]["fair_value_and_other_m"]:+,.0f}m; the 10-Q puts the quarter\'s $5.7bn market decline mainly on Fortitude assets after rates rose')

print('\n2) Quarterly rollforward, $m')
print(f'   {"quarter":<8}{"inflows":>9}{"outflows":>10}{"net flow":>10}{"market":>9}{"FX":>7}{"end":>10}')
for r in roll:
    b, i, o, m, x, e = (float(r[k]) for k in ('begin_m', 'inflows_m', 'outflows_m', 'market_other_m', 'fx_m', 'end_m'))
    assert abs(b + i + o + m + x - e) < 2, r['quarter']
    print(f'   {r["quarter"]:<8}{i:>9,.0f}{o:>10,.0f}{i+o:>10,.0f}{m:>9,.0f}{x:>7,.0f}{e:>10,.0f}')
def ltm(qs):
    rs = [r for r in roll if r['quarter'] in qs]
    s = lambda k: sum(float(r[k]) for r in rs)
    return s('inflows_m'), s('outflows_m'), s('market_other_m'), float(rs[0]['begin_m'])
for lab, qs in (('LTM to Q3 2025', ('2024Q4', '2025Q1', '2025Q2', '2025Q3')), ('LTM to Q3 2026', ('2025Q4', '2026Q1', '2026Q2', '2026Q3'))):
    i, o, m, b = ltm(qs)
    print(f'   {lab}: inflows {i:,.0f}, outflows {o:,.0f}, net flow {i+o:+,.0f} ({(i+o)/b:+.1%} of opening), market and other {m:+,.0f}')
i0, _, _, _ = ltm(('2024Q4', '2025Q1', '2025Q2', '2025Q3')); i1, _, _, _ = ltm(('2025Q4', '2026Q1', '2026Q2', '2026Q3'))
print(f'   LTM inflows {i1/i0-1:+.0%}')

print('\n3) What the fee revenue is made of, nine months ($m)')
fee = {'2025': dict(mgmt=456.1, capmkts=130.0, frpr=86.0, fre=299.4), '2026': dict(mgmt=457.1, capmkts=166.9, frpr=120.3, fre=323.7)}
ONE_OFF = 19.0
for y, v in fee.items():
    tot = v['mgmt'] + v['capmkts'] + v['frpr']
    print(f'   {y}: fee revenue {tot:,.1f}; management fees {v["mgmt"]/tot:.0%}, performance-related fees {v["frpr"]/tot:.0%}, capital markets and transaction fees {v["capmkts"]/tot:.0%}')
v = fee['2026']; tot = v['mgmt'] + v['capmkts'] + v['frpr']; margin = v['fre'] / tot
lo = v['fre'] - v['capmkts'] - ONE_OFF                         # all costs charged to the recurring fees
hi = v['fre'] - (v['capmkts'] + ONE_OFF) * margin             # capital markets fees carry the segment margin
print(f'   FRE {v["fre"]}m. Without capital markets fees and the ${ONE_OFF:.0f}m one-off: ${lo:,.0f}m if every cost stays ({lo/v["fre"]:.0%}),'
      f' ${hi:,.0f}m if those fees carried the {margin:.0%} segment margin ({hi/v["fre"]:.0%})')
print('   so 43% to 75% of this year\'s Credit FRE came from fees that recur' if round(lo/v['fre'],2)==0.43 and round(hi/v['fre'],2)==0.75 else '   (range printed above)')
