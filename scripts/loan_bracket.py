# Bracketing the undisclosed Medline margin loan from what peers disclosed. Assumption, not a disclosure:
# the loan was about 20% of the stake's value when the pledge first appeared (Legence 21%, Primo 19-21%).
from math import log, sqrt, erf
N = lambda x: 0.5 * (1 + erf(x / sqrt(2)))
stake_before, stake_now, px_march, px_now, vol = 187083713, 176362328, 43.83, 41.19, 0.348
loan = 0.20 * stake_before * px_march / 1e6
print(f'assumed loan: 20% x {stake_before:,} shares x ${px_march} (6 Mar 2026) = ${loan:,.0f}m')
for ltv in (0.40, 0.50):
    p = loan * 1e6 / (ltv * stake_now); z = (log(p / px_now) + 0.5 * vol * vol) / vol
    print(f'loan-to-value of {ltv:.0%} reached at Medline ${p:.2f} ({p/px_now-1:+.0%} from ${px_now}); one-year option-implied probability {N(z):.1%}')
