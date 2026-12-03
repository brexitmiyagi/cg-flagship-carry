# Two things my sum of the parts leaves out, and which way each one cuts.
# 1) Carry from funds that haven't marked up yet. My carry factor runs today's balance off with the
#    2022-2026 marks attached, so it decays. Here I strip the marks out, price the balance on its own,
#    and ask what steady yearly stream of new net carry the $41 price is paying for.
# 2) Stock pay. Carlyle's FRE and DE add back equity-based compensation, and so does my valuation.
import os, csv, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
sys.path.insert(0, HERE)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import carry_haircut as ch

R, TAX, G = 0.1175, 0.18, 0.03
PRICE, DIV = 41.00, 1.40
SOTP_VALUE, SOTP_PS = 13317.0, 37.63            # sotp_build.py
FEE_VALUE = 3236.0 + 3781.0 + 3524.0            # PE, Credit, AlpInvest parts in sotp_build.py ($m)
TTM_FRE = 1240.7
MY_DE27 = 4.34
sh = SOTP_VALUE / SOTP_PS
rows = list(csv.DictReader(open(os.path.join(D, 'carry_balance_history.csv'))))
B = float(rows[-1]['net_accrued_performance_revenues_m'])

def rating(value):
    tr = (value + DIV) / PRICE - 1
    return tr, ('SELL' if tr <= R - 0.05 else 'BUY' if tr >= R + 0.05 else 'HOLD')

print('1) Future carry')
c, m = ch.c, ch.m
with_marks = ch.CARRY_FACTOR
no_marks = ch.pv(c, 0.0) * (1 - TAX)
print(f'   balance ${B:,.1f}m; carry factor with 2022-26 marks {with_marks:.1%}, balance alone {no_marks:.1%} (after tax)')
base_ex = SOTP_VALUE - B * (with_marks - no_marks)
print(f'   value with no future carry at all: ${base_ex/sh:.2f} a share (my target credits ${(SOTP_VALUE-base_ex)/sh:.2f} through the marks)')
mult = no_marks / (R - G)          # each future accrued dollar worth the same as today's, a stream growing 3% from next year
implied = PRICE * sh - base_ex
A = implied / mult
print(f'   $41 pays ${implied:,.0f}m (${implied/sh:.2f} a share) for future carry = ${A:,.0f}m a year of new net carry, growing {G:.0%}')

print('   what Carlyle generated (change in balance plus realized, net of carry compensation):')
gen = {}
for a, b in zip(rows, rows[1:]):
    gen[b['period_end']] = (float(b['net_accrued_performance_revenues_m']) - float(a['net_accrued_performance_revenues_m']) + float(b['realized_net_performance_revenues_in_period_m']), float(b['period_years']))
for k, (v, y) in gen.items(): print(f'      {k}: {v:+8,.1f}  ({y:.2f} yr)')
def avg(keys): return sum(gen[k][0] for k in keys) / sum(gen[k][1] for k in keys)
windows = {'2022 to Q3 2026': ['2022-12-31', '2023-12-31', '2024-12-31', '2025-12-31', '2026-09-30'],
           '2022 to 2025': ['2022-12-31', '2023-12-31', '2024-12-31', '2025-12-31'],
           '2021 to 2025, with the 2021 boom': ['2021-12-31', '2022-12-31', '2023-12-31', '2024-12-31', '2025-12-31']}
for name, keys in windows.items():
    a = avg(keys); v = (base_ex + a * mult) / sh; tr, rt = rating(v)
    print(f'   {name:<34} ${a:6,.0f}m a year -> value ${v:5.2f}, return {tr:+.1%}, {rt}')
sell_value = PRICE * (1 + R - 0.05) - DIV
a_sell = (sell_value * sh - base_ex) / mult
print(f'   the SELL holds unless new net carry runs above ${a_sell:,.0f}m a year for good (value ${sell_value:.2f})')

seg = list(csv.DictReader(open(os.path.join(D, 'accrued_performance_allocations_by_segment.csv'))))
print('\n   where gross accrued carry sits (Carlyle does not disclose it fund by fund beyond its largest fund):')
for r in seg:
    a0, a1 = float(r['gross_2025_12_31_m']), float(r['gross_2026_09_30_m'])
    print(f'      {r["segment"]:<22} {a0:8,.1f} -> {a1:8,.1f}  {a1/a0-1:+6.1%}')
print(f'      CP VIII about 12% of the total at 30 Sep 2026, about ${0.12*float(seg[-1]["gross_2026_09_30_m"]):,.0f}m gross')

print('\n2) Stock pay')
s = {r['item']: float(r['value_9m_2026']) for r in csv.DictReader(open(os.path.join(D, 'stock_pay_2026.csv')))}
ann = s['equity_based_comp_added_back_to_de_m'] / 0.75
ps_pre, ps_post = ann / sh, ann * (1 - TAX) / sh
print(f'   equity-based compensation added back to DE: ${s["equity_based_comp_added_back_to_de_m"]:.1f}m in 9M 2026, about ${ann:,.0f}m a year, {ann/TTM_FRE:.0%} of trailing FRE')
print(f'   ${ps_pre:.2f} a share before tax, ${ps_post:.2f} after; 2027 P/DE {PRICE/MY_DE27:.1f}x as reported, {PRICE/(MY_DE27-ps_post):.1f}x after stock pay')
fee_mult = FEE_VALUE / (TTM_FRE * (1 - TAX))
for share in (1.0, 0.5):
    hit = ann * share * (1 - TAX) * fee_mult / sh
    print(f'   charging {share:.0%} of it to the fee business at my blended {fee_mult:.1f}x: -${hit:.2f} a share')
