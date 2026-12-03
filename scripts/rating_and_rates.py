# The rating rule and where it flips with rates.
# Rule (same as my other pieces): SELL when expected 12-month total return is at least 5 points under the cost of equity,
# BUY when it is at least 5 points over, HOLD in between. Cost of equity = 10-year Treasury + beta x implied ERP.
import os, sys, io, csv, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data'); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import valuation_base as vb, pe_fee_schedule as ps, carry_haircut as ch, sotp_build as sb
v = {r['item']: float(r['value']) for r in csv.DictReader(open(os.path.join(D, 'cost_of_equity.csv')))}
ERP, BETA = v['implied_erp_2026_12_01'], 0.67 * v['cg_beta_24m'] + 0.33
PRICE, DIV, TAX = sb.price, 1.40, 0.18
def value(r):
    vb.R = r; ps.R = r
    pe = sum(ps.value(14797 * 0.8, 0.8)[3:5])
    cf = ch.pv(ch.c, ch.m, r) * (1 - TAX)
    return (pe + vb.two_stage(sb.GC) * sb.C + vb.two_stage(sb.GA) * sb.A + sb.carry * cf + sb.inv * sb.IP - (sb.debt - sb.cash)) / sb.SH, cf
def verdict(tr, coe): return 'SELL' if tr <= coe - 0.05 else ('BUY' if tr >= coe + 0.05 else 'HOLD')
print(f'beta {BETA:.2f}, ERP {ERP:.2%}, price ${PRICE:.2f}')
print(f'{"10-year":>8}{"CoE":>8}{"value":>9}{"carry %":>9}{"return":>9}{"SELL line":>11}  rating')
for rf in (0.035, 0.0375, 0.04, 0.0425, 0.045, 0.0475, 0.0506):
    coe = rf + BETA * ERP; val, cf = value(coe); tr = (val + DIV) / PRICE - 1
    print(f'{rf:>8.2%}{coe:>8.2%}{val:>9.2f}{cf:>9.0%}{tr:>+9.1%}{coe-0.05:>+11.1%}  {verdict(tr, coe)}')
lo, hi = 0.02, 0.0506
for _ in range(60):
    mid = (lo + hi) / 2; coe = mid + BETA * ERP; val, _ = value(coe); tr = (val + DIV) / PRICE - 1
    (lo, hi) = (lo, mid) if tr <= coe - 0.05 else (mid, hi)
print(f'SELL holds while the 10-year is above about {hi:.2%} (cost of equity {hi+BETA*ERP:.2%}), all else equal')
coe = v['us_10y_treasury_2026_12_01'] + BETA * ERP; val, _ = value(coe)
print(f'at today\'s inputs: value ${val:.2f}; SELL above ${(val+DIV)/(1+coe-0.05):.2f}, BUY below ${(val+DIV)/(1+coe+0.05):.2f}')
vb.R = ps.R = 0.1175
