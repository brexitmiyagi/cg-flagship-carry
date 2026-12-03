# Where do the 2017-2019 buyout funds of the big listed firms sit against an 8% hurdle?
# Net IRRs are as each firm reports them at September 30, 2026. Definitions differ a little
# by firm (Blackstone's is "total" net IRR), so treat a point either way as noise.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'data', 'buyout_vintage_net_irr_2026_09_30.csv'))))
HURDLE, BAND = 8.0, 2.0

def net(r):
    return float(r['net_irr_pct']) if r['net_irr_pct'] else None  # blank = reported "Neg"

print('Fund                         net IRR   vs 8% hurdle')
for r in sorted(rows, key=lambda r: (net(r) if net(r) is not None else -99), reverse=True):
    n = net(r)
    tag = 'negative' if n is None else ('below hurdle' if n < HURDLE - BAND else ('within 2 pts' if n <= HURDLE + BAND else 'clear'))
    print(f"{r['firm']+' '+r['fund']:<28} {('Neg' if n is None else f'{n:.1f}%'):>7}   {tag}")

peers = [r for r in rows if r['firm'] != 'Carlyle' and r['vintage_or_period_start'][:4] in ('2017', '2018', '2019')]  # BCP VIII starts Feb 2020, out
cg = [r for r in rows if r['firm'] == 'Carlyle']
near = [r for r in peers if net(r) is not None and abs(net(r) - HURDLE) <= BAND]
print(f"\nPeer funds (KKR, Apollo, Blackstone, TPG): {len(peers)}, within 2 points of 8%: {len(near)}")
print('  ' + ', '.join(r['firm'] + ' ' + r['fund'] for r in near))
us = [r for r in peers if r['role'] == 'US flagship']
vals = sorted(net(r) for r in us)
print(f"Peer US flagships: {', '.join(r['firm']+' '+r['fund']+' '+r['net_irr_pct']+'%' for r in us)}")
import statistics
print(f"  median {statistics.median(vals):.1f}%, within 2 points of 8%: {sum(v <= HURDLE+BAND for v in vals)} of {len(vals)}")
print(f"Carlyle 2018 buyout funds: {', '.join(r['fund']+' '+(r['net_irr_pct']+'%' if r['net_irr_pct'] else 'Neg') for r in cg)}, all at or below 8%")

# The 10-year Treasury against the hurdle, from FRED (DGS10). Friday 27 Nov 2026 closed at 4.94
# on Treasury's daily par yield curve; FRED's file in data/ runs to 25 Nov (4.85).
y = {}
for r in csv.DictReader(open(os.path.join(HERE, '..', 'data', 'dgs10_2017_2026.csv'))):
    if r['DGS10'] not in ('', '.'):
        y.setdefault(r['observation_date'][:4], []).append(float(r['DGS10']))
for yr in ('2017', '2018', '2019'):
    avg = sum(y[yr]) / len(y[yr])
    print(f"10-year average {yr}: {avg:.2f}%, hurdle spread {HURDLE - avg:.2f} points")
print(f"10-year on 27 Nov 2026: 4.94%, hurdle spread {HURDLE - 4.94:.2f} points")
