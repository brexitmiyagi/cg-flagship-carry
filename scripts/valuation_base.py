# Valuation for the piece: the fee-definition check, the Credit and AlpInvest multiples, what the price implies,
# three cases with the levers separated, flagship size against firm FRE, and the CP IX trigger.
import csv, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data'); sys.path.insert(0, HERE)
import pe_fee_schedule as ps
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
TAX, R = 0.18, 0.1175
peers = {p['ticker']: p for p in rd('peer_same_basis.csv')}
g = rd('peer_fee_growth_sbc_2026_09_30.csv'); G = {(x['item'], x['firm']): (float(x['value_9m_2026']), float(x['value_9m_2025'])) for x in g}
def core(p): return float(p['price_2026_12_02']) * float(p['shares_m']) - float(p['net_accrued_carry_m']) - float(p['investments_m']) - float(p['cash_m']) + float(p['debt_m'])

print('1) Stock pay. Carlyle, Blackstone and TPG define FRE to exclude equity-based compensation, and Ares adds')
print('   equity compensation back in its reconciliation, so the four are on the same basis. Charging all of it to fees:')
for k in ('CG', 'TPG', 'BX', 'ARES'):
    p = peers[k]; fre = float(p['ttm_fre_m']); sbc = G[('equity_based_comp', k)][0] * 4 / 3
    print(f'   {k:<4} {core(p)/(fre*(1-TAX)):5.1f}x as reported; stock pay ${sbc:,.0f}m a year ({sbc/fre:.0%} of FRE); after stock pay {core(p)/((fre-sbc)*(1-TAX)):5.1f}x')

print('\n2) Growth, 9 months 2026 against 9 months 2025')
for k in ('CG Global Credit', 'CG AlpInvest', 'CG Global Private Equity', 'BX Credit & Insurance'):
    f = G.get(('fre_segment', k)); m = G.get(('mgmt_fees', k))
    print(f'   {k:<26} management fees {m[0]/m[1]-1:+6.1%}   FRE {f[0]/f[1]-1:+6.1%}')
a_m, a_f = G[('mgmt_fees', 'ARES')], G[('fre', 'ARES')]
print(f'   {"Ares (whole firm)":<26} management fees {a_m[0]/a_m[1]-1:+6.1%}   FRE {a_f[0]/a_f[1]-1:+6.1%}   FRE margin {G[("fre_margin","ARES")][0]}%')
def two_stage(g1, g2=0.03, n=5):
    v = sum((1 + g1) ** k / (1 + R) ** k for k in range(1, n + 1))
    return v + (1 + g1) ** n * (1 + g2) / (R - g2) / (1 + R) ** n
print(f'   multiple of after-tax FRE for g1 growth for 5 years then 3%, at {R:.2%}:')
for g1 in (0.0, 0.04, 0.08, 0.14): print(f'     {g1:.0%}: {two_stage(g1):.1f}x')
print(f'   Ares at 28.6x implies more than {0.14:.0%} for five years on this method; Carlyle Credit grows fees at 0%, FRE at 8%')

seg = {r['segment']: r for r in rd('segment_fre.csv')}
ttm = {k: float(v['fre_9m_2026']) + float(v['fre_fy_2025']) - float(v['fre_9m_2025']) for k, v in seg.items()}
at = {k: v * (1 - TAX) for k, v in ttm.items()}
p = peers['CG']; SH = float(p['shares_m']); price = float(p['price_2026_12_02']); fee_value = core(p)
carry, inv, debt, cash, div = float(p['net_accrued_carry_m']), float(p['investments_m']), float(p['debt_m']), float(p['cash_m']), 1.40
pe = {}
for k, (c9, r10) in {'bear': (0, 0), 'base': (14797 * 0.8, 0.8), 'bull': (14797, 1.0)}.items():
    m0, resid, out, pv, tv, gt = ps.value(c9, r10); pe[k] = pv + tv
