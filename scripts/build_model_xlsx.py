# Writes the quarterly model to results/cg_quarterly_model.xlsx with live formulas.
# Inputs sheet (blue = hardcoded input), one sheet per CP IX scenario. Mirrors quarterly_model.py.
import os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import quarterly_model as qm
BLUE, BOLD, ARIAL = Font(name='Arial', color='0000FF'), Font(name='Arial', bold=True), Font(name='Arial')
YEL = PatternFill('solid', fgColor='FFFF00')
wb = Workbook(); inp = wb.active; inp.title = 'Inputs'
items = [
    ('Q4 2026 FRE, guidance midpoint ($m)', qm.Q4_26_FRE, 'FY2025 FRE x 1.04 less 9M 2026 FRE, Carlyle 10-K and Q3 10-Q'),
    ('PE FRE run-rate a quarter ($m)', qm.TTMQ['Global Private Equity'], 'trailing 12 months / 4, segment note'),
    ('Credit FRE run-rate a quarter ($m)', qm.TTMQ['Global Credit'], 'same'),
    ('AlpInvest FRE run-rate a quarter ($m)', qm.TTMQ['Carlyle AlpInvest'], 'same'),
    ('PE organic growth a year', qm.G['Global Private Equity'], 'my assumption'),
    ('Credit growth a year', qm.G['Global Credit'], 'same as the valuation base case: management fees flat after catch-up (fee_quality.py)'),
    ('AlpInvest growth a year', qm.G['Carlyle AlpInvest'], 'between the 6.6% exit run-rate and 13.9% nine-month fee growth ex catch-up (fee_quality.py)'),
    ('PE fee rate', qm.FEE_RATE, 'Q3 2026 PE fees / fee-earning AUM'),
    ('FRE margin', qm.MARGIN, 'CFO, Q3 2026 call'),
    ('CP VIII step-down, FRE lost a quarter from Q4 2027 ($m)', qm.CP8_STEP_FRE, 'fee_calendar.py, $29m a year'),
    ('Realized net performance revenues, Q4 2026 ($m)', qm.CARRY[0], 'my assumption'),
    ('Realized net performance revenues a quarter, 2027-28 ($m)', qm.CARRY[1], 'my assumption'),
    ('Realized principal investment income a quarter ($m)', qm.PRINCIPAL, 'my assumption, 5-quarter range 22.6 to 64.1'),
    ('Net interest a quarter ($m)', qm.INTEREST, 'Q3 2026 earnings presentation'),
    ('Tax rate, Q4', qm.TAX_Q4, 'my assumption'),
    ('Tax rate, Q1-Q3', qm.TAX_OTHER, 'my assumption'),
    ('Dividend shares at Q3 2026 (m)', qm.SHARES0, 'Q3 2026 earnings presentation'),
    ('Net share reduction a quarter (m)', qm.BUYBACK_Q, 'my assumption'),
]
inp['A1'], inp['B1'], inp['C1'] = 'Input', 'Value', 'Source'
for c in ('A1', 'B1', 'C1'): inp[c].font = BOLD
ref = {}
for i, (k, v, s) in enumerate(items, start=2):
    inp[f'A{i}'], inp[f'B{i}'], inp[f'C{i}'] = k, v, s
    inp[f'A{i}'].font = ARIAL; inp[f'C{i}'].font = ARIAL; inp[f'B{i}'].font = BLUE
    inp[f'B{i}'].number_format = '0.0%' if abs(v) < 1 else '#,##0.0'
    ref[k] = f"Inputs!$B${i}"
