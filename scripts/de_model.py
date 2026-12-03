# Quarterly distributable earnings model, Q4 2026 to Q4 2027, against consensus.
# Inputs I chose are marked. FRE for 2026 follows management's "mid-single digits" full-year guidance.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
seg = {r['segment']: r for r in csv.DictReader(open(os.path.join(D, 'segment_fre.csv')))}
fy25 = sum(float(r['fre_fy_2025']) for r in seg.values()); ytd = sum(float(r['fre_9m_2026']) for r in seg.values())
fy26 = fy25 * 1.04                                   # midpoint of "mid-single digits", 1-2 points either side
q4_fre = fy26 - ytd
print(f'FRE: FY2025 ${fy25:,.1f}m; 9M 2026 ${ytd:,.1f}m; FY2026 at +4% ${fy26:,.1f}m -> Q4 ${q4_fre:,.1f}m')
ttm = {k: float(v['fre_9m_2026']) + float(v['fre_fy_2025']) - float(v['fre_9m_2025']) for k, v in seg.items()}
fre27 = {'Global Private Equity': ttm['Global Private Equity'] * 0.97 + 42,   # -3% organic, + half a year of CP IX (my assumption)
         'Global Credit': ttm['Global Credit'] * 1.08,                          # YTD growth +8%
         'Carlyle AlpInvest': ttm['Carlyle AlpInvest'] * 1.08}                  # run-rate fees +16% YTD ex catch-up, FRE flat; I use +8%
tot27 = sum(fre27.values())
print('FRE 2027 by segment: ' + ', '.join(f'{k} ${v:,.0f}m (TTM ${ttm[k]:,.0f}m)' for k, v in fre27.items()) + f'; total ${tot27:,.0f}m')
q27 = [tot27 * w for w in (0.242, 0.246, 0.252, 0.260)]
quarters = [('Q4 2026', q4_fre, 120, 0.16)] + [(f'Q{i+1} 2027', q27[i], 100, 0.16 if i == 3 else 0.12) for i in range(4)]
shares = 353.9; out = []
for q, fre, rnpr, tax in quarters:
    shares -= 1.5
    pre = fre + rnpr + 40 - 24                      # + realized net performance revenues + realized principal income - net interest
    eps = pre * (1 - tax) / shares; out.append((q, fre, rnpr, pre, eps))
    print(f'{q}: FRE {fre:6.0f} + net realized carry {rnpr:4.0f} + principal 40 - interest 24 = {pre:6.0f}; tax {tax:.0%}; {shares:.1f}m shares; DE/share ${eps:.2f}')
fy27 = sum(o[4] for o in out[1:])
cons = list(csv.DictReader(open(os.path.join(D, 'consensus_2026_11_30.csv'))))
print(f'FY2027 DE/share ${fy27:.2f} vs consensus ' + ', '.join(f'${c["eps_consensus"]} ({c["source"].split()[0]})' for c in cons if c['ticker'] == 'CG' and c['period'] == 'FY 2027'))
print('Q4 2026 consensus: ' + ', '.join(f'${c["eps_consensus"]} ({c["source"].split()[0]}, {c["n"]} analysts)' for c in cons if c['ticker'] == 'CG' and c['period'] == 'Q4 2026'))
print(f'FRE alone in Q4 at a 16% tax rate: ${q4_fre*0.84/352.4:.2f} a share')
