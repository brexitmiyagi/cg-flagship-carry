# Quarterly distributable earnings model, Q4 2026 to Q4 2028, three CP IX scenarios.
# Every driver is in the INPUTS block. The same model is written to cg_quarterly_model.xlsx with live formulas.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data'); R = os.path.join(HERE, '..', 'results')
seg = {r['segment']: r for r in csv.DictReader(open(os.path.join(D, 'segment_fre.csv')))}

# ---- INPUTS ----
Q4_26_FRE = sum(float(r['fre_fy_2025']) for r in seg.values()) * 1.04 - sum(float(r['fre_9m_2026']) for r in seg.values())  # guidance midpoint, +4% for 2026
TTMQ = {k: (float(v['fre_9m_2026']) + float(v['fre_fy_2025']) - float(v['fre_9m_2025'])) / 4 for k, v in seg.items()}  # trailing-12-month segment FRE a quarter, the run-rate base for 2027-28
G = {'Global Private Equity': -0.03, 'Global Credit': 0.01, 'Carlyle AlpInvest': 0.10}   # organic FRE growth a year, same as the valuation base case
FEE_RATE, MARGIN = 0.0113, 0.47        # PE blended fee rate (Q3 fees / fee-earning AUM) and firm FRE margin (CFO, Q3 call)
CP9_START = 3                          # CP IX fees start in quarter index 3 = Q3 2027 (my assumption)
CP8_STEP_Q, CP8_STEP_FRE = 4, 29.0 / 4 # CP VIII basis step-down from Q4 2027, $29m a year (fee_calendar.py), all of it lost from FRE
CARRY = [120] + [100] * 8              # realized net performance revenues a quarter (Q4 2026 then 2027-28)
PRINCIPAL, INTEREST = 40.0, 24.0
TAX_Q4, TAX_OTHER = 0.16, 0.12
SHARES0, BUYBACK_Q = 353.9, 1.5        # dividend shares at Q3 2026, net reduction a quarter
SCEN = {'No CP IX': 0, 'CP IX 20% smaller (11.8bn)': 14797 * 0.8, 'CP IX = CP VIII (14.8bn)': 14797}
QUARTERS = ['Q4 2026'] + [f'Q{q} {y}' for y in (2027, 2028) for q in (1, 2, 3, 4)]

def run(cp9_size):
    rows = []; shares = SHARES0
    for i, q in enumerate(QUARTERS):
        if i == 0:   # Q4 2026: guidance-implied total, split by trailing segment mix
            seg_fre = {k: Q4_26_FRE * TTMQ[k] / sum(TTMQ.values()) for k in TTMQ}
        else:        # 2027-28: trailing run-rate grown at each segment's rate
            seg_fre = {k: TTMQ[k] * (1 + G[k]) ** (i / 4) for k in TTMQ}
        cp9 = cp9_size * FEE_RATE * MARGIN / 4 if i >= CP9_START else 0.0
        step = -CP8_STEP_FRE if i >= CP8_STEP_Q else 0.0
        fre = sum(seg_fre.values()) + cp9 + step
        pre = fre + CARRY[i] + PRINCIPAL - INTEREST
        tax = TAX_Q4 if q.startswith('Q4') else TAX_OTHER
        shares -= BUYBACK_Q
        rows.append(dict(q=q, pe=seg_fre['Global Private Equity'] + cp9 + step, credit=seg_fre['Global Credit'], alp=seg_fre['Carlyle AlpInvest'], cp9=cp9, fre=fre, pre=pre, eps=pre * (1 - tax) / shares))
    return rows

if __name__ == '__main__':
    cons = {(c['period'], c['source'].split()[0]): c['eps_consensus'] for c in csv.DictReader(open(os.path.join(D, 'consensus_2026_12_02.csv'))) if c['ticker'] == 'CG'}
    for name, size in SCEN.items():
        rows = run(size)
        print(f'\n{name}')
        for r in rows:
            print(f"  {r['q']}: PE {r['pe']:6.1f}  Credit {r['credit']:6.1f}  AlpInvest {r['alp']:6.1f}  FRE {r['fre']:6.1f}  DE pre-tax {r['pre']:6.1f}  DE/share ${r['eps']:.2f}")
        for y in ('2027', '2028'):
            yr = [r for r in rows if r['q'].endswith(y)]
            print(f"  FY{y}: FRE ${sum(r['fre'] for r in yr):,.0f}m (PE ${sum(r['pe'] for r in yr):,.0f}m), DE/share ${sum(r['eps'] for r in yr):.2f}")
    print('\nConsensus: Q4 2026 ' + ', '.join(f'${v} ({s})' for (p, s), v in cons.items() if p == 'Q4 2026') + '; FY2027 ' + ', '.join(f'${v} ({s})' for (p, s), v in cons.items() if p == 'FY 2027') + '; FY2028 ' + ', '.join(f'${v} ({s})' for (p, s), v in cons.items() if p == 'FY 2028'))
    print('Management end-2028 targets (8-K 26 Feb 2026): FRE $1.9bn+, DE $6.00+ a share')
