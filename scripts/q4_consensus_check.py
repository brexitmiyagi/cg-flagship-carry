# Is the Q4 2026 consensus stale, or does the street know something? Three checks: when it was last updated,
# whether any estimate reaches management's own floor, and how Carlyle's Q4s have landed against consensus before.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
seg = rd('segment_fre.csv'); fy25 = sum(float(r['fre_fy_2025']) for r in seg); ytd = sum(float(r['fre_9m_2026']) for r in seg)
SH, INT, TAX = 352.4, 24.0, 0.16
floor_guid = (fy25 * 1.02 - ytd - INT) * (1 - TAX) / SH
floor_record = (fy25 - ytd - INT) * (1 - TAX) / SH
print(f'1) Floors from management, no realized carry or principal income, $24m net interest, {TAX:.0%} tax')
print(f'   "highest FRE in our firm\'s history": Q4 FRE above ${fy25-ytd:,.0f}m -> DE ${floor_record:.2f}')
print(f'   bottom of the guidance range: Q4 FRE ${fy25*1.02-ytd:,.0f}m -> DE ${floor_guid:.2f}; at a 25% tax rate ${(fy25*1.02-ytd-INT)*0.75/SH:.2f}')
for r in rd('q4_2026_estimate_spread.csv'):
    print(f'   {r["source"]}: mean ${float(r["mean"]):.2f}, range ${r["low"]} to ${r["high"]}, {r["n"]} estimates ({r["as_of"]})')
print('   The Seeking Alpha consensus was last updated a week after the Q3 report, so it isn\'t stale.')
print(f'   Its highest estimate, $0.62, is below the ${floor_guid:.2f} guidance floor. Nasdaq\'s high, $0.72, is above it.')
print('   The only Q4 cost I can find in the filings that size: Carlyle\'s own share of accrued giveback, $68.5m ($0.19 a share),')
print('   which the 10-Q says "generally is not paid until the end of a fund\'s life".')

h = rd('de_consensus_history.csv')
print('\n2) Carlyle DE against consensus, by quarter (actual / consensus - 1)')
q4 = [r for r in h if r['quarter'].endswith('Q4')]
for r in q4: print(f'   {r["quarter"]}: actual ${float(r["de_actual"]):.2f} vs ${float(r["consensus_mean"]):.2f} ({float(r["de_actual"])/float(r["consensus_mean"])-1:+.0%})')
beats = sum(float(r['de_actual']) >= float(r['consensus_mean']) for r in q4[-5:])
print(f'   Q4 beat or met consensus in {beats} of the last 5 years')
allq = [r for r in h if r['consensus_mean']]
print(f'   all quarters since Q3 2020: beat or met in {sum(float(r["de_actual"])>=float(r["consensus_mean"]) for r in allq)} of {len(allq)}')
low_cons = min((float(r['consensus_mean']), r['quarter']) for r in h if r['quarter'] >= '2021Q2')
low_act = min((float(r['de_actual']), r['quarter']) for r in h if r['quarter'] >= '2021Q1')
print(f'   $0.55 is below every quarterly consensus since 2021Q1 (lowest after that: ${low_cons[0]:.2f} in {low_cons[1]})')
print(f'   and would be the lowest actual DE since 2020Q3 (lowest since 2021Q1: ${low_act[0]:.2f} in {low_act[1]})')

# 3) Where the floor claim breaks: Q4 DE a share with no realized carry and no principal income
q = rd('de_quarterly.csv')
print('\n3) Carlyle\'s DE tax rate, last five quarters: ' + ', '.join(f'{r["quarter"]} {float(r["de_taxes_m"])/float(r["distributable_earnings_m"]):.1%}' for r in q))
print('   Net interest, last five quarters ($m): ' + ', '.join(f'{r["quarter"]} {float(r["net_interest_m"]):.1f}' for r in q))
print('   Q4 DE a share, zero carry, by Q4 FRE (rows) and tax rate (columns), net interest $24m')
taxes = (0.08, 0.16, 0.20, 0.25)
print('   FRE \\ tax      ' + ''.join(f'{t:>8.0%}' for t in taxes))
for lab, fre in (('$286m record', fy25 - ytd), ('$311m guide low', fy25 * 1.02 - ytd), ('$336m guide mid', fy25 * 1.04 - ytd)):
    print(f'   {lab:<16}' + ''.join(f'{(fre-24)*(1-t)/SH:>8.2f}' for t in taxes))
be = 1 - 0.62 * SH / (fy25 * 1.02 - ytd - 24)
print(f'   the guidance-low floor falls to the top estimate ($0.62) at a {be:.1%} tax rate; at $30m net interest the floor is ${(fy25*1.02-ytd-30)*(1-TAX)/SH:.2f}')
need = lambda t: 0.80 * SH / (1 - t) - (fy25 * 1.02 - ytd - 24)
print(f'   my $0.80 needs realized carry plus principal income of ${need(0.16):.0f}m at 16% tax, ${need(0.25):.0f}m at 25% (on guidance-low FRE)')
rc = rd('realized_carry_quarterly.csv'); tot = sum(float(r['realized_net_performance_revenues_m']) for r in rc)
print(f'   realized net carry, seven quarters to Q3 2026: ${tot:,.1f}m, ${tot/7:.1f}m a quarter; Q4 2025 was ${float(rc[2]["realized_net_performance_revenues_m"]):.1f}m')
