# The first thing readers will do is divide the price by 2027 DE. This splits my 2027 DE into
# fees and realized carry, and shows what the price pays for each.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')

PRICE, DIV = 41.00, 1.40                 # 2 Dec 2026 close, annual dividend
MY_DE, SA_DE, NQ_DE = 4.34, 4.84, 5.04   # 2027 DE a share: quarterly_model.py base case, Seeking Alpha, Nasdaq
FRE27, CARRY27 = 1274.3, 400.0           # my 2027 FRE and realized net carry ($m), quarterly_model.py
DE_PRETAX27 = 427.1 + 428.0 + 444.7 + 438.5   # 2027 quarterly DE before tax, quarterly_model.py base case
SOTP_VALUE, SOTP_PS = 13317.0, 37.63     # sotp_build.py
CARRY_V, INVEST_V, NET_DEBT = 1196.0, 3013.0, -1433.0   # sotp_build.py parts ($m)
BALANCE = 2135.8                          # net accrued performance revenues, 30 Sep 2026 ($m)

sh = SOTP_VALUE / SOTP_PS
fee_ps = MY_DE * FRE27 / DE_PRETAX27
carry_ps = MY_DE * CARRY27 / DE_PRETAX27
other_ps = MY_DE - fee_ps - carry_ps
print(f'P/DE 2027: {PRICE/MY_DE:.1f}x on mine, {PRICE/SA_DE:.1f}x Seeking Alpha, {PRICE/NQ_DE:.1f}x Nasdaq; dividend yield {DIV/PRICE:.1%}')
print(f'my 2027 DE ${MY_DE:.2f} = fees ${fee_ps:.2f} + realized carry ${carry_ps:.2f} + principal and interest ${other_ps:.2f}')
pay = carry_ps * PRICE / MY_DE
print(f'at {PRICE/MY_DE:.1f}x, the carry dollar is priced at ${pay:.2f} a share; the whole accrued balance is ${BALANCE/sh:.2f} a share before tax, '
      f'{pay/(BALANCE/sh):.2f}x it, and I value it at ${CARRY_V/sh:.2f}')
non_fee = (CARRY_V + INVEST_V + NET_DEBT) / sh
print(f'carry, investments and net debt: ${non_fee:.2f} a share; the price leaves ${PRICE-non_fee:.2f} for fees, {(PRICE-non_fee)/fee_ps:.1f}x my 2027 fee DE')

b = {r['item']: float(r['value']) for r in csv.DictReader(open(os.path.join(D, 'buyback_2026_09_30.csv')))}
chg = b['shares_out_2026_09_30_m'] / b['shares_out_2025_12_31_m'] - 1
print(f"\nbuyback 9M 2026: ${b['repurchased_9m_usd_m']:.0f}m, {b['shares_repurchased_9m_m']}m shares; {b['net_shares_issued_for_awards_9m_m']}m issued for awards; "
      f"share count {chg:+.1%}; Q2 ${b['repurchased_q2_usd_m']:.0f}m, Q3 ${b['repurchased_q3_usd_m']:.0f}m; "
      f"${b['authorization_remaining_2026_09_30_usd_m']:.0f}m left, {b['authorization_remaining_2026_09_30_usd_m']/(PRICE*b['shares_out_2026_09_30_m']):.1%} of market value")

h = list(csv.DictReader(open(os.path.join(D, 'carry_balance_history.csv'))))
print(f"\nnet accrued carry: ${float(h[-2]['net_accrued_performance_revenues_m']):,.0f}m at end 2025, ${float(h[-1]['net_accrued_performance_revenues_m']):,.0f}m at 30 Sep 2026")