inp.column_dimensions['A'].width = 52; inp.column_dimensions['C'].width = 55
r = len(items) + 3
inp[f'A{r}'] = 'Edit the blue cells. Each scenario sheet holds the CP IX size in cell B1 (yellow).'; inp[f'A{r}'].font = ARIAL
R = lambda k: ref[k]
for name, size in qm.SCEN.items():
    ws = wb.create_sheet(name[:28].replace('(', '').replace(')', ''))
    ws['A1'], ws['B1'] = 'CP IX committed ($m)', size; ws['B1'].font = BLUE; ws['B1'].fill = YEL; ws['A1'].font = BOLD
    ws['A2'], ws['B2'] = 'CP IX fees start (quarter no.)', qm.CP9_START; ws['B2'].font = BLUE
    hdr = ['Quarter', 'No.', 'PE organic', 'CP IX FRE', 'CP VIII step-down', 'PE FRE', 'Credit FRE', 'AlpInvest FRE', 'Total FRE', 'Realized carry', 'Principal', 'Net interest', 'DE pre-tax', 'Tax rate', 'Shares (m)', 'DE / share']
    for j, h in enumerate(hdr): c = ws.cell(row=4, column=j + 1, value=h); c.font = BOLD
    for i, q in enumerate(qm.QUARTERS):
        row = 5 + i
        ws[f'A{row}'], ws[f'B{row}'] = q, i
        tot_ttm = f"({R('PE FRE run-rate a quarter ($m)')}+{R('Credit FRE run-rate a quarter ($m)')}+{R('AlpInvest FRE run-rate a quarter ($m)')})"
        def segf(key, gkey):
            return (f"=IF(B{row}=0,{R('Q4 2026 FRE, guidance midpoint ($m)')}*{R(key)}/{tot_ttm},"
                    f"{R(key)}*(1+{R(gkey)})^(B{row}/4))")
        ws[f'C{row}'] = segf('PE FRE run-rate a quarter ($m)', 'PE organic growth a year')
        ws[f'D{row}'] = f"=IF(B{row}>=$B$2,$B$1*{R('PE fee rate')}*{R('FRE margin')}/4,0)"
        ws[f'E{row}'] = f"=IF(B{row}>=4,-{R('CP VIII step-down, FRE lost a quarter from Q4 2027 ($m)')},0)"
        ws[f'F{row}'] = f"=C{row}+D{row}+E{row}"
        ws[f'G{row}'] = segf('Credit FRE run-rate a quarter ($m)', 'Credit growth a year')
        ws[f'H{row}'] = segf('AlpInvest FRE run-rate a quarter ($m)', 'AlpInvest growth a year')
        ws[f'I{row}'] = f"=F{row}+G{row}+H{row}"
        ws[f'J{row}'] = f"=IF(B{row}=0,{R('Realized net performance revenues, Q4 2026 ($m)')},{R('Realized net performance revenues a quarter, 2027-28 ($m)')})"
        ws[f'K{row}'] = f"={R('Realized principal investment income a quarter ($m)')}"
        ws[f'L{row}'] = f"=-{R('Net interest a quarter ($m)')}"
        ws[f'M{row}'] = f"=I{row}+J{row}+K{row}+L{row}"
        ws[f'N{row}'] = f"=IF(LEFT(A{row},2)=\"Q4\",{R('Tax rate, Q4')},{R('Tax rate, Q1-Q3')})"
        ws[f'O{row}'] = f"={R('Dividend shares at Q3 2026 (m)')}-{R('Net share reduction a quarter (m)')}*(B{row}+1)"
        ws[f'P{row}'] = f"=M{row}*(1-N{row})/O{row}"
        for col in 'CDEFGHIJKLM': ws[f'{col}{row}'].number_format = '#,##0.0;(#,##0.0);-'
        ws[f'N{row}'].number_format = '0.0%'; ws[f'O{row}'].number_format = '#,##0.0'; ws[f'P{row}'].number_format = '$0.00'
    last = 5 + len(qm.QUARTERS)
    for k, (y, a, b) in enumerate((('FY2027', 6, 9), ('FY2028', 10, 13))):
        row = last + 1 + k
        ws[f'A{row}'] = y; ws[f'A{row}'].font = BOLD
        for col in 'FI': ws[f'{col}{row}'] = f'=SUM({col}{a}:{col}{b})'; ws[f'{col}{row}'].number_format = '#,##0'
        ws[f'P{row}'] = f'=SUM(P{a}:P{b})'; ws[f'P{row}'].number_format = '$0.00'
    ws[f'A{last+4}'] = 'Consensus FY2027 $4.84 (Seeking Alpha, 19) / $5.04 (Nasdaq, 9); FY2028 $5.68 (Seeking Alpha, 14). Management end-2028 targets: FRE $1.9bn+, DE $6.00+.'
    ws.column_dimensions['A'].width = 12
wb.save(os.path.join(HERE, '..', 'results', 'cg_quarterly_model.xlsx'))
print('wrote results/cg_quarterly_model.xlsx')
