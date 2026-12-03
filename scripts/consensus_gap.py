# What Q4 2026 consensus implies, against management's FRE guidance.
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
seg = list(csv.DictReader(open(os.path.join(D, 'segment_fre.csv'))))
fy25 = sum(float(r['fre_fy_2025']) for r in seg); ytd = sum(float(r['fre_9m_2026']) for r in seg)
lo, hi = fy25 * 1.02 - ytd, fy25 * 1.06 - ytd
print(f'Q4 FRE implied by "mid-single digits, 1% or 2% either side" (2% to 6%): ${lo:.0f}m to ${hi:.0f}m')
sh = 352.4
for cons in (0.55, 0.58):
    for tax in (0.16, 0.25):
        pre = cons * sh / (1 - tax)
        print(f'consensus ${cons} at a {tax:.0%} tax rate = ${pre:.0f}m pre-tax DE; with zero realized carry and principal income and $24m net interest, that is FRE of ${pre+24:.0f}m')
print('SA actuals vs Carlyle DE per share: Q4 2025 1.01/1.01, Q1 2026 0.89/0.89, Q2 1.07/1.07, Q3 1.12/1.12 (same definition)')
print('FY2026 consensus 3.63 = 9M actual 3.08 + Q4 0.55; FY2026 consensus rose 3.49% in the month after Q3, so pre-Q3 FY was about 3.51 and implied Q4 about 0.58 (1.96 H1 + 0.97 Q3 estimate)')
print(f'Carlyle\'s accrued giveback, its own share, $68.5m = ${68.5/sh:.2f} a share if realized in full')

# consensus revenue against consensus EPS: segment revenue and DE, five quarters
q = [(782.5, 368.4), (1091.8, 436.4), (750.9, 327.0), (1112.2, 472.3), (994.5, 432.5)]
import statistics as st
xs = [a for a, _ in q]; mx, my = st.mean(xs), st.mean([c for _, c in q])
b = sum((a - mx) * (c - my) for a, c in q) / sum((a - mx) ** 2 for a in xs); a0 = my - b * mx
de = a0 + b * 853.99
print(f'DE vs segment revenue, Q3 2025 to Q3 2026: DE = {a0:.0f} + {b:.3f} x revenue; at the $854.0m Q4 revenue consensus, DE ${de:.0f}m = ${de*0.84/352.4:.2f} a share at 16% tax')
print(f'at the lowest DE margin of those quarters ({min(c/a for a,c in q):.1%}), DE ${min(c/a for a,c in q)*853.99:.0f}m = ${min(c/a for a,c in q)*853.99*0.84/352.4:.2f}')
print('so the revenue consensus implies about $0.80 to $0.90, and the EPS consensus of $0.55-0.58 does not follow from it')
