# What Carlyle's end-2028 targets ($1.9bn+ FRE, $200bn+ inflows 2026-28, $6.00+ DE per share) need from here.
fre25, fre26 = 1236.2, 1236.2 * 1.04
need = (1900 / fre26) ** 0.5 - 1
print(f'FRE: 2025 ${fre25:,.0f}m, 2026 at +4% ${fre26:,.0f}m; $1.9bn in 2028 needs {need:.1%} a year in 2027 and 2028 (2027 about ${fre26*(1+need):,.0f}m); my 2027 is $1,323m')
print('Inflows: about $60bn expected for 2026 (CFO), so 2027-28 need about $140bn, $70bn a year')
de26 = 3.08 + 1.12
print(f'DE per share: my 2026 ${de26:.2f}; $6.00 in 2028 needs {(6/de26)**0.5-1:.1%} a year; consensus 2028 $5.68 (Seeking Alpha), {5.68/6-1:+.1%} vs target')
print('Quarterly FRE run-rate needed by Q4 2028: about $475m (1,900/4); Q3 2026 was $292.6m')
