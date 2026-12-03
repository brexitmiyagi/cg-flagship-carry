# How much of Carlyle's net accrued carry is worth counting, from Carlyle's own history since 2021:
# how fast the balance turns into cash, and how much marks move it in between. Then the same for investments,
# from where LP stakes trade in the secondary market.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
rows = list(csv.DictReader(open(os.path.join(D, 'carry_balance_history.csv'))))
R, TAX = 0.1175, 0.18
print('1) Net accrued carry: cash out and marks each period ($m)')
real_sum = mark_sum = bal_years = 0.0
for a, b in zip(rows, rows[1:]):
    b0, b1, rz, yrs = float(a['net_accrued_performance_revenues_m']), float(b['net_accrued_performance_revenues_m']), float(b['realized_net_performance_revenues_in_period_m']), float(b['period_years'])
    mark = b1 - b0 + rz
    print(f'   {b["period_end"]}: opening {b0:7,.1f}  realized {rz:7,.1f} ({rz/b0/yrs:5.1%} a year)  marks {mark:+8,.1f} ({mark/b0/yrs:+6.1%} a year)  closing {b1:7,.1f}')
    if b['period_end'] >= '2022-12-31':   # 2021 was the exit boom; I use the 4.75 years since
        real_sum += rz; mark_sum += mark; bal_years += b0 * yrs
c, m = real_sum / bal_years, mark_sum / bal_years
print(f'   2022 to Q3 2026: {c:.1%} of the balance turned into cash each year, marks added {m:+.1%} a year')
def pv(c, m, r=R): return c / (1 + r - (1 - c) * (1 + m))      # cash c of the balance each year, the rest marked up m, discounted at r
base = pv(c, m)
print(f'\n2) Present value of a dollar of accrued carry at {R:.2%}: {base:.0%} before tax, {base*(1-TAX):.0%} after an {TAX:.0%} tax')
lo = pv(0.13, 0.0); hi = pv(0.20, 0.08)
print(f'   range: {lo:.0%} (13% a year to cash, no marks) to {hi:.0%} (20% to cash, marks +8%); after tax {lo*(1-TAX):.0%} to {hi*(1-TAX):.0%}')
print('   marks took 27% off the balance in 2023 and 17% in the first nine months of 2026, so the low end is not a stress case')
print('\n3) Investments: where LP stakes trade (data/secondary_pricing_2026.csv)')
for r in csv.DictReader(open(os.path.join(D, 'secondary_pricing_2026.csv'))): print(f'   {r["measure"]}: {r["value_pct_of_nav"]}% of NAV ({r["source"]})')
print('   Carlyle\'s investments include its own stakes in its funds and CLOs and the $743m Fortitude stake. 90% sits between the all-strategy')
print('   and buyout averages. Tail-end and non-US funds trade far lower, so 90% is the right order, not a floor.')
CARRY_FACTOR = base * (1 - TAX)
LOW_AT = lo * (1 - TAX)
HIGH_AT = hi * (1 - TAX)
