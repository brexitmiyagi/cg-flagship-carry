# The sum-of-the-parts build behind the target, the reconciliation between "what the price implies"
# and my base case, and a grid of Credit growth against AlpInvest growth.
import os, sys, io, contextlib, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import valuation_base as vb
    import pe_fee_schedule as ps
    import carry_haircut as ch
two, at, SH, price = vb.two_stage, vb.at, vb.SH, vb.price
carry, inv, debt, cash = vb.carry, vb.inv, vb.debt, vb.cash
PE = sum(ps.value(14797 * 0.8, 0.8)[3:5])            # base: each CP fund 20% smaller than the last
GC, GA, CP, IP = 0.01, 0.10, round(ch.CARRY_FACTOR, 2), 0.90   # carry: present value after tax from carry_haircut.py; investments: secondary pricing
C, A, P = at['Global Credit'], at['Carlyle AlpInvest'], at['Global Private Equity']
def per_share(gc, ga, cp=CP, ip=IP):
    return (PE + two(gc) * C + two(ga) * A + carry * cp + inv * ip - (debt - cash)) / SH

print(f'Price ${price:.2f} (2 Dec 2026 close), {SH:.1f}m shares, after-tax FRE at 18% tax, {vb.R:.2%} cost of equity (cost_of_equity.py), growth for 5 years then 3%\n')
print(f'{"part":<34}{"after-tax FRE $m":>17}{"multiple":>10}{"growth":>9}{"value $m":>10}{"$/share":>9}')
rows = [('Private equity (fund-by-fund fees)', P, PE / P, 'schedule', PE),
        ('Global Credit', C, two(GC), f'{GC:+.0%}', two(GC) * C),
        ('Carlyle AlpInvest', A, two(GA), f'{GA:+.0%}', two(GA) * A)]
for n, f, m, g, v in rows: print(f'{n:<34}{f:>17,.0f}{m:>9.1f}x{g:>9}{v:>10,.0f}{v/SH:>9.2f}')
fees = sum(r[4] for r in rows)
print(f'{"Fee business":<34}{P+C+A:>17,.0f}{fees/(P+C+A):>9.1f}x{"":>9}{fees:>10,.0f}{fees/SH:>9.2f}')
print(f'{f"Net accrued carry, {CP:.0%} of $2,136m (after tax)":<60}{carry*CP:>10,.0f}{carry*CP/SH:>9.2f}')
print(f'{"Investments after CLO borrowings, 90% of $3,348m":<60}{inv*IP:>10,.0f}{inv*IP/SH:>9.2f}')
print(f'{"Debt less cash ($3,017m - $1,584m)":<60}{-(debt-cash):>10,.0f}{-(debt-cash)/SH:>9.2f}')
base = per_share(GC, GA)
print(f'{"Value per share":<60}{base*SH:>10,.0f}{base:>9.2f}')

# what the price implies, with carry and investments taken at full value (the usual way)
impl = (price * SH - carry - inv + (debt - cash) - PE - two(GA) * A) / C
lo, hi = -0.2, 0.15
for _ in range(80):
    mid = (lo + hi) / 2; (lo, hi) = (mid, hi) if two(mid) < impl else (lo, mid)
g_full = mid
# and with my haircuts applied to the price as well
impl_h = (price * SH - carry * CP - inv * IP + (debt - cash) - PE - two(GA) * A) / C
lo, hi = -0.2, 0.15
for _ in range(80):
    mid = (lo + hi) / 2; (lo, hi) = (mid, hi) if two(mid) < impl_h else (lo, mid)
g_hair = mid
print(f'\nReconciliation, AlpInvest at {GA:.0%}:')
print(f'   carry and investments at full value, the price leaves {impl:.1f}x for Credit, about {g_full:+.1%} growth')
print(f'   with my {CP:.0%}/{IP:.0%} haircuts, the price leaves {impl_h:.1f}x for Credit, about {g_hair:+.1%} growth')
d_credit = (two(GC) - impl) * C / SH; d_hair = (carry * (1 - CP) + inv * (1 - IP)) / SH
print(f'   base minus price = Credit at {two(GC):.1f}x instead of {impl:.1f}x (+${d_credit:.2f}) less the haircuts (-${d_hair:.2f}) = ${d_credit-d_hair:+.2f}; check ${base-price:+.2f}')