ca = at['Global Credit'] + at['Carlyle AlpInvest']
implied = (fee_value - pe['base']) / ca
print(f'\n3) Fee business priced at ${fee_value:,.0f}m. Private equity fee schedule, base: ${pe["base"]:,.0f}m ({pe["base"]/at["Global Private Equity"]:.1f}x after-tax TTM)')
print(f'   That leaves ${fee_value-pe["base"]:,.0f}m for Credit and AlpInvest, {implied:.1f}x their ${ca:,.0f}m of after-tax TTM FRE')
lo, hi = 0.0, 0.14
for _ in range(60):
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if two_stage(mid) < implied else (lo, mid)
print(f'   the price is betting Credit and AlpInvest grow about {mid:.1%} a year for five years, then 3%')

def val(pe_v, mult, cpct, ipct):
    return (pe_v + mult * ca + carry * cpct + inv * ipct - (debt - cash)) / SH
m_base, m_bull, m_bear = two_stage(0.04), two_stage(0.08), two_stage(0.0)
base = val(pe['base'], m_base, 0.75, 0.90)
print(f'\n4) Cases. Credit and AlpInvest: {m_bear:.1f}x (0% growth), {m_base:.1f}x (4%), {m_bull:.1f}x (8%). Carry 50/75/100%, investments 80/90/100%')
print(f'   base ${base:.2f}  (total return {(base+div)/price-1:+.1%})')
print('   one lever at a time from the base:')
for name, v in [('CP IX: no fund (PE bear schedule)', val(pe['bear'], m_base, .75, .90)), ('CP IX: same size as CP VIII (PE bull schedule)', val(pe['bull'], m_base, .75, .90)),
                ('Credit and AlpInvest at 0% growth', val(pe['base'], m_bear, .75, .90)), ('Credit and AlpInvest at 8% growth', val(pe['base'], m_bull, .75, .90)),
                ('carry 50%, investments 80%', val(pe['base'], m_base, .50, .80)), ('carry 100%, investments 100%', val(pe['base'], m_base, 1.0, 1.0))]:
    print(f'     {name:<48} ${v:6.2f}  ({v-base:+.2f})')
bear, bull = val(pe['bear'], m_bear, .5, .8), val(pe['bull'], m_bull, 1.0, 1.0)
print(f'   all levers together: bear ${bear:.2f}, bull ${bull:.2f}')
print(f'   target ${base:.2f}; BUY below ${(base+div)/1.15:.2f} (15% expected return), SELL above ${base+div:.2f}')
json.dump({'base': base, 'bear': bear, 'bull': bull}, open(os.path.join(HERE, '..', 'results', 'valuation_base.json'), 'w'))

print('\n5) Latest flagship buyout fund against the firm\'s annual FRE (9 months 2026 x 4/3; TPG and CG trailing 12 months)')
fl = {'CG': ('CP VIII', 14797, ttm_sum := sum(ttm.values())), 'TPG': ('TPG X', 13811, float(peers['TPG']['ttm_fre_m'])),
      'BX': ('BCP IX', 21816, G[('fre', 'BX')][0] * 4 / 3), 'KKR': ('North America XIII', 18400, G[('fre', 'KKR')][0] * 4 / 3)}
for k, (f, c, fre) in fl.items(): print(f'   {k:<4} {f:<20} ${c/1000:5.1f}bn = {c/fre:4.1f}x annual FRE; a 20% smaller successor removes {0.2*c/fre:.1f}x of FRE in commitments')
bxpe = G[('fre_segment', 'BX Private Equity')][0] / G[('fre', 'BX')][0]
print(f'   private equity share of FRE: Carlyle {ttm["Global Private Equity"]/ttm_sum:.0%}, Blackstone {bxpe:.0%} (its PE segment includes much more than BCP)')

print('\n6) CP IX trigger from Carlyle\'s own filings')
for r in rd('first_close_ratios.csv'):
    print(f"   {r['fund']}: ${float(r['first_reported_m'])/1000:.1f}bn at {r['first_reported_as_of']} against ${float(r['final_m'])/1000:.1f}bn final = {float(r['first_reported_m'])/float(r['final_m']):.0%}")
ratio = 10500 / 14797
print(f'   to match CP VIII from outside investors alone, CP IX needs about ${ratio*14797/1000:.1f}bn of third-party commitments at first close, excluding Potomac')
print(f'   in line with the base case (20% smaller): about ${ratio*14797*0.8/1000:.1f}bn excluding Potomac')
print('   Potomac commits more than $5bn (Q3 2026 call), so a headline first close needs to be above about $15.5bn to clear the BUY bar')
