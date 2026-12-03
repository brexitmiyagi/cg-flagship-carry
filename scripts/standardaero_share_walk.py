# The StandardAero share count, walked from the January prospectus to the 13F.
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
q = {r['quarter_end']: r for r in csv.DictReader(open(os.path.join(D, 'cp_vii_quarterly.csv')))}
sales = list(csv.DictReader(open(os.path.join(D, 'cp_vii_listed_sales_2026.csv'))))
f13 = list(csv.DictReader(open(os.path.join(D, 'carlyle_13f_top2.csv'))))

print('1) StandardAero: prospectus to 13F')
before, after_jan = 152673891, 104427303
feb = int(sales[1]['shares'])
print(f'   {before:,} before January, {after_jan:,} after it ({before-after_jan:,} sold), less {feb:,} in February = {after_jan-feb:,}')
print(f'   Carlyle 13F at 30 Sep: {int(float(f13[1]["shares_2026_09_30"])):,}')

