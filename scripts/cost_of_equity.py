# Where the cost of equity comes from: CAPM with the 10-year Treasury, Damodaran's implied equity risk premium,
# and Carlyle's beta. I use the 24-month beta adjusted toward 1 (Blume: 0.67 x raw + 0.33).
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
v = {r['item']: float(r['value']) for r in csv.DictReader(open(os.path.join(D, 'cost_of_equity.csv')))}
rf, erp = v['us_10y_treasury_2026_12_01'], v['implied_erp_2026_12_01']
print(f'risk-free {rf:.2%}, implied ERP {erp:.2%}')
for lab, b in (('24-month beta, adjusted (used)', 0.67 * v['cg_beta_24m'] + 0.33), ('24-month beta, raw', v['cg_beta_24m']),
               ('60-month beta, adjusted', 0.67 * v['cg_beta_60m'] + 0.33), ('60-month beta, raw', v['cg_beta_60m'])):
    print(f'   {lab:<32} beta {b:.2f} -> cost of equity {rf + b * erp:.2%}')
print('The model uses 11.75%. The earlier 11% was below every version of this calculation.')
d = v['us_10y_treasury_2026_12_02'] - v['us_10y_treasury_2025_12_31']
print(f'10-year Treasury: {v["us_10y_treasury_2025_12_31"]:.2%} at end-2025 -> {v["us_10y_treasury_2026_12_02"]:.2%} on 2 Dec 2026, +{d*100:.2f} points')
