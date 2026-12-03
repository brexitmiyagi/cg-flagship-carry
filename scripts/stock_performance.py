# How far Carlyle has fallen this year against the other listed alternative managers.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
for r in csv.DictReader(open(os.path.join(D, 'prices_2026_12_02.csv'))):
    if r['ticker'] in ('MDLN', 'SARO'): continue
    print(f'{r["ticker"]:<5} {float(r["close_2025_12_31"]):>8.2f} -> {float(r["close_2026_12_02"]):>8.2f}  {float(r["close_2026_12_02"])/float(r["close_2025_12_31"])-1:+.1%}')
