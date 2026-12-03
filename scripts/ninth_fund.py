# The CP IX side: what a ninth flagship fund adds to fees, how big the structured seed is,
# and the giveback and warehouse lines from Note 7 of the Q3 10-Q.
import csv, os, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
x = {r['item']: float(r['value']) for r in csv.DictReader(open(os.path.join(D, 'ninth_fund_inputs.csv')))}
seg = {(r['item'], r['period']): float(r['value_m']) for r in csv.DictReader(open(os.path.join(D, 'segment_2025_2026.csv')))}
mkt = {(r['item'], r['date']): float(r['value']) for r in csv.DictReader(open(os.path.join(D, 'market.csv')))}
sh = mkt[('cg_shares', '2026-11-03')]
ttm_fre = seg[('fre_total', '9M 2026')] + seg[('fre_total', 'FY 2025')] - seg[('fre_total', '9M 2025')]

print('1) Private equity fees and fee-earning AUM')
print(f'   GPE fee-earning AUM {x["gpe_fee_earning_aum_2025_09_30"]:,.0f} -> {x["gpe_fee_earning_aum_2026_09_30"]:,.0f} ({x["gpe_fee_earning_aum_2026_09_30"]/x["gpe_fee_earning_aum_2025_09_30"]-1:+.1%})')
rate = x['gpe_fund_mgmt_fees_q3_2026'] * 4 / x['gpe_fee_earning_aum_2026_09_30']
print(f'   Q3 fees annualised over period-end fee-earning AUM: {rate:.2%}')

print('\n2) A ninth fund the size of the eighth, at that blended rate')
fees = x['cp_viii_committed'] * rate
fre = fees * x['fre_margin_q3_2026']
print(f'   ${x["cp_viii_committed"]:,.0f}m x {rate:.2%} = ${fees:,.0f}m of fees a year, ${fre:,.0f}m of FRE at a {x["fre_margin_q3_2026"]:.0%} margin')
print(f'   that is {fre/ttm_fre:.1%} of TTM FRE (${ttm_fre:,.1f}m); per share at 8x ${fre*8e6/sh:.2f}, at 9x ${fre*9e6/sh:.2f}')
print('   gross: before any step-down on CP VIII, which Carlyle does not size')

print('\n3) The structured seed')
print(f'   ${x["potomac_cp_ix_commitment"]:,.0f}m into CP IX = {x["potomac_cp_ix_commitment"]/x["cp_viii_committed"]:.0%} of a fund the size of CP VIII')
print(f'   ${x["potomac_cp_vii_viii_stakes"]:,.0f}m of CP VII and CP VIII stakes in an ${x["potomac_total"]:,.0f}m structure, about half bank debt (~${x["potomac_total"]/2:,.0f}m)')
print(f'   CP VII realized {x["cp_vii_realized"]/x["cp_vii_invested"]:.0%} of invested capital so far; CP VIII invested {x["cp_viii_invested"]/x["cp_viii_committed"]:.0%} of commitments')

print('\n4) Note 7 lines')
g0, g1 = x['giveback_accrued_2025_12_31'], x['giveback_accrued_2026_09_30']
print(f'   accrued giveback ${g0}m -> ${g1}m ({g1/g0-1:+.0%}); Carlyle\'s own share ${x["giveback_net_to_carlyle_2026_09_30"]}m, ${x["giveback_net_to_carlyle_2026_09_30"]*1e6/sh:.2f} a share; ${x["giveback_if_worthless"]:,.0f}m if every fund went to zero')
print(f'   warehoused commitment ${x["warehoused_commitment"]}m, ${x["warehoused_sold_by_2026_09_30"]}m sold by 30 Sep, the rest in October')

print('\n5) Medline lock-up')
end = datetime.date(2026, 11, 17) + datetime.timedelta(days=75)
print(f'   75 days from the 17 Nov 2026 prospectus date: {end}')
