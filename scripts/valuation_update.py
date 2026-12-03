# Valuation after the fee-quality work. Credit and AlpInvest now get separate growth rates from their
# own fee evidence (fee_quality.py): Credit's management fees are flat ex catch-up and its FRE growth came
# from capital markets fees and a one-off; AlpInvest's fees ex catch-up grew about 14% (exit run-rate about 7%).
import csv, os, sys, json, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data'); sys.path.insert(0, HERE)
import pe_fee_schedule as ps
with contextlib.redirect_stdout(io.StringIO()):
    import valuation_base as vb
TAX, R = 0.18, 0.1175
two = vb.two_stage
at = vb.at; SH, price, div = vb.SH, vb.price, 1.40
carry, inv, debt, cash, fee_value = vb.carry, vb.inv, vb.debt, vb.cash, vb.fee_value
pe = {}
for k, (c9, r10) in {'bear': (0, 0), 'base': (14797 * 0.8, 0.8), 'bull': (14797, 1.0)}.items():
    pe[k] = sum(ps.value(c9, r10)[3:5])
G = {'credit': {'bear': -0.03, 'base': 0.01, 'bull': 0.06}, 'alp': {'bear': 0.05, 'base': 0.10, 'bull': 0.14}}
def val(pe_v, gc, ga, cpct, ipct, extra=0.0):
    return (pe_v + two(gc) * at['Global Credit'] + two(ga) * at['Carlyle AlpInvest'] + extra + carry * cpct + inv * ipct - (debt - cash)) / SH
base = val(pe['base'], G['credit']['base'], G['alp']['base'], .75, .90)
print('Growth for 5 years then 3%, at 11%: Credit ' + ', '.join(f'{k} {g:+.0%} = {two(g):.1f}x' for k, g in G['credit'].items()) +
      ' | AlpInvest ' + ', '.join(f'{k} {g:+.0%} = {two(g):.1f}x' for k, g in G['alp'].items()))
print(f'PE fee schedule (CP VIII steps down when CP IX starts): bear ${pe["bear"]:,.0f}m, base ${pe["base"]:,.0f}m, bull ${pe["bull"]:,.0f}m')
print(f'\nBase ${base:.2f}, total return {(base+div)/price-1:+.1%}')
pend = 230 * 0.5 * ps.MARGIN * (1 - TAX) * two(0.0)
levers = [('AlpInvest grows 14% (bull)', val(pe['base'], G['credit']['base'], .14, .75, .90)), ('AlpInvest grows 5% (bear)', val(pe['base'], G['credit']['base'], .05, .75, .90)),
          ('Credit grows 6% (bull)', val(pe['base'], .06, G['alp']['base'], .75, .90)), ('Credit shrinks 3% (bear)', val(pe['base'], -.03, G['alp']['base'], .75, .90)),
          ('CP IX the size of CP VIII', val(pe['bull'], G['credit']['base'], G['alp']['base'], .75, .90)), ('No CP IX', val(pe['bear'], G['credit']['base'], G['alp']['base'], .75, .90)),
          ('Carry and investments at full value', val(pe['base'], G['credit']['base'], G['alp']['base'], 1, 1)), ('Carry 50%, investments 80%', val(pe['base'], G['credit']['base'], G['alp']['base'], .5, .8)),
          ('Half of the $230m pending fees, net, on top', val(pe['base'], G['credit']['base'], G['alp']['base'], .75, .90, pend))]
print('One lever at a time:')
for k, v in levers: print(f'   {k:<44} ${v:6.2f} ({v-base:+.2f})')
bear = val(pe['bear'], G['credit']['bear'], G['alp']['bear'], .5, .8); bull = val(pe['bull'], G['credit']['bull'], G['alp']['bull'], 1, 1)
print(f'All levers: bear ${bear:.2f}, bull ${bull:.2f}')
combo = val(pe['bull'], .06, G['alp']['base'], .75, .90)
print(f'CP IX on CP VIII path + Credit growing 6%: ${combo:.2f} ({(combo+div)/price-1:+.1%})')
print(f'Target ${base:.2f}; BUY below ${(base+div)/1.15:.2f}; SELL above ${base+div:.2f}')
implied = (fee_value - pe['base'] - two(G['alp']['base']) * at['Carlyle AlpInvest']) / at['Global Credit']
lo, hi = -0.10, 0.14
for _ in range(60):
    mid = (lo + hi) / 2; (lo, hi) = (mid, hi) if two(mid) < implied else (lo, mid)
print(f'With AlpInvest at its base growth, the price leaves {implied:.1f}x for Credit, about {mid:+.1%} growth')
json.dump({'base': base, 'bear': bear, 'bull': bull, 'combo': combo}, open(os.path.join(HERE, '..', 'results', 'valuation_update.json'), 'w'))
