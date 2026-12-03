# Independent check of CP VII from its investors' own reports.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
for r in csv.DictReader(open(os.path.join(D, 'lp_reports_cp_vii.csv'))):
    s = f'{r["lp"]}, {r["as_of"]}, {r["fund"]}: net IRR {r["net_irr_pct"]}%, TVPI {r["tvpi"]}x'
    if r['paid_in']:
        pi, di, nav = float(r['paid_in']), float(r['distributed']), float(r['nav'])
        s += f', DPI {di/pi:.2f}x, paid-in {pi/float(r["commitment"]):.0%} of commitment'
        if r['fund'] == 'Carlyle Partners VII':
            k = float(r['commitment']) / 18510e6
            s += f'; scaled to the $18.5bn fund: paid-in ${pi/k/1e9:.1f}bn, distributed ${di/k/1e9:.1f}bn, net NAV ${nav/k/1e9:.1f}bn (Carlyle gross remaining value at 31 Mar 2026: $16.9bn)'
    print(s)
print('Carlyle reports CP VII net IRR 8% at both dates.')
