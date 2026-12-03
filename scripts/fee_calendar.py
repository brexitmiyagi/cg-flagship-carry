# Carlyle's fee calendar from the 10-Q fund table: when each significant carry fund started charging
# and when its fee basis steps down (contractual dates; a successor fund can trigger it earlier).
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
rows = list(csv.DictReader(open(os.path.join(D, 'fund_fee_dates_2026_09_30.csv'))))
yr = lambda s: int(s.split()[1])
print('Step-downs still ahead (after Sep 2026):')
for y in (2027, 2028, 2029, 2030, 2032):
    sel = [r for r in rows if yr(r['stepdown']) == y and not (y == 2026)]
    if sel: print(f'  {y}: ' + ', '.join(f'{r["fund"]} {r["stepdown"]} (${int(r["committed_m"]):,}m committed, {r["pct_invested"]}% invested)' for r in sel) + f' -> ${sum(int(r["committed_m"]) for r in sel):,}m')
print('Funds that started charging since 2024: ' + ', '.join(f'{r["fund"]} {r["fee_initiation"]} ${int(r["committed_m"]):,}m' for r in rows if yr(r['fee_initiation']) >= 2024))
c8 = next(r for r in rows if r['fund'] == 'CP VIII')
gap = int(c8['committed_m']) - int(c8['invested_m'])
print(f'CP VIII: if its fee basis moves from ${int(c8["committed_m"]):,}m of commitments to ${int(c8["invested_m"]):,}m invested, the base falls ${gap:,}m;'
      f' at the segment\'s blended 1.13% that is ${gap*0.0113:.0f}m a year, before any cut in the rate and before realized companies leave the base')