print('\nGrid: value per share, Credit growth (rows) against AlpInvest growth (columns), base haircuts; * = within $1 of the price')
gs = [-0.06, -0.04, -0.02, 0.0, 0.02, 0.04, 0.06, 0.08]
ga_cols = [0.0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14]   # AlpInvest columns run to 14% so the base case and its nine-month growth sit inside the grid
print('Credit\\Alp ' + ''.join(f'{g:>8.0%}' for g in ga_cols))
grid = []
for gc in gs:
    line = [per_share(gc, ga) for ga in ga_cols]; grid.append(line)
    print(f'{gc:>10.0%} ' + ''.join(f'{v:>7.2f}' + ('*' if abs(v - price) < 1 else ' ') for v in line))
with open(os.path.join(HERE, '..', 'results', 'sensitivity_grid.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['credit_growth'] + [f'alp_{g:.0%}' for g in ga_cols])
    for gc, line in zip(gs, grid): w.writerow([f'{gc:.0%}'] + [f'{v:.2f}' for v in line])
print(f'\nAlpInvest base growth {GA:.0%}: between the {0.066:.1%} exit run-rate and the {0.139:.1%} nine-month figure (fee_quality.py), close to their midpoint')

div = 1.40
# my rating rule: SELL when expected total return is at least 5 points under the cost of equity,
# BUY when it is at least 5 points over (the BUY half is my own mirror of the rule)
coe = 0.1175
print(f'\nTarget ${base:.2f}: total return {(base+div)/price-1:+.1%}; SELL above ${(base+div)/(1+coe-0.05):.2f}, BUY below ${(base+div)/(1+coe+0.05):.2f}')
print('One lever at a time from the base:')
for k, v in [('Credit grows 4%', per_share(0.04, GA)), ('Credit grows 6%', per_share(0.06, GA)), ('Credit shrinks 3%', per_share(-0.03, GA)),
             ('AlpInvest grows 14%', per_share(GC, 0.14)), ('AlpInvest grows 5%', per_share(GC, 0.05)),
             ('Carry at 75%, no tax (the old haircut)', per_share(GC, GA, 0.75)), ('Carry and investments at full value', per_share(GC, GA, 1, 1)),
             (f'Carry at the low end of its range ({ch.LOW_AT:.0%})', per_share(GC, GA, ch.LOW_AT)),
             (f'Carry at the high end of its range ({ch.HIGH_AT:.0%})', per_share(GC, GA, ch.HIGH_AT))]:
    print(f'   {k:<42} ${v:6.2f} ({v-base:+.2f})')
pe_bull = sum(ps.value(14797, 1.0)[3:5]); print(f'   CP IX the size of CP VIII                  ${base+(pe_bull-PE)/SH:6.2f} ({(pe_bull-PE)/SH:+.2f})')
combo = base + (pe_bull - PE) / SH + (two(0.06) - two(GC)) * C / SH
print(f'   CP IX the size of CP VIII and Credit at 6%  ${combo:6.2f} ({(combo+div)/price-1:+.1%} total return)')

print('\nCost of equity against terminal growth (value per share; PE fee schedule rediscounted too)')
gT = [0.02, 0.03, 0.04]; print('   CoE \\ terminal ' + ''.join(f'{g:>9.0%}' for g in gT))
coe_rows = []
for r in (0.11, 0.1175, 0.128):
    vb.R = r; ps.R = r
    pe_r = sum(ps.value(14797 * 0.8, 0.8)[3:5]); line = []
    for g2 in gT:
        mc, ma = vb.two_stage(GC, g2), vb.two_stage(GA, g2)
        line.append((pe_r + mc * C + ma * A + carry * CP + inv * IP - (debt - cash)) / SH)
    coe_rows.append((r, line)); print(f'   {r:>8.2%}        ' + ''.join(f'{v:>9.2f}' for v in line))
vb.R = 0.1175; ps.R = 0.1175
with open(os.path.join(HERE, '..', 'results', 'coe_terminal_grid.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['cost_of_equity'] + [f'terminal_{g:.0%}' for g in gT])
    for r, line in coe_rows: w.writerow([f'{r:.2%}'] + [f'{v:.2f}' for v in line])
