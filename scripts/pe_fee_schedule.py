# Private equity fee stream, fund by fund, discounted. Replaces the single perpetuity multiple.
# Each significant Global Private Equity fund in the 10-Q fee table (corporate PE, real estate, natural resources)
# charges on commitments until its step-down, then on invested capital that runs off as companies are sold.
# Everything not in the table (smaller funds, co-invest, the rest of fee-earning AUM) is a residual held flat.
# Successors: CP IX at a scenario size, then each later CP fund changes by the scenario ratio. Other active series
# (CAP, CRP, NGP, CRSEF, CP Growth) are replaced at the same size every six years (my assumption).
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')

RATE = 0.0113                # blended PE fee rate: Q3 2026 fund management fees x4 / fee-earning AUM
MARGIN = 131.3 / 272.6       # PE segment FRE / fund management fees, Q3 2026 (10-Q segment note)
RUNOFF = 9.0                 # years for invested capital to run off after step-down (my assumption)
INV_AT_STEP = 0.90           # share of a future fund invested at its step-down (my assumption)
TAX, R = 0.18, 0.1175
T0, T_END = 2026.75, 2041.0  # valuation date and end of explicit schedule
ACTUAL_FEES = 272.6 * 4      # annualized Q3 2026 PE fund management fees, $m
SHARES = 353.914742
mon = {m: i for i, m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])}
t = lambda s: int(s.split()[1]) + mon[s.split()[0]] / 12

rows = [r for r in csv.DictReader(open(os.path.join(D, 'fund_fee_dates_2026_09_30.csv'))) if r['segment'] != 'Credit']
def basis(start, step, committed, invested, when):
    if when < start: return 0.0
    if when < step: return committed
    left = 1 - (when - step) / RUNOFF
    return max(0.0, invested * left)

EARLY_STEP = True        # CP VIII steps down when CP IX starts charging, not in Oct 2027 (removes the 2027 overlap)
ACTIVE = {'CP VIII': 'CP', 'CAP VI': 'CAP', 'CRP X': 'CRP', 'NGP XIII': 'NGP', 'CRSEF II': 'CRSEF', 'CP Growth': 'CPG'}
# Series with a fund still before its step-down get a successor every cycle. Funds already past step-down
# with no successor in the table (CGP II, CIEP II, CGIOF, CGFSP III) just run off.
def fund_list(cp9, cp_ratio_after, cp9_start=2027.5, cycle=6.0):
    fl = []
    for r in rows:
        step = t(r['stepdown'])
        # a successor's fee activation can bring the step-down forward; assume CP IX's start does that for CP VIII
        if r['fund'] == 'CP VIII' and cp9 and EARLY_STEP: step = min(step, cp9_start)
        fl.append((t(r['fee_initiation']), step, float(r['committed_m']), float(r['invested_m'])))
    for r in rows:
        if r['fund'] not in ACTIVE: continue
        size, start = float(r['committed_m']), t(r['stepdown'])
        if r['fund'] == 'CP VIII':
            if not cp9: continue
            size, start = cp9, cp9_start
            fl.append((start, start + cycle, size, size * INV_AT_STEP)); start += cycle; size *= cp_ratio_after
        while start < T_END:
            fl.append((start, start + cycle, size, size * INV_AT_STEP)); start += cycle
            if r['fund'] == 'CP VIII': size *= cp_ratio_after
    return fl

def schedule(cp9, cp10_ratio):
    fl = fund_list(cp9, cp10_ratio)
    modeled0 = sum(basis(a, b, c, d, T0) for a, b, c, d in fl if a <= T0) * RATE
    residual = ACTUAL_FEES - modeled0
    out = []; y = 2027
    while y < T_END:
        fees = sum(basis(a, b, c, d, y + 0.5) for a, b, c, d in fl) * RATE + residual
        out.append((y, fees, fees * MARGIN)); y += 1
    return modeled0, residual, out

def value(cp9, cp10_ratio):
    m0, res, out = schedule(cp9, cp10_ratio)
    g_term = (out[-1][2] / out[-5][2]) ** (1 / 4) - 1          # terminal growth = the schedule's own trend over its last four years
    pv = sum(f * (1 - TAX) / (1 + R) ** (y + 0.5 - T0) for y, _, f in out)
    last = out[-1][2] * (1 - TAX)
    tv = last * (1 + g_term) / (R - g_term) / (1 + R) ** (out[-1][0] + 0.5 - T0)
    return m0, res, out, pv, tv, g_term

if __name__ == '__main__':
    seg = {r['segment']: r for r in csv.DictReader(open(os.path.join(D, 'segment_fre.csv')))}
    pe_ttm = float(seg['Global Private Equity']['fre_9m_2026']) + float(seg['Global Private Equity']['fre_fy_2025']) - float(seg['Global Private Equity']['fre_9m_2025'])
    print(f'Calibration: {len(rows)} PE, real estate and natural resources funds in the fee table; rate {RATE:.2%}, FRE margin {MARGIN:.1%}, run-off {RUNOFF:.0f} years')
    scen = {'Bear: no CP IX': (0, 0), 'Base: CP IX 20% smaller than CP VIII, each later CP fund 20% smaller again': (14797 * 0.8, 0.8),
            'Bull: CP IX and later CP funds the size of CP VIII': (14797, 1.0)}
    res = {}
    for k, (c9, r10) in scen.items():
        m0, resid, out, pv, tv, g = value(c9, r10)
        v = (pv + tv) / SHARES; res[k] = v
        print(f'\n{k}')
        print(f'  table funds ${m0:,.0f}m of fees now, residual ${resid:,.0f}m held flat')
        print('  ' + '  '.join(f'{y}: fees ${f:,.0f}m FRE ${e:,.0f}m' for y, f, e in out if y in (2027, 2028, 2030, 2033, 2036, 2040)))
        print(f'  PV 2027-2040 ${pv:,.0f}m + terminal (growth {g:+.1%}) ${tv:,.0f}m = ${pv+tv:,.0f}m, ${v:.2f} a share, {(pv+tv)/(pe_ttm*(1-TAX)):.1f}x after-tax TTM PE FRE')
    import json; json.dump(res, open(os.path.join(HERE, '..', 'results', 'pe_fee_schedule.json'), 'w'), indent=1)
