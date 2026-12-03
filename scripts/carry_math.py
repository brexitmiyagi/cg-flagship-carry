# Every number in the post comes out of this file. Inputs are in ../data, transcribed from
# Carlyle's 10-Q/10-K fund tables, its 13F, Medline's November prospectus and daily closes.
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')

def rows(name):
    return list(csv.DictReader(open(os.path.join(D, name))))

seg = {(r['item'], r['period']): float(r['value_m']) for r in rows('segment_2025_2026.csv')}
mkt = {(r['item'], r['date']): float(r['value']) for r in rows('market.csv')}
cp7 = rows('cp_vii_quarterly.csv')
q = {r['quarter_end']: r for r in cp7}

print('1) CP VII has sat on its hurdle')
at8 = [r['quarter_end'] for r in cp7 if r['net_irr_pct'] == '8']
print(f'   quarters with net IRR printed at 8%: {len(at8)} ({at8[0]} to {at8[-1]})')
lo = min(cp7[-len(at8):], key=lambda r: float(r['net_accrued_carry_m']))
hi = max(cp7[-len(at8):], key=lambda r: float(r['net_accrued_carry_m']))
print(f'   net accrued carry over those quarters ran from ${lo["net_accrued_carry_m"]}m ({lo["quarter_end"]}) to ${hi["net_accrued_carry_m"]}m ({hi["quarter_end"]})')
print(f'   gross IRR {cp7[0]["gross_irr_pct"]}% at {cp7[0]["quarter_end"]} -> {cp7[-1]["gross_irr_pct"]}% at {cp7[-1]["quarter_end"]}')

print('\n2) 2026 so far')
ye, q2, q3 = q['2025-12-31'], q['2026-06-30'], q['2026-09-30']
tv = lambda r: float(r['realized_value_m']) + float(r['remaining_fair_value_m'])
print(f'   CP VII realized ${float(q3["realized_value_m"]) - float(ye["realized_value_m"]):,.0f}m in 9 months; remaining value ${ye["remaining_fair_value_m"]}m -> ${q3["remaining_fair_value_m"]}m')
print(f'   CP VII total value ${tv(ye):,.0f}m -> ${tv(q3):,.0f}m, change ${tv(q3) - tv(ye):,.0f}m ({tv(q3)/tv(ye)-1:+.1%})')
d_cp7 = float(q3['net_accrued_carry_m']) - float(ye['net_accrued_carry_m'])
d_all = float(q3['cg_net_accrued_total_m']) - float(ye['cg_net_accrued_total_m'])
sh = mkt[('cg_shares', '2026-11-03')]
print(f'   CP VII net accrued carry ${ye["net_accrued_carry_m"]}m -> ${q3["net_accrued_carry_m"]}m ({d_cp7:,.0f}m); all of Carlyle {d_all:,.1f}m; CP VII share {d_cp7/d_all:.0%}')
print(f'   per share: CP VII {d_cp7*1e6/sh:.2f}, Carlyle total net accrued now ${float(q3["cg_net_accrued_total_m"])*1e6/sh:.2f}')
acc_alloc = seg[('accrued_performance_allocations', '2026-09-30')] + seg[('accrued_perf_alloc_ngp', '2026-09-30')]
print(f'   comp share of accrued carry at 30 Sep: {seg[("accrued_perf_alloc_comp","2026-09-30")]/acc_alloc:.0%}')

print('\n3) Q3 sensitivity')
d_tv = tv(q3) - tv(q2)
d_c = float(q3['net_accrued_carry_m']) - float(q2['net_accrued_carry_m'])
slope = d_c / d_tv
print(f'   Q3: CP VII total value {d_tv:,.0f}m, net carry to Carlyle {d_c:,.0f}m -> {slope:.1%} of each dollar')
f13 = rows('carlyle_13f_top2.csv')
val_jun = sum(float(r['value_2026_06_30']) for r in f13) / 1e6
val_sep = sum(float(r['value_2026_09_30']) for r in f13) / 1e6
print(f'   13F Medline + StandardAero: ${val_jun:,.0f}m -> ${val_sep:,.0f}m ({val_sep-val_jun:,.0f}m); 30 Sep value vs CP VII remaining value {val_sep/float(q3["remaining_fair_value_m"]):.0%} (13F includes co-invest vehicles)')
for r in f13:
    p2 = float(r['value_2026_06_30']) / float(r['shares_2026_06_30']); p3 = float(r['value_2026_09_30']) / float(r['shares_2026_09_30'])
    print(f'   {r["issuer"]}: ${p2:.2f} -> ${p3:.2f} ({p3/p2-1:+.1%})')

print('\n4) The time cost')
rem = float(q3['remaining_fair_value_m'])
print(f'   at 8% on ${rem:,.0f}m of remaining value: about ${rem*0.08:,.0f}m a year of gains needed to stay at the hurdle')
print(f'   at the Q3 slope that is about ${rem*0.08*slope:,.0f}m a year of Carlyle net carry, ${rem*0.08*slope/4:,.0f}m a quarter, if nothing moves')

