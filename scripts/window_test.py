# How much new net carry Carlyle generated a year, for every window of its own history since 2021,
# and how much the average moves when one year is dropped. The point: the history can't settle
# whether $41 overpays for future carry, so the piece states the break-even instead.
import os, csv, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
sys.path.insert(0, HERE)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import future_carry_and_stock_pay as fc

rows = list(csv.DictReader(open(os.path.join(D, 'carry_balance_history.csv'))))
gen = []
for a, b in zip(rows, rows[1:]):
    v = float(b['net_accrued_performance_revenues_m']) - float(a['net_accrued_performance_revenues_m']) + float(b['realized_net_performance_revenues_in_period_m'])
    gen.append((b['period_end'][:4] if b['period_end'][5:7] == '12' else '9M' + b['period_end'][:4], v, float(b['period_years'])))
t10 = {r['year']: float(r['dgs10_avg_pct']) for r in csv.DictReader(open(os.path.join(D, 'dgs10_annual_avg.csv')))}

def val(a): return (fc.base_ex + a * fc.mult) / fc.sh
print(f'break-even for the SELL: ${fc.a_sell:,.0f}m a year; $41 implies ${fc.A:,.0f}m a year\n')
print('every window of consecutive periods ($m a year of new net carry, value a share, SELL holds or not)')
res = []
for i in range(len(gen)):
    for j in range(i, len(gen)):
        w = gen[i:j + 1]
        a = sum(v for _, v, _ in w) / sum(y for *_, y in w)
        res.append((w[0][0], w[-1][0], a))
        print(f'   {w[0][0]:>6} to {w[-1][0]:<6}  {a:+8,.0f}   ${val(a):6.2f}   {"SELL holds" if a <= fc.a_sell else "SELL breaks"}')
multi = [a for s, e, a in res if s != e]
print(f'\nmulti-period windows: {len(multi)}, from ${min(multi):+,.0f}m to ${max(multi):+,.0f}m a year; SELL breaks in {sum(a > fc.a_sell for a in multi)} of them')
since22 = [r for r in res if r[0] >= '2022' or r[0].startswith('9M')]
m22 = [a for s, e, a in since22 if s != e]
print(f'starting 2022 or later: {len(m22)} windows, ${min(m22):+,.0f}m to ${max(m22):+,.0f}m; SELL breaks in {sum(a > fc.a_sell for a in m22)}')

print('\n2023 onward (10-year averaged ' + ', '.join(f'{t10[y]:.2f}% in {y}' for y in ('2024', '2025')) + '):')
w = [g for g in gen if g[0] >= '2023' or g[0].startswith('9M')]
a23 = sum(v for _, v, _ in w) / sum(y for *_, y in w)
print(f'   ${a23:+,.0f}m a year, value ${val(a23):.2f}')

print('\ndrop one period from 2022 to Q3 2026:')
base_w = [g for g in gen if g[0] >= '2022' or g[0].startswith('9M')]
for k in range(len(base_w)):
    w = base_w[:k] + base_w[k + 1:]
    a = sum(v for _, v, _ in w) / sum(y for *_, y in w)
    print(f'   without {base_w[k][0]:<6} ${a:+8,.0f}m a year  value ${val(a):6.2f}')
