# Is Carlyle's discount earned?
# 1) The 2017-2019 fund sample, with the inclusion rule stated, net IRR and cash returned side by side.
# 2) One LP's book (Washington State Investment Board), net to the LP, as an independent cross-check.
# 3) Successor flagship sizes: did investors commit less to the next fund?
# 4) What the share price implies for the private equity fee stream, against a fair multiple for a shrinking one.
# 5) Valuation by CP IX outcome, using the quarterly model's 2027 FRE.
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
sys.path.insert(0, HERE)
import quarterly_model as qm

def rd(name): return list(csv.DictReader(open(os.path.join(D, name))))

# ---- 1) sample ----
# Rule: each firm's flagship and regional flagship buyout funds whose vintage year (or, where the firm reports it,
# investment period start) is 2017, 2018 or 2019. Growth, sector, core and mid-market funds are left out.
IN_WINDOW = lambda r: r['vintage_or_period_start'][:4] in ('2017', '2018', '2019')
rows = rd('buyout_vintage_net_irr_2026_09_30.csv')
print('1) 2017-2019 flagship and regional flagship buyout funds, 30 Sep 2026 (GP fund tables)')
print('   fund                          net IRR   gross realized / invested')
for r in rows:
    n = r['net_irr_pct'] or 'Neg'
    dpi = f"{float(r['realized_m'])/float(r['invested_m']):.2f}x" if r['invested_m'] else 'n/a (invested not reported)'
    flag = '' if IN_WINDOW(r) else '   <- investment period starts Feb 2020, outside the window, shown for reference'
    print(f"   {r['firm']+' '+r['fund']:<30}{n:>6}%   {dpi}{flag}")
peers = [r for r in rows if r['firm'] != 'Carlyle' and IN_WINDOW(r)]
near = [r for r in peers if abs(float(r['net_irr_pct']) - 8) <= 2]
print(f"   peer funds in window: {len(peers)}; within 2 points of 8%: {len(near)} ({', '.join(r['firm']+' '+r['fund'] for r in near)})")
print('   left out by the rule, for example: Carlyle CETP IV (2019, Europe technology) at 18% net; TPG Growth IV (2017) at 12% net')
cp = next(r for r in rows if r['fund'] == 'CP VII')
ranked = sorted([r for r in rows if r['invested_m'] and IN_WINDOW(r)], key=lambda r: float(r['realized_m'])/float(r['invested_m']), reverse=True)
print(f"   CP VII ranks {ranked.index(cp)+1} of {len(ranked)} on gross realized / invested ({float(cp['realized_m'])/float(cp['invested_m']):.2f}x)")

# ---- 2) WSIB ----
print('\n2) Washington State Investment Board, 31 Mar 2026, net to the LP (one LP, one method, one quarter lag)')
w = rd('wsib_buyout_funds_2026_03_31.csv')
for r in sorted(w, key=lambda r: float(r['distributed'])/float(r['paid_in']), reverse=True):
    print(f"   {r['fund']:<36} net IRR {float(r['net_irr_pct']):5.2f}%   distributed / paid-in {float(r['distributed'])/float(r['paid_in']):.2f}x   TVPI {r['multiple']}x")

# ---- 3) successor sizes ----
print('\n3) Successor fund size against predecessor (committed capital)')
s = rd('successor_funds_2026_09_30.csv')
growth = {}
for r in s:
    ch = float(r['succ_committed_m']) / float(r['pred_committed_m']) - 1
    yrs = float(r['succ_start']) - float(r['pred_start'])
    ann = (1 + ch) ** (1 / yrs) - 1
    growth[(r['firm'], r['type'], r['predecessor'])] = ann
    print(f"   {r['firm']:<10} {r['type']:<11} {r['predecessor']:>18} ${float(r['pred_committed_m'])/1000:5.1f}bn -> {r['successor']:<24} ${float(r['succ_committed_m'])/1000:5.1f}bn  {ch:+6.1%}  ({ann:+.1%} a year over {yrs:.1f} years)")

