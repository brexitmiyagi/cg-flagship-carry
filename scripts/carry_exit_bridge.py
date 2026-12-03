# What would have to be sold to produce the realized carry 2027 consensus needs.
# Two views: what CP VII's listed stakes could produce, and what conversion rate the whole balance would need.
import csv, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
mkt = {(r['item'], r['date']): float(r['value']) for r in rd('market.csv')}
mf = {r['item']: float(r['value']) for r in rd('medline_nov2026_carlyle_holdings.csv')}
saro_sh = float(rd('carlyle_13f_top2.csv')[1]['shares_2026_09_30'])
DAY = '2026-12-02'
m, s = mkt[('mdln_close', DAY)], mkt[('saro_close', DAY)]
CARRY_DEC31, RV_Q3, GAIN_Q4 = 229.0, 15136.0, 1144.0          # from calls_support.py at 2 Dec prices
rv = RV_Q3 + GAIN_Q4
med, sar = mf['cp_circle_after'] * m / 1e6, saro_sh * s / 1e6
print(f'1) CP VII: remaining value about ${rv:,.0f}m at {DAY} prices; carry to Carlyle about ${CARRY_DEC31:.0f}m (carry rule)')
print(f'   listed stakes: Medline {mf["cp_circle_after"]/1e6:.1f}m shares x ${m} = ${med:,.0f}m; StandardAero {saro_sh/1e6:.1f}m x ${s} = ${sar:,.0f}m')
print(f'   together ${med+sar:,.0f}m, {(med+sar)/rv:.0%} of remaining value')
for share in (0.25, 0.5, 1.0):
    print(f'   selling {share:.0%} of both: about ${CARRY_DEC31*(med+sar)*share/rv:,.0f}m of realized carry, assuming carry comes out pro rata to value sold')
print('   the November Medline sale was about 6% of CP VII\'s Medline shares (10.36m of 160.2m)')
cg = rd('carry_balance_history.csv'); bal = float(cg[-1]['net_accrued_performance_revenues_m'])
print(f'\n2) Whole firm: net accrued carry ${bal:,.1f}m at 30 Sep 2026')
for lab, q in (('my assumption', 100), ('Seeking Alpha 2027 consensus', 150), ('Nasdaq 2027 consensus', 170), ('last seven quarters', 84.6)):
    print(f'   ${q:>5.1f}m a quarter = ${q*4:,.0f}m a year = {q*4/bal:.0%} of the balance ({lab})')
print('   for comparison: Carlyle realized 17.4% a year over 2022 to 2025 and 13.1% in 2025; Blackstone 27.5% in 2025 (peer_carry_conversion.py)')
