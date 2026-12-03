# My 2027 by segment against the street. Segment consensus is not public (the free sources carry DE and revenue only),
# so the comparison is at the level the street publishes, and I back out the FRE consensus DE would need.
import os, sys, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data'); sys.path.insert(0, HERE)
import quarterly_model as qm
rows = qm.run(14797 * 0.8)
y27 = [r for r in rows if r['q'].endswith('2027')]
seg = {r['segment']: r for r in csv.DictReader(open(os.path.join(D, 'segment_fre.csv')))}
ttm = {k: float(v['fre_9m_2026']) + float(v['fre_fy_2025']) - float(v['fre_9m_2025']) for k, v in seg.items()}
mine = {'Global Private Equity': sum(r['pe'] for r in y27), 'Global Credit': sum(r['credit'] for r in y27), 'Carlyle AlpInvest': sum(r['alp'] for r in y27)}
print('2027 FRE by segment, base case ($m), against trailing 12 months to Q3 2026')
for k, v in mine.items(): print(f'   {k:<22} TTM {ttm[k]:>7.1f}   2027 {v:>7.1f}   {v/ttm[k]-1:+.1%}')
tot = sum(mine.values()); print(f'   {"Total":<22} TTM {sum(ttm.values()):>7.1f}   2027 {tot:>7.1f}   {tot/sum(ttm.values())-1:+.1%}')
eps = sum(r['eps'] for r in y27)
cons = {(r['period'], r['source'].split()[0]): float(r['eps_consensus']) for r in csv.DictReader(open(os.path.join(D, 'consensus_2026_12_02.csv')))}
print(f'\n2027 DE a share: mine ${eps:.2f}; consensus ${cons[("FY 2027","Seeking")]:.2f} (Seeking Alpha), ${cons[("FY 2027","Nasdaq")]:.2f} (Nasdaq)')
# extra FRE a year, spread evenly, that takes my DE to consensus with my carry, principal income, interest, tax and share count unchanged
k = sum((1 - (qm.TAX_Q4 if r['q'].startswith('Q4') else qm.TAX_OTHER)) / 4 / s for r, s in zip(y27, [qm.SHARES0 - qm.BUYBACK_Q * (i + 2) for i in range(4)]))
for name in ('Seeking', 'Nasdaq'):
    extra = (cons[('FY 2027', name)] - eps) / k
    print(f'   to reach {name} with my carry ($100m a quarter) and costs, 2027 FRE needs ${tot+extra:,.0f}m, {extra:+,.0f}m above mine ({(tot+extra)/sum(ttm.values())-1:+.0%} on TTM)')
    print(f'      the same {extra:,.0f}m could come from realized carry instead, about ${extra/4:,.0f}m a quarter on top of my $100m')
print(f'\nManagement\'s end-2028 target: FRE $1.9bn+; mine for 2028 ${sum(r["fre"] for r in rows if r["q"].endswith("2028")):,.0f}m, DE ${sum(r["eps"] for r in rows if r["q"].endswith("2028")):.2f} against $6.00+')
qm.G['Global Credit'] = 0.036   # the central Credit fee growth from credit_fee_split.py
up = sum(r['fre'] for r in qm.run(14797 * 0.8) if r['q'].endswith('2027')); qm.G['Global Credit'] = 0.01
print(f'With Credit at the 3.6% central fee growth from credit_fee_split.py instead of 1%, 2027 FRE rises ${up-tot:,.0f}m. It closes little of the gap.')
fy25 = sum(float(v['fre_fy_2025']) for v in seg.values()); ytd = sum(float(v['fre_9m_2026']) for v in seg.values())
print(f'Q4 2026: "full year FRE to be the highest in our firm\'s history" (CFO) needs Q4 FRE above ${fy25-ytd:,.0f}m (FY2025 ${fy25:,.1f}m less 9M 2026 ${ytd:,.1f}m)')
