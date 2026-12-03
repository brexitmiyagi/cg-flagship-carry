# Quality of Carlyle's fee growth: catch-up fees stripped out, what drove Credit's FRE, fee rates over
# 12 quarters, pending fee-earning AUM against what fees did, capital return net of stock pay, an investor
# re-up census for CP VII to CP VIII, and how much accrued carry turned into cash.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
det = {(r['segment'], r['line']): r for r in rd('segment_fee_detail_2026_09_30.csv')}
q = rd('segment_feaum_rate_2023_2026.csv'); Q = {r['period_end']: r for r in q}

print('1) Catch-up fees stripped out (annualized rate excludes catch-up; fees ex catch-up = rate x average FEAUM x 3/4)')
out = {}
for seg, key in (('Carlyle AlpInvest', 'alp'), ('Global Credit', 'credit')):
    res = {}
    for yr, b, e in (('2025', '2024-12-31', '2025-09-30'), ('2026', '2025-12-31', '2026-09-30')):
        avg = (float(Q[b][f'{key}_feaum_m']) + float(Q[e][f'{key}_feaum_m'])) / 2
        ex = float(Q[e][f'{key}_rate_pct']) / 100 * avg * 0.75
        rep = float(det[(seg, 'Fund management fees')]['nm_' + yr])
        res[yr] = (ex, rep, rep - ex)
    g_ex = res['2026'][0] / res['2025'][0] - 1
    exit_ = float(Q['2026-09-30'][f'{key}_rate_pct']) * float(Q['2026-09-30'][f'{key}_feaum_m']) / (float(Q['2025-09-30'][f'{key}_rate_pct']) * float(Q['2025-09-30'][f'{key}_feaum_m'])) - 1
    out[key] = (res, g_ex)
    print(f'   {seg}: 9M fees reported ${res["2025"][1]:.1f}m -> ${res["2026"][1]:.1f}m ({res["2026"][1]/res["2025"][1]-1:+.1%}); ex catch-up about ${res["2025"][0]:.0f}m -> ${res["2026"][0]:.0f}m ({g_ex:+.1%}); implied catch-up about ${res["2025"][2]:.0f}m and ${res["2026"][2]:.0f}m; exit run-rate (rate x period-end FEAUM) {exit_:+.1%}')
    print(f'      rates are rounded to 0.01 points, which moves the ex catch-up figure by about +/-${0.00005*float(Q["2026-09-30"][f"{key}_feaum_m"])*0.75:.0f}m')
f25, f26 = float(det[('Carlyle AlpInvest', 'Fee Related Earnings')]['nm_2025']), float(det[('Carlyle AlpInvest', 'Fee Related Earnings')]['nm_2026'])
c25, c26 = out['alp'][0]['2025'][2], out['alp'][0]['2026'][2]
print(f'   AlpInvest FRE ex catch-up: lower bound using only the $31.1m Q3 difference Carlyle states: {f26/(f25-31.1)-1:+.1%}; using my implied catch-up: {(f26-c26)/(f25-c25)-1:+.1%}')

print('\n2) Global Credit FRE bridge, 9 months 2026 against 2025 ($m)')
L = lambda l: float(det[('Global Credit', l)]['nm_2026']) - float(det[('Global Credit', l)]['nm_2025'])
items = [('fund management fees', L('Fund management fees')), ('transaction and capital markets fees', L('Portfolio advisory and transaction fees net and other')),
         ('fee related performance revenues', L('Fee related performance revenues')), ('cash compensation', -L('Cash-based compensation and benefits')),
         ('G&A', -L('General administrative and other indirect expenses')), ('depreciation', -L('Depreciation and amortization'))]
for k, v in items: print(f'   {k:<40} {v:+7.1f}')
tot = sum(v for _, v in items); print(f'   {"FRE change":<40} {tot:+7.1f}')
core = float(det[('Global Credit', 'Fee Related Earnings')]['nm_2026']) - L('Portfolio advisory and transaction fees net and other') - 19.0
print(f'   holding capital markets fees at 2025 and removing the ~$19m one-off ABF catch-up: FRE ${core:.1f}m vs ${float(det[("Global Credit","Fee Related Earnings")]["nm_2025"]):.1f}m, {core/float(det[("Global Credit","Fee Related Earnings")]["nm_2025"])-1:+.1%}')

