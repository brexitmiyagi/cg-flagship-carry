# Sum of the parts on 2027 after-tax FRE by segment, plus carry and balance sheet.
# 1) Peers rebuilt on Carlyle's exact basis: (market value - net accrued carry - investments - cash + debt) / after-tax TTM FRE.
# 2) Three cases. Weights come from how often Carlyle's own 12-month total return has landed in each case's range since 2012.
# 3) Sensitivity to the FRE tax rate and the credit multiple.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
TAX = 0.18                     # FRE tax rate, base case (Carlyle's blended DE rate was 11% YTD; FRE is usually taxed more)
peers = list(csv.DictReader(open(os.path.join(D, 'peer_same_basis.csv'))))
print(f'1) Same basis, after-tax TTM FRE at {TAX:.0%} for everyone')
for p in peers:
    mv = float(p['price_2026_12_02']) * float(p['shares_m'])
    core = mv - float(p['net_accrued_carry_m']) - float(p['investments_m']) - float(p['cash_m']) + float(p['debt_m'])
    print(f'   {p["ticker"]:<4} market value ${mv:,.0f}m, fee business ${core:,.0f}m, TTM FRE ${float(p["ttm_fre_m"]):,.0f}m -> {core/(float(p["ttm_fre_m"])*(1-TAX)):.1f}x')
seg = {r['segment']: r for r in csv.DictReader(open(os.path.join(D, 'segment_fre.csv')))}
ttm = {k: float(v['fre_9m_2026']) + float(v['fre_fy_2025']) - float(v['fre_9m_2025']) for k, v in seg.items()}
fre27 = {'Global Private Equity': ttm['Global Private Equity'] * 0.97 + 42, 'Global Credit': ttm['Global Credit'] * 1.08, 'Carlyle AlpInvest': ttm['Carlyle AlpInvest'] * 1.08}
SH, carry, inv, debt, cash, price, div = 353.914742, 2135.8, 3348.0, 3016.7, 1583.5, 41.00, 1.40
def value(mult, c_pct, i_pct, tax=TAX):
    return (sum(fre27[k] * (1 - tax) * m for k, m in mult.items()) + carry * c_pct + inv * i_pct - (debt - cash)) / SH
cases = {'Bear': ({'Global Private Equity': 7, 'Global Credit': 11, 'Carlyle AlpInvest': 10}, 0.50, 0.80),
         'Base': ({'Global Private Equity': 10, 'Global Credit': 15, 'Carlyle AlpInvest': 14}, 0.75, 0.90),
         'Bull': ({'Global Private Equity': 13, 'Global Credit': 18, 'Carlyle AlpInvest': 17}, 1.00, 1.00)}
vals = {k: value(*v) for k, v in cases.items()}
ret = {k: (v + div) / price - 1 for k, v in vals.items()}
print('\n2) Cases (2027 FRE: ' + ', '.join(f'{k} ${v:,.0f}m' for k, v in fre27.items()) + ')')
for k in cases: print(f'   {k}: ${vals[k]:.2f} a share, total return {ret[k]:+.1%}')
# weights from Carlyle's own history: 12-month total returns from monthly adjusted closes, all start months
m = [float(r['adj_close']) for r in csv.DictReader(open(os.path.join(D, 'cg_monthly_adjclose_yahoo.csv')))][:-1]   # drop the partial-month duplicate row
r12 = [m[i + 12] / m[i] - 1 for i in range(len(m) - 12)]
lo, hi = (ret['Bear'] + ret['Base']) / 2, (ret['Base'] + ret['Bull']) / 2
w = {'Bear': sum(x < lo for x in r12) / len(r12), 'Bull': sum(x > hi for x in r12) / len(r12)}; w['Base'] = 1 - w['Bear'] - w['Bull']
print(f'   {len(r12)} rolling 12-month returns since 2012: below {lo:+.1%} {w["Bear"]:.0%}, above {hi:+.1%} {w["Bull"]:.0%}, between {w["Base"]:.0%}')
ev = sum(w[k] * vals[k] for k in vals)
print(f'   history-weighted target ${ev:.2f}, total return {(ev+div)/price-1:+.1%}; with my earlier 30/50/20 weights ${0.3*vals["Bear"]+0.5*vals["Base"]+0.2*vals["Bull"]:.2f}')
print(f'   HOLD above ${(ev+div)/1.15:.2f} (expected return under 15%), SELL above ${ev+div:.2f}')
print('\n3) Base case per share by FRE tax rate (rows) and credit multiple (columns)')
cm = (13, 14, 15, 16, 17); print('        ' + ''.join(f'{c:>8}x' for c in cm))
for t in (0.12, 0.15, 0.18, 0.21, 0.24):
    row = []
    for c in cm:
        mult = dict(cases['Base'][0]); mult['Global Credit'] = c; row.append(value(mult, 0.75, 0.90, tax=t))
    print(f'   {t:.0%} ' + ''.join(f'{v:9.2f}' for v in row))
implied = (price * SH - carry - inv + debt - cash) / (sum(ttm.values()) * (1 - TAX))
print(f'\nprice implies {implied:.1f}x after-tax TTM FRE; perpetual growth with full payout: ' + ', '.join(f'{rr-1/implied:+.1%} at {rr:.0%}' for rr in (0.10, 0.11, 0.12)))
de26 = 3.08 + 1.12
print(f'dividend $1.40 against my 2026 DE ${de26:.2f} = {1.40/de26:.0%} payout; against consensus $3.63 = {1.40/3.63:.0%}')
