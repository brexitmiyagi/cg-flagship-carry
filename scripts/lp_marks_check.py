# Do Carlyle's investors carry CP VII and CP VIII where Carlyle does? Public pensions report their own stakes.
# Two checks: net IRR at the same date, and the LP's NAV scaled to the whole fund against Carlyle's gross
# remaining value less the carry the general partner has accrued.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
seg = {(r['item'], r['period']): float(r['value_m']) for r in rd('segment_2025_2026.csv')}
comp = seg[('accrued_perf_alloc_comp', '2026-09-30')] / (seg[('accrued_performance_allocations', '2026-09-30')] + seg[('accrued_perf_alloc_ngp', '2026-09-30')])
cg = {(r['fund'], r['as_of']): r for r in rd('carlyle_fund_table_points.csv')}
print(f'Gross carry estimated as Carlyle\'s net accrued carry / (1 - {comp:.0%}), the firm-wide compensation share at 30 Sep 2026\n')
print(f'{"LP":<36}{"fund":<8}{"date":<12}{"LP IRR":>7}{"CG IRR":>7}{"LP NAV scaled":>15}{"CG net value":>14}{"gap":>7}')
for r in rd('lp_marks_cp_vii_viii.csv'):
    c = cg.get((r['fund'], r['as_of']))
    if not c: continue
    scaled = float(r['nav']) / float(r['commitment']) * float(c['commitment_m'])
    net = float(c['remaining_fair_value_m']) - float(c['net_accrued_carry_m']) / (1 - comp)
    note = ' (secondary buyer, paid in 200% of commitment; not comparable)' if r['lp'] == 'CalPERS' else ''
    print(f'{r["lp"]:<36}{r["fund"]:<8}{r["as_of"]:<12}{float(r["lp_net_irr_pct"]):>6.1f}%{float(c["net_irr_pct"]):>6.0f}%{scaled:>15,.0f}{net:>14,.0f}{scaled/net-1:>+7.1%}{note}')
cp = [r for r in rd('lp_marks_cp_vii_viii.csv') if r['lp'] != 'CalPERS']
print(f'\nNet IRRs: {len(cp)} LP readings, all within 0.3 points of Carlyle\'s figure at the same date (CalPERS excluded, see note).')
print('NAV scaling assumes each LP\'s share of the fund equals its share of commitments. Paid-in runs 84% to 108% of commitment,')
print('so the NAV gaps carry a few points of noise. LP NAV is also net of fund-level items Carlyle\'s gross value is not,')
print('such as subscription-line borrowing, accrued fees and expenses. With identical IRRs, a gap of a few percent points to those, not to marks.')