print('\n3) Annualized management fee rate ex catch-up (year to date) and fee-earning AUM, 12 quarters')
for r in q: print(f"   {r['period_end']}: PE {r['gpe_rate_pct']}% on ${float(r['gpe_feaum_m'])/1000:.1f}bn | Credit {r['credit_rate_pct']}% on ${float(r['credit_feaum_m'])/1000:.1f}bn | AlpInvest {r['alp_rate_pct']}% on ${float(r['alp_feaum_m'])/1000:.1f}bn")

print('\n4) Pending fee-earning AUM and what fees did')
for r in rd('pending_feaum_history.csv'): print(f"   {r['quarter']}: ${r['pending_feaum_bn']}bn")
print('   Pending was $21bn at Q3 2024 and $19bn at Q3 2025. Fund management fees for 9M 2026 were $1,651.5m against $1,689.0m (-2.2%).')
print(f'   The $230m claim on $28bn is {230/28000:.2%} of pending AUM, gross of step-downs and realizations')

print('\n5) Capital return net of stock pay, 9 months 2026 ($m)')
c = {r['item']: float(r['usd_m']) for r in rd('capital_return_9m_2026.csv')}
gross = c['dividends_and_distributions_common'] + c['open_market_repurchases'] + c['shares_withheld_for_tax_on_vesting']
net = gross - c['equity_based_compensation_expense']
mcap = 41.00 * 353.914742
print(f"   dividends {c['dividends_and_distributions_common']:.1f} + open-market buybacks {c['open_market_repurchases']:.1f} + tax withholding on vesting {c['shares_withheld_for_tax_on_vesting']:.1f} = {gross:.1f}; less stock pay {c['equity_based_compensation_expense']:.1f} = {net:.1f}")
print(f'   annualized against ${mcap:,.0f}m market value: headline {gross*4/3/mcap:.1%}, net of stock pay {net*4/3/mcap:.1%}')
print(f"   {c['shares_withheld_for_tax_on_vesting']/(c['open_market_repurchases']+c['shares_withheld_for_tax_on_vesting']):.0%} of the $719.3m 'repurchased or withheld' was tax withholding on vesting stock; {c['net_shares_issued_for_awards_m']:.1f}m net new shares went out for awards against {c['shares_repurchased_or_withheld_m']:.2f}m bought or withheld")

print('\n6) Investor re-up census, CP VII to CP VIII (plans whose own reports give both commitments)')
both = [r for r in rd('lp_reup_census.csv') if r['cp_vii_commit_m'] not in ('', '0') and r['cp_viii_commit_m'] not in ('', 'listed')]
for r in rd('lp_reup_census.csv'): print(f"   {r['plan']:<44} CP VII {r['cp_vii_commit_m'] or '-':>5}  CP VIII {r['cp_viii_commit_m'] or '-':>6}  ({r['as_of']}) {r['note']}")
a, b = sum(float(r['cp_vii_commit_m']) for r in both), sum(float(r['cp_viii_commit_m']) for r in both)
print(f'   {len(both)} plans with both: ${a:,.0f}m -> ${b:,.0f}m ({b/a-1:+.0%}); fund as a whole -20.1%. Excluding CalPERS (commitment figure in doubt): ' +
      f"${a-300:,.0f}m -> ${b-375:,.0f}m ({(b-375)/(a-300)-1:+.0%})")

print('\n7) Accrued carry into cash, 2026 ($m)')
acc_start, acc_end, realized = 2859.3, 2135.8, 20.5 + 114.6 + 99.8
print(f'   net accrued performance revenues ${acc_start:,.1f}m at end-2025, ${acc_end:,.1f}m at 30 Sep; realized net performance revenues 9M ${realized:.1f}m')
print(f'   {realized/acc_start:.1%} of the opening balance became cash in nine months; the balance fell ${acc_start-acc_end:,.1f}m, of which CP VII $691m')
