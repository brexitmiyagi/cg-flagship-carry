# What 2027 consensus revenue says about whether the street is counting on fees or on carry.
# Seeking Alpha's revenue line is Carlyle's total segment revenues (its actuals match for the last five quarters).
import csv, os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data'); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import quarterly_model as qm
rd = lambda n: {r['period']: r for r in csv.DictReader(open(os.path.join(D, n)))}
mix, cons = rd('segment_revenue_mix.csv'), rd('revenue_consensus_2026_12_03.csv')
f = lambda p, k: float(mix[p][k])
ttm = {k: f('FY2025', k) + f('9M2026', k) - f('9M2025', k) for k in ('fee_revenues_m', 'realized_performance_revenues_m', 'realized_principal_investment_income_m', 'interest_income_m', 'realized_net_performance_revenues_m')}
seg = list(csv.DictReader(open(os.path.join(D, 'segment_fre.csv'))))
fre_ttm = sum(float(r['fre_9m_2026']) + float(r['fre_fy_2025']) - float(r['fre_9m_2025']) for r in seg)
margin = fre_ttm / ttm['fee_revenues_m']
net_share = ttm['realized_net_performance_revenues_m'] / ttm['realized_performance_revenues_m']
print(f'Trailing 12 months to Q3 2026 ($m): fee revenues {ttm["fee_revenues_m"]:,.1f}, realized performance revenues {ttm["realized_performance_revenues_m"]:,.1f} '
      f'(net to Carlyle {ttm["realized_net_performance_revenues_m"]:,.1f}, {net_share:.0%}), principal {ttm["realized_principal_investment_income_m"]:,.1f}, interest {ttm["interest_income_m"]:,.1f}')
print(f'FRE margin on fee revenues {margin:.1%}; fee revenue growth, 9M 2026 vs 9M 2025: {f("9M2026","fee_revenues_m")/f("9M2025","fee_revenues_m")-1:+.1%}')
c27 = float(cons['FY2027']['revenue_consensus_m'])
my_fre = sum(r['fre'] for r in qm.run(14797 * 0.8) if r['q'].endswith('2027'))
fees = my_fre / margin; princ, intr = qm.PRINCIPAL * 4, ttm['interest_income_m']
perf = c27 - fees - princ - intr
print(f'\n2027 consensus revenue ${c27:,.1f}m (range {cons["FY2027"]["low_m"]} to {cons["FY2027"]["high_m"]}, {cons["FY2027"]["n"]} estimates)')
print(f'A) with my 2027 fee revenues (${fees:,.0f}m = FRE ${my_fre:,.0f}m / {margin:.1%}), principal ${princ:.0f}m, interest ${intr:.0f}m:')
print(f'   realized performance revenues ${perf:,.0f}m gross, about ${perf*net_share:,.0f}m net to Carlyle (${perf*net_share/4:,.0f}m a quarter)')
print(f'   against ${f("FY2025","realized_performance_revenues_m"):,.1f}m in 2025 and ${f("FY2024","realized_performance_revenues_m"):,.1f}m in 2024: {perf/f("FY2025","realized_performance_revenues_m")-1:+.0%} on 2025')
fees_b = c27 - f('FY2025', 'realized_performance_revenues_m') - princ - intr
print(f'B) with realized performance revenues at the 2025 level: fee revenues would need ${fees_b:,.0f}m, {fees_b/ttm["fee_revenues_m"]-1:+.0%} on the trailing year')
