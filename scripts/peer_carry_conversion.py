# Carlyle's carry conversion against Blackstone's, same test: realized carry net of carry compensation as a share
# of the opening net accrued balance, and marks as the rest of the change. KKR changed its carry disclosure after
# its 2022 reorganization and Apollo's balance mixes in insurance, so neither is on the same basis; I leave them out.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
bx = list(csv.DictReader(open(os.path.join(D, 'bx_carry_balance_history.csv'))))
cg = list(csv.DictReader(open(os.path.join(D, 'carry_balance_history.csv'))))
def run(rows, bal, real):
    out = []; rs = ms = by = 0.0
    for a, b in zip(rows, rows[1:]):
        b0, b1, r = bal(a), bal(b), real(b); m = b1 - b0 + r
        out.append((b, b0, r, m))
        if 2022 <= int(str(b.get('year_end') or b['period_end'][:4])) <= 2025: rs += r; ms += m; by += b0
    return out, rs / by, ms / by
bx_out, bx_c, bx_m = run(bx, lambda r: float(r['net_accrued_performance_revenues_m']),
                         lambda r: float(r['realized_performance_revenues_m']) - float(r['realized_performance_compensation_m']))
cg_full = [r for r in cg if r['period_end'][5:] == '12-31']
cg_out, cg_c, cg_m = run(cg_full, lambda r: float(r['net_accrued_performance_revenues_m']), lambda r: float(r['realized_net_performance_revenues_in_period_m']))
print('Realized net carry as a share of the opening net accrued balance, by year')
print(f'{"year":<6}{"Carlyle":>9}{"Blackstone":>12}')
for (b1, o1, r1, _), (b2, o2, r2, _) in zip(cg_out, bx_out):
    print(f'{b1["period_end"][:4]:<6}{r1/o1:>9.1%}{r2/o2:>12.1%}')
print(f'\n2022 to 2025: Carlyle turned {cg_c:.1%} of its balance into cash a year, marks {cg_m:+.1%}; Blackstone {bx_c:.1%}, marks {bx_m:+.1%}')
print('Both balances are net of carry compensation. Blackstone\'s realized figure is total segment realized performance revenues less realized performance compensation.')