# ---- 4) implied multiple on the private equity fee stream ----
seg = {r['segment']: r for r in rd('segment_fre.csv')}
ttm = {k: float(v['fre_9m_2026']) + float(v['fre_fy_2025']) - float(v['fre_9m_2025']) for k, v in seg.items()}
TAX, R = 0.18, 0.1175
p = next(r for r in rd('peer_same_basis.csv') if r['ticker'] == 'CG')
fee_value = float(p['price_2026_12_02']) * float(p['shares_m']) - float(p['net_accrued_carry_m']) - float(p['investments_m']) - float(p['cash_m']) + float(p['debt_m'])
at = {k: v * (1 - TAX) for k, v in ttm.items()}
print(f'\n4) Fee business priced at ${fee_value:,.0f}m; after-tax TTM FRE: ' + ', '.join(f'{k} ${v:,.0f}m' for k, v in at.items()))
print('   multiple the price leaves for private equity, given multiples on Credit and AlpInvest:')
for mc, ma in ((12, 11), (15, 14), (17.8, 17.8)):
    pe = (fee_value - mc * at['Global Credit'] - ma * at['Carlyle AlpInvest']) / at['Global Private Equity']
    print(f'     Credit {mc}x, AlpInvest {ma}x -> private equity {pe:.1f}x')
g_cg = growth[('Carlyle', 'US flagship', 'CP VII')]
fair = {'shrinks like CP VII to CP VIII': 1 / (R - g_cg), 'holds its size': 1 / R, 'shrinks like CAP V to CAP VI': 1 / (R - growth[('Carlyle', 'regional', 'CAP V')])}
print(f'   fair multiple for a fee stream that, at an {R:.0%} cost of equity and full payout:')
for k, v in fair.items(): print(f'     {k}: {v:.1f}x')
pe_now = (fee_value - 15 * at['Global Credit'] - 14 * at['Carlyle AlpInvest']) / at['Global Private Equity']
gap = (fair['shrinks like CP VII to CP VIII'] - pe_now) * at['Global Private Equity'] / float(p['shares_m'])
print(f"   at Credit 15x and AlpInvest 14x, the price pays {pe_now:.1f}x for private equity against {fair['shrinks like CP VII to CP VIII']:.1f}x fair if CP IX shrinks again: ${gap:.2f} a share of the discount is not earned")

# ---- 5) valuation by CP IX outcome ----
SH, carry, inv, debt, cash, price, div = float(p['shares_m']), float(p['net_accrued_carry_m']), float(p['investments_m']), float(p['debt_m']), float(p['cash_m']), float(p['price_2026_12_02']), 1.40
def fre27(size):
    rows27 = [r for r in qm.run(size) if r['q'].endswith('2027')]
    return {'pe': sum(r['pe'] for r in rows27), 'credit': sum(r['credit'] for r in rows27), 'alp': sum(r['alp'] for r in rows27)}
cases = {
    'Bear (no CP IX, private equity shrinks like CAP V)': (fre27(0), fair['shrinks like CAP V to CAP VI'], 11, 10, 0.50, 0.80),
    'Base (CP IX 20% smaller, like CP VIII was)': (fre27(14797 * 0.8), fair['shrinks like CP VII to CP VIII'], 15, 14, 0.75, 0.90),
    'Bull (CP IX the size of CP VIII)': (fre27(14797), fair['holds its size'], 18, 17, 1.00, 1.00)}
print('\n5) Value by CP IX outcome (2027 FRE from quarterly_model.py, after 18% tax)')
out = {}
for k, (f, mpe, mc, ma, cpct, ipct) in cases.items():
    v = ((f['pe'] * mpe + f['credit'] * mc + f['alp'] * ma) * (1 - TAX) + carry * cpct + inv * ipct - (debt - cash)) / SH
    out[k] = v
    print(f"   {k}: PE {mpe:.1f}x, Credit {mc}x, AlpInvest {ma}x -> ${v:.2f}, total return {(v+div)/price-1:+.1%}")
base = out['Base (CP IX 20% smaller, like CP VIII was)']
print(f'   target = base case ${base:.2f}; BUY needs 15%+ expected return, so below ${(base+div)/1.15:.2f}; SELL above ${base+div:.2f}')