print('\n5) Medline secondary and Q4 so far')
mf = {r['item']: float(r['value']) for r in rows('medline_nov2026_carlyle_holdings.csv')}
units = mf['common_units_repurchased']
cp_sold = mf['cp_circle_class_a_sold_or_repurchased'] + units
cg_sold = mf['carlyle_class_a_sold_or_repurchased'] + units
cp_before = mf['cp_circle_after'] + cp_sold
print(f'   Carlyle funds held {mf["carlyle_total_before"]:,.0f} before the offering; CP VII entities {cp_before:,.0f} ({cp_before/mf["carlyle_total_before"]:.1%})')
print(f'   disposed (option exercised, plus the Medline repurchase): Carlyle {cg_sold:,.0f}, CP VII {cp_sold:,.0f}')
print(f'   at ${mf["price_to_sellers"]} to the sellers: Carlyle ${cg_sold*mf["price_to_sellers"]/1e6:,.1f}m, CP VII ${cp_sold*mf["price_to_sellers"]/1e6:,.1f}m')
print(f'   offer $35.50 vs ${mkt[("mdln_close","2026-11-17")]:.2f} close that day ({35.50/mkt[("mdln_close","2026-11-17")]-1:+.1%})')
m3, m4 = mkt[('mdln_close', '2026-09-30')], mkt[('mdln_close', '2026-12-02')]
s3, s4 = mkt[('saro_close', '2026-09-30')], mkt[('saro_close', '2026-12-02')]
saro_sh = float(f13[1]['shares_2026_09_30'])
gain = mf['cp_circle_after'] * (m4 - m3) + cp_sold * (mf['price_to_sellers'] - m3) + saro_sh * (s4 - s3)
print(f'   Medline {m4/m3-1:+.1%}, StandardAero {s4/s3-1:+.1%} since 30 Sep')
print(f'   CP VII side (Medline via CP VII entities, all of the 13F StandardAero) ~ ${gain/1e6:,.0f}m')
print(f'   at the Q3 slope ~ ${gain/1e6*slope:,.0f}m of net carry back, ${gain*slope/sh:.2f} a share')

print('\n6) Fees and what the market pays for them')
ttm_fre = seg[('fre_total', '9M 2026')] + seg[('fre_total', 'FY 2025')] - seg[('fre_total', '9M 2025')]
ttm_de = seg[('de_total', '9M 2026')] + seg[('de_total', 'FY 2025')] - seg[('de_total', '9M 2025')]
print(f'   TTM FRE ${ttm_fre:,.1f}m (FY2025 ${seg[("fre_total","FY 2025")]:,.1f}m); TTM DE ${ttm_de:,.1f}m')
print(f'   Q3 FRE {seg[("fre_total","Q3 2026")]/seg[("fre_total","Q3 2025")]-1:+.1%}; PE fund fees Q3 {seg[("pe_fund_mgmt_fees","Q3 2026")]/seg[("pe_fund_mgmt_fees","Q3 2025")]-1:+.1%}; Q3 DE {seg[("de_total","Q3 2026")]/seg[("de_total","Q3 2025")]-1:+.1%}')
def implied(px, shares, nap, inv, debt, cash, fre):
    cap = px * shares / 1e6
    return cap, (cap - nap - inv + debt - cash) / fre
cap_now, m_now = implied(mkt[('cg_close','2026-12-02')], sh, float(q3['cg_net_accrued_total_m']), seg[('investments_attributable','2026-09-30')], seg[('debt_obligations','2026-09-30')], seg[('cash','2026-09-30')], ttm_fre)
cap_ye, m_ye = implied(mkt[('cg_close','2025-12-31')], mkt[('cg_shares','2025-11-04')], float(ye['cg_net_accrued_total_m']), seg[('investments_attributable','2025-12-31')], seg[('debt_obligations','2025-12-31')], seg[('cash','2025-12-31')], seg[('fre_total','FY 2025')])
print(f'   market cap ${cap_ye:,.0f}m at YE2025 -> ${cap_now:,.0f}m now; price implies {m_ye:.1f}x pre-tax FRE then, {m_now:.1f}x now')
print(f'   stock {mkt[("cg_close","2026-12-02")]/mkt[("cg_close","2025-12-31")]-1:+.1%} since YE; net accrued carry fell {d_all*1e6/sh:.2f} a share; price fell {mkt[("cg_close","2025-12-31")]-mkt[("cg_close","2026-12-02")]:.2f}')
turn = ttm_fre * 1e6 / sh
net_other = (float(q3['cg_net_accrued_total_m']) + seg[('investments_attributable','2026-09-30')] - seg[('debt_obligations','2026-09-30')] + seg[('cash','2026-09-30')]) * 1e6 / sh
print(f'   each 1x of FRE is ${turn:.2f} a share; carry + investments - net debt = ${net_other:.2f} a share')
for m in (7, 8, 9, 10, 12):
    print(f'   at {m}x: ${m*turn + net_other:.2f}')
tgt = 9 * turn + net_other
print(f'   target at 9x: ${tgt:.2f}; with $1.40 of dividends {(tgt+1.40)/mkt[("cg_close","2026-12-02")]-1:+.1%}')
print(f'   price where the market pays 7x: ${7*turn+net_other:.2f}; 10x: ${10*turn+net_other:.2f}')

print('\n7) Dated calls')
q4_pe_fees_2025 = seg[('pe_fund_mgmt_fees', 'FY 2025')] - seg[('pe_fund_mgmt_fees', '9M 2025')]
print(f'   Q4 2025 PE fund management fees ${q4_pe_fees_2025:,.1f}m (the bar for call 3)')
print('   CP VIII at 30 Sep 2026: net IRR 10%, gross 18%, net accrued carry $241m (10-Q fund table)')
