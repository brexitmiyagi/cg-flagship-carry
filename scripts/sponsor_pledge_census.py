# Private equity sponsors borrowing against stakes in companies they took public (or merged public),
# from prospectuses, proxies, 8-Ks and 13Ds since 2025. Loans first, the pledged stock second.
# Minority stakes in companies that were already public (KKR in Henry Schein, Warburg in OceanFirst)
# are listed in data/excluded_not_post_ipo.csv and left out.
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
rows = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
cen = rows('sponsor_pledge_census.csv')
px = {(r['ticker'], r['date']): float(r['close']) for r in rows('census_prices.csv')}
DAY = '2026-11-27'
ltv = lambda loan_m, sh, p: loan_m * 1e6 / (sh * p)

print('1) Loans the filings put a size on, and loan-to-value when disclosed')
print(f'   Legence (Blackstone): $650m on 75,703,702 shares and units at $40.77 on 21 Nov 2025 = {ltv(650,75703702,40.77):.0%}')
print(f'   Primo (One Rock): $350m on 58,000,000 at $28.59 (Nov 2024) = {ltv(350,58e6,28.59):.0%}; $850m on 124,000,000 at $35.49 (31 Mar 2025) = {ltv(850,124e6,35.49):.0%}')
print(f'   Bumble (Blackstone): $209.0m on 54,077,384 shares and exchangeable units at $6.07 (14 Aug 2025) = {ltv(209.0,54077384,6.07):.0%}, units counted at the share price')
print('   GMR (KKR, Ares, HPS): about $500m at the IPO, collateral 60.6% of the company including warrants (no LTV)')
print(f'   peak disclosed borrowing across the four: ${650+850+500+209.0:,.0f}m')

print(f'\n2) Pledged stock behind the loans, at the {DAY} close')
tot = 0
for r in cen:
    sh = int(r['pledged_shares'] or 0)
    if not sh or r['ticker'] == 'GMRS':
        continue
    v = sh * px[(r['ticker'], DAY)] / 1e6; tot += v
    print(f'   {r["issuer"]:<14} {r["holder"]:<32} {sh:>12,}  ${v:>7,.0f}m  loan {("$"+r["loan_usd_m"]+"m") if r["loan_usd_m"] else "not disclosed"}')
med = sum(int(r['pledged_shares']) for r in cen if r['ticker'] == 'MDLN') * px[('MDLN', DAY)] / 1e6
car = 176362328 * px[('MDLN', DAY)] / 1e6
print(f'   total ${tot:,.0f}m; Medline ${med:,.0f}m ({med/tot:.0%}) with no loan size disclosed; Carlyle\'s Medline ${car:,.0f}m')

print('\n3) Stress')
print(f'   Primo: $35.49 (31 Mar 2025) to $15.47 (8 Dec 2025) {15.47/35.49-1:+.0%}; $850m on 124m at $15.47 = {ltv(850,124e6,15.47):.0%} if the balance was unchanged')
print(f'   Legence: $102.27 high to ${px[("LGN",DAY)]} {px[("LGN",DAY)]/102.27-1:+.0%}; $650m on the Nov 2025 collateral = {ltv(650,75703702,px[("LGN",DAY)]):.0%} if unchanged')
for r in rows('bumble_margin_loan_path.csv'):
    p = px.get(('BMBL', r['as_of'])); l = float(r['loan_usd']); s = int(r['pledged_shares_and_units'])
    print(f'   Bumble {r["as_of"]}  loan ${l/1e6:6.1f}m  pledged {s:>11,}' + (f'  price ${p:.2f}  LTV {l/(s*p):.0%}' if p else ''))

print('\n4) Final prospectuses (424B4) that mention a margin loan, any context (includes lock-up carve-outs)')
for r in rows('prospectus_margin_loan_counts.csv'):
    a, b = int(r['424b4_mentioning_margin_loan']), int(r['424b4_total_proxy'])
    print(f'   {r["year"]}: {a:>3} of {b:>5}  {a/b:.1%}')
