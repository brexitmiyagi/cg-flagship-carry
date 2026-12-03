# cg-flagship-carry

This is the data and code behind my Carlyle (CG) piece, "Carlyle: Q4 Should Beat, 2027 Shouldn't, And That Makes It A Sell" (SELL, $37.60). Prices are 2 December 2026 closes, checked on Seeking Alpha and Nasdaq.

Run it with plain Python 3, no packages needed:

    python3 scripts/carry_math.py

Then:

    python3 scripts/ninth_fund.py
    python3 scripts/standardaero_share_walk.py
    python3 scripts/medline_sensitivity.py
    python3 scripts/carry_regression.py
    python3 scripts/carry_model.py
    python3 scripts/carry_odds.py
    python3 scripts/consensus_gap.py
    python3 scripts/fee_calendar.py
    python3 scripts/targets_scorecard.py
    python3 scripts/lp_check.py
    python3 scripts/loan_bracket.py
    python3 scripts/de_model.py
    python3 scripts/sotp.py
    python3 scripts/sponsor_pledge_census.py
    python3 scripts/vintage_hurdle_map.py
    python3 scripts/quarterly_model.py
    python3 scripts/discount_earned.py
    python3 scripts/build_model_xlsx.py   (needs openpyxl)
    python3 scripts/pe_fee_schedule.py
    python3 scripts/valuation_base.py
    python3 scripts/fee_quality.py
    python3 scripts/valuation_update.py
    python3 scripts/credit_deep_dive.py
    python3 scripts/sotp_build.py
    python3 scripts/consensus_vs_mine.py
    python3 scripts/calls_support.py
    python3 scripts/credit_fee_split.py
    python3 scripts/carry_haircut.py   (sotp_build.py imports it)
    python3 scripts/q4_consensus_check.py
    python3 scripts/cost_of_equity.py
    python3 scripts/stock_performance.py
    python3 scripts/carry_exit_bridge.py
    python3 scripts/revenue_test.py
    python3 scripts/rating_and_rates.py
    python3 scripts/pde_check.py
    python3 scripts/future_carry_and_stock_pay.py
    python3 scripts/window_test.py
    python3 scripts/technicals.py
    python3 scripts/tieout.py    # run last; add the article's path to also check the wording
    python3 scripts/lp_marks_check.py
    python3 scripts/peer_carry_conversion.py

Every number in the post is printed by one of these scripts. My runs are in results/.

## What the script prints

1. CP VII's net IRR at 8% for 16 quarters straight, and its carry going from $387m to $3m to $692m to $1m.
2. What happened in 2026: $5.52bn realized, total value down 4.8%, CP VII carry down $691m, which is 96% of Carlyle's whole drop.
3. The Q3 slope (about 27 cents of carry per dollar of fund value) and the Medline and StandardAero drop from the 13F.
4. The time cost of the hurdle: about $1.21bn a year of gains needed, about $81m a quarter of carry if nothing moves.
5. The November Medline secondary, the CP VII share of the Medline stake, and the Q4 rebound so far.
6. Fees, and what the price implies for them: 12.8x at the end of 2025 and 8.0x now, and the value per share at each multiple.
7. The bars for my dated calls.

fee_quality.py checks the two management claims. It strips catch-up fees out of AlpInvest and Credit using Carlyle's own ex-catch-up fee rates, bridges Credit's FRE line by line, lists fee rates and fee-earning AUM for 12 quarters, sets pending fee-earning AUM against what fees did, nets stock pay out of the buyback, adds up the public pension re-up census for CP VII to CP VIII, and shows how much accrued carry became cash in 2026.

credit_deep_dive.py takes Global Credit apart with what Carlyle discloses. It splits fee-earning AUM by what the fee is charged on for 12 quarter-ends (funds on commitments, invested capital or NAV, CLO collateral, and Fortitude and other fair value), runs the quarterly rollforward of inflows, outflows and market moves for 11 quarters, checks each quarter adds up, and shows how much of this year's Credit FRE came from fees that recur.

credit_fee_split.py turns Credit's fee-earning AUM split into fees. It fits Carlyle's published ex-catch-up Credit fee rate to the mix of the three parts over 11 quarters, puts a range on each rate from the 0.01-point rounding, compares run-rate fees a year apart, and projects the next 12 months on each part's trend with the Q3 2026 aviation jump taken out.

cost_of_equity.py derives the 11.75% discount rate: the 10-year Treasury, Damodaran's implied equity risk premium on 1 December 2026, and Carlyle's 24-month beta adjusted toward 1. It also prints the raw and 60-month versions (12.8% to 13.5%).

carry_exit_bridge.py asks what would have to be sold to produce the realized carry 2027 consensus needs: what CP VII's Medline and StandardAero stakes would release at today's prices, and what share of Carlyle's whole carry balance would have to turn into cash each year.

stock_performance.py prints this year's move for Carlyle and the other listed alternative managers.

q4_consensus_check.py tests whether the Q4 2026 consensus is stale. It prints the floors management's own statements give with no carry, the spread of estimates and when they were last updated, Carlyle's DE against consensus for every quarter since Q3 2020, and a table of Q4 DE across tax rates and FRE levels showing where the floor claim breaks (above a 23.8% tax rate). It also adds up realized carry over the last seven quarters.

lp_marks_check.py sets public pensions' own CP VII and CP VIII figures against Carlyle's fund table at the same dates: net IRR, and each pension's NAV scaled to the whole fund against Carlyle's remaining value less accrued carry.

peer_carry_conversion.py runs the same carry-to-cash test on Blackstone as on Carlyle, 2021 to 2025.

carry_haircut.py sets the carry haircut from Carlyle's own history: the share of net accrued carry turned into cash each year since 2022 and the marks in between, discounted at 11% and taxed at 18%. It also lists the secondary-market pricing behind the 90% on investments.

sotp_build.py prints the sum-of-the-parts table behind the target, reconciles "what the price implies for Credit" with the base case (the gap is the 75% and 90% haircuts on carry and investments), and writes the Credit-against-AlpInvest grid to results/sensitivity_grid.csv.

consensus_vs_mine.py sets my 2027 FRE by segment against the trailing year and works out the FRE (or carry) that consensus DE would need. Segment consensus isn't public, so the comparison is at the DE level.

calls_support.py prints the support for two calls: the DE-on-revenue fit behind Q4 DE above $0.80, and the carry rule with 1 December prices, including the Medline price where CP VII's carry falls to $100m.

valuation_update.py produces the target ($41.29). It gives Credit and AlpInvest separate growth rates from that evidence.

valuation_base.py was the previous target. It checks that all four firms leave stock pay out of FRE and shows the multiples with it charged back, compares Carlyle's Credit and AlpInvest fee growth with Ares and Blackstone's credit segment, works out the growth the price assumes for Credit and AlpInvest, values the company with each lever moved on its own, sets each flagship against its firm's FRE, and derives the CP IX trigger from Carlyle's own first-close history.

pe_fee_schedule.py values the private equity fees fund by fund from the 10-Q fee table instead of a single multiple.

discount_earned.py has the fund sample, the WSIB cross-check and the successor sizes. It prints the 2017 to 2019 fund sample with the inclusion rule, net IRR next to realized over invested, the Washington State Investment Board's net figures for the same funds, successor fund sizes for Carlyle, Apollo, Blackstone, TPG and KKR, the multiple the share price leaves for Carlyle's private equity fees, and the three CP IX cases behind the $41 target.

quarterly_model.py runs distributable earnings quarter by quarter from Q4 2026 to Q4 2028 under three CP IX sizes. build_model_xlsx.py writes the same model to results/cg_quarterly_model.xlsx with live formulas, so you can change the inputs in Excel.

sotp.py is the earlier valuation (history-weighted cases, $45.42). I've kept it so the change is visible. The piece now uses discount_earned.py.

vintage_hurdle_map.py prints where the 2017 to 2019 buyout funds of KKR, Apollo, Blackstone, TPG and Carlyle sit against an 8% hurdle at 30 Sep 2026. Three of the eight peer funds are within 2 points of it, one of the four peer US flagships is, and all three of Carlyle's 2018 buyout funds are at 8% or below.

ninth_fund.py prints the private equity fee rate, what a ninth flagship fund the size of the eighth adds to fees, the size of the structured seed against that fund, the giveback and warehouse lines from Note 7, and the Medline lock-up end date.

## Data

- data/cp_vii_quarterly.csv: the CP VII row from every Carlyle 10-Q and 10-K from Q4 2021 to Q3 2026, plus Carlyle's total net accrued performance revenues.
- data/segment_2025_2026.csv: DE, FRE, PE fees, carry and balance sheet lines from the Q3 2026 10-Q and the 2025 10-K.
- data/carlyle_13f_top2.csv: Medline and StandardAero from Carlyle's 13F for 30 Jun and 30 Sep 2026.
- data/medline_secondary_nov2026.csv: Carlyle's Medline holders and the shares each sold, from Medline's 19 Nov 2026 prospectus.
- data/market.csv: closing prices and share counts.
- data/ninth_fund_inputs.csv: the fee, fund table, Note 7 and Potomac inputs, each with its source.
- data/cp_vii_listed_sales_2026.csv: the 2026 StandardAero and Medline sales by Carlyle funds, from the prospectuses and the Form 144.
- data/pledges_and_entities.csv: which Medline and StandardAero filings carry the margin-loan pledge language, and the two Potomac Form D filings.
- data/sponsor_pledge_census.csv: private equity sponsors that borrowed against stakes in companies they took public or merged public, from SEC filings since 2025, with the document each comes from.
- data/excluded_not_post_ipo.csv: margin loans on minority stakes in companies that were already public (KKR in Henry Schein, Warburg in OceanFirst), left out of the census.
- data/census_prices.csv, data/bumble_margin_loan_path.csv, data/prospectus_margin_loan_counts.csv: prices, the Bumble paydown, and the EDGAR full-text search counts.
- data/medline_nov2026_carlyle_holdings.csv: Carlyle's Medline holdings before and after the November sale, from the prospectus and the Form 4.
- data/segment_fre.csv, data/de_quarterly.csv: segment FRE and the five-quarter DE bridge from the 10-Q, 10-K and earnings presentation.
- data/consensus_2026_11_30.csv, data/peer_prices_2026_11_27.csv: consensus from Seeking Alpha and Nasdaq, and peer closes.
- data/mdln_options_2026_11_27.csv, data/saro_options_2026_11_27.csv: call quotes used for implied volatility.
- data/peer_same_basis.csv: Blackstone, TPG and Ares rebuilt on Carlyle's basis, each line with its source.
- data/mdln_daily_yahoo.csv, data/saro_daily_yahoo.csv, data/cg_monthly_adjclose_yahoo.csv: prices for the correlation and the case weights.
- data/fund_fee_dates_2026_09_30.csv: every significant carry fund's fee start and step-down dates from the Q3 2026 10-Q.
- data/lp_reports_cp_vii.csv: CP VII and CP VIII from the Washington State Investment Board and Florida SBA reports.
- data/insider_sales_2025_12_to_2026_11.csv, data/short_interest.csv: Form 4 sales and gifts, and short interest.
- data/segment_fee_detail_2026_09_30.csv and data/segment_fee_notes_2026_09_30.csv: Credit and AlpInvest line items and Carlyle's own explanations, from the Q3 2026 10-Q.
- data/segment_feaum_rate_2023_2026.csv: fee-earning AUM and the ex-catch-up fee rate for each segment, 12 quarter-ends, from each 10-Q and 10-K.
- data/pending_feaum_history.csv: pending fee-earning AUM from each earnings presentation since 2023.
- data/capital_return_9m_2026.csv: dividends, buybacks, tax withholding and stock pay.
- data/lp_reup_census.csv: CP VII and CP VIII commitments from public pension plans' own reports.
- data/guidance_scorecard.csv: management targets and statements against outcomes so far.
- data/peer_fee_growth_sbc_2026_09_30.csv: stock pay, FRE and management fees for 9 months of 2026 and 2025, each with its filing.
- data/first_close_ratios.csv: CP VII and CP VIII at the end of their first-close quarters against their final size, from Carlyle's 10-K and 10-Q.
- data/successor_funds_2026_09_30.csv: committed capital for each predecessor and successor flagship, with start years.
- data/wsib_buyout_funds_2026_03_31.csv: the same funds as reported by the Washington State Investment Board, net to it, at 31 Mar 2026.
- data/dgs10_2017_2026.csv: the 10-year Treasury yield from FRED (DGS10).
- data/buyout_vintage_net_irr_2026_09_30.csv: net and gross IRRs for the 2017 to 2019 buyout funds, from each firm's Q3 2026 10-Q (Blackstone from its Q3 release, checked against its 10-Q).
- data/chart_two_stocks_indexed.csv: the chart data for Medline and StandardAero.

## Sources

- Carlyle Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1527166/000152716626000053/cg-20260930.htm
- Carlyle 2025 10-K: https://www.sec.gov/Archives/edgar/data/1527166/000152716626000009/cg-20251231.htm
- Carlyle Q3 2026 press release: https://www.sec.gov/Archives/edgar/data/1527166/000152716626000049/cg202609308-kexx991.htm
- Carlyle 13F, Q3 2026: https://www.sec.gov/Archives/edgar/data/1527166/000089843226000769/
- Carlyle 13F, Q2 2026: https://www.sec.gov/Archives/edgar/data/1527166/000089843226000602/
- Medline prospectus, 19 Nov 2026: https://www.sec.gov/Archives/edgar/data/2046386/000119312526468586/trident_iv_424b4.htm
- Medline pricing release, 17 Nov 2026: https://www.sec.gov/Archives/edgar/data/2046386/000119312526467193/mdln-ex99_1.htm
- StandardAero Form 144, 26 Feb 2026: https://www.sec.gov/Archives/edgar/data/2025410/000149315226008223/
- Earlier 10-Qs and 10-Ks for the CP VII series: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001527166&type=10-Q
- Washington State Investment Board, Q1 2026 private equity report: https://www.sib.wa.gov/docs/reports/quarterly/ir033126.pdf
- KKR Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1404912/000140491226000034/kkr-20260930.htm
- Apollo Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1858681/000185868126000067/apo-20260930.htm
- TPG Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1880661/000188066126000059/tpg-20260930.htm
- Blackstone Q3 2026 release: https://www.sec.gov/Archives/edgar/data/1393818/000119312526428297/d160590dex991.htm
- Blackstone Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1393818/000119312526451802/d179995d10q.htm
- 10-year yield: https://fred.stlouisfed.org/series/DGS10 and https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2026
- Prices: https://www.nasdaq.com/market-activity/stocks/cg/historical (and the same page for MDLN, SARO, BX, TPG and ARES), cross-checked against Seeking Alpha
- Carlyle Q1 and Q2 2026, Q1 to Q3 2025 10-Qs and the 2024 10-K, for the Credit fee-earning AUM components and rollforwards: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001527166&type=10-&dateb=&owner=include&count=20
- Ares Q3 2026 release: https://www.sec.gov/Archives/edgar/data/1176948/000162828026067994/a2026q3-ex991.htm
- Carlyle 10-Ks for 2020 to 2024 (net accrued carry balances and realized net performance revenues): https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001527166&type=10-K
- Carlyle Secured Lending Q3 2026 10-Q (fee terms): https://www.sec.gov/Archives/edgar/data/1544206/000154420626000068/csl-20260930.htm
- Jefferies Global Secondary Market Review, July 2026: https://www.jefferies.com/wp-content/uploads/sites/4/2026/07/Jefferies-Global-Secondary-Market-Review-July-2026.pdf
- Evercore H1 2026 Secondary Market Review: https://www.evercore.com/wp-content/uploads/2026/07/Evercore-H1-2026-Secondary-Market-Review.pdf
- Fortitude Group financial condition report 2025: https://ir.fortitude-re.com/wp-content/uploads/sites/3/2026/05/Group-FCR-2025.pdf
- Pension reports for the LP check: WSIB (above), MSBI https://msbi.us/sites/default/files/2026-05/private_markets_asset_listing_3-31-2026.pdf, Florida SBA https://www.sbafla.com/media/1wmbkfdt/combined-june-1-2026-iac-slides.pdf, CalSTRS https://calstrs.com/files/5c3703f7c/CalSTRSPrivateEquityPerformanceReportFYE2024.pdf, CalPERS https://www.calpers.ca.gov/page/investments/about-investment-office/investment-organization/pep-fund-performance
- Blackstone 10-Ks for 2021 to 2025: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001393818&type=10-K
- Damodaran implied ERP: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm
- 10-year Treasury: https://fred.stlouisfed.org/series/DGS10
- Consensus: https://seekingalpha.com/symbol/CG/earnings/estimates and https://www.nasdaq.com/market-activity/stocks/cg/earnings (2 December 2026)

## Things to be careful with

- The 13F covers all of Carlyle's vehicles, including co-investments. I split Medline using the prospectus: the CP Circle entities that roll up to CP VII Circle Holdings A held 85% of Carlyle's shares. I put all of the StandardAero shares in CP VII because the Form 144 was filed by Carlyle Partners VII S1 Holdings II. That's my estimate, not Carlyle's.
- carry_model.py fits 16 quarters. That's a small sample, and the rule only holds while the fund sits in the catch-up band. The Q4 number is a direction, not a forecast.
- Net IRR definitions differ a little by firm. Blackstone reports a "total" net IRR, and vintage means final close at some firms and investment-period start at others. BCP VIII's investment period started in February 2020, so it sits at the edge of the 2017 to 2019 window. I'd treat a point either way as noise.
- The hurdle cost uses 8% on the remaining value, because the fund's net IRR is sitting at 8%. It ignores fees and the exact LP cash flows.
- The fee multiple is pre-tax and before stock-based pay. I use the same basis at both dates.
- Carlyle's share counts are from the 10-Q covers (3 Nov 2026 and 4 Nov 2025), not the exact quarter ends.

- The Potomac numbers come from press reports, not a Carlyle filing. The fee math uses Q3 fees over period-end fee-earning AUM and the firm-wide margin. Both are rough.

- The February StandardAero sale uses the Form 144 notice value, not the sale price. The Q1 split of Medline uses the same 85% as November.

- The census is a floor. Margin loans only show up when a filing has to mention them, and the wording varies.

- de_model.py and sotp.py carry my assumptions (segment growth, tax rate, multiples, case weights). Each is commented where it is set, so you can change it and rerun.
- carry_odds.py moves Medline only and holds StandardAero and the private book flat. The probabilities are risk-neutral, from option prices.

- sotp.py weights the cases by how often Carlyle's own 12-month return landed in each range since 2012. That history started from different valuations.

- loan_bracket.py assumes the Medline loan was 20% of the stake when pledged, from the Legence and Primo disclosures. It is an assumption, not Carlyle's number.

- discount_earned.py's fair multiples are perpetuities, 1/(11% - growth), with growth taken from the change between two fund sizes. No franchise shrinks forever, so treat them as a range, not a number.
- Realized over invested is gross, before fees, and Blackstone doesn't report invested capital by fund. The WSIB figures are net, but they're one investor's share and lag a quarter.
- The sample rule (flagship and regional flagship buyout funds, vintage or investment-period start 2017 to 2019) leaves out Carlyle CETP IV, a 2019 fund at 18% net. I say so in the piece.

- pe_fee_schedule.py's run-off (9 years), the share invested at step-down (90%), the same-size replacement of other series every six years and the flat residual ($398m of fees outside the fee table) are my assumptions. Change them at the top of the script.
- The stock-pay adjustment charges all equity-based compensation to fee earnings. Some of it belongs to performance revenues, so the after-stock-pay multiples are an upper bound for every firm.
- The CP IX trigger counts Potomac as more than $5bn, from the Q3 2026 call. If Potomac's share of the first close is larger, the outside-money threshold is too low.

- fee_quality.py's ex-catch-up fees use (start + end) / 2 for average fee-earning AUM; Carlyle uses the start of year and each quarter end. Rates are rounded to 0.01 points.
- The re-up census covers the plans whose reports I could read. CalPERS's CP VII commitment ($300m) sits oddly against $600.2m paid in, so I show totals with and without it.

- credit_deep_dive.py groups Credit's fee-earning AUM by fee basis, not by strategy. Carlyle doesn't publish fees by strategy, and the fee rate on each group isn't disclosed, so the AUM trends don't convert straight into fees.
- The recurring share of Credit FRE is a range. The low end charges every cost to the recurring fees. The high end lets capital markets fees carry the segment's margin.
- The Q4 rollforwards for 2024 and 2025 are the full year less nine months, so they carry any restatement between filings.
- The DE-on-revenue fit has five quarters. The carry rule has 16. Both are checks, not forecasts.

- credit_fee_split.py is weakly identified. The three parts' shares correlate at -0.96 to -0.98, so the rates swing widely with small changes in the rounded inputs. Read the central rates as a guide and the ranges as the result.
- The fair-value part mixes Fortitude's assets with funds charged on gross assets, like the BDCs. Carlyle doesn't split it, and no Fortitude fee rate is disclosed.
- carry_haircut.py assumes the 2022 to 2026 conversion and marks continue. It leaves out 2021, the exit boom. The present value is sensitive to both, so it prints a range.

- The LP NAV check scales each pension's NAV by its share of commitments. Paid-in runs 84% to 108% of commitment, and LP NAV is net of fund-level items Carlyle's gross value isn't, so gaps of a few percent are noise. Net IRR is the cleaner match. CalPERS bought into CP VII on the secondary market (paid in 200% of its commitment), so its IRR isn't comparable.
- The gross carry used in that check divides Carlyle's net accrued carry by one minus the firm-wide compensation share (64%). Fund-level shares will differ.
- Blackstone's realized carry is total segment realized performance revenues less realized performance compensation. KKR changed its carry disclosure after 2022 and Apollo's mixes in insurance, so I left both out.
- Seeking Alpha's normalized EPS matches Carlyle's DE per share for the four quarters I checked. Earlier quarters assume the same.

- carry_exit_bridge.py assumes carry comes out in proportion to value sold. The actual split depends on each fund's waterfall, and it puts all the 13F StandardAero shares in CP VII.

- revenue_test.py splits 2027 revenue consensus two ways. Brokers don't publish their own split, so both columns are my reconstruction. The fee column assumes the trailing 45.9% FRE margin, and the 35% net share of realized performance revenues is the trailing figure, not a forecast.
- rating_and_rates.py moves only the 10-year yield. It holds the beta, the equity risk premium, the multiples and the carry pace fixed. My rule defines a SELL as expected total return at least 5 points under the cost of equity. The BUY line, 5 points over, is the mirror of that and my own assumption.

What each new script prints: revenue_test.py gives the 2027 revenue split in the table ($1,592m of realized performance revenues, +53%, or fees up 23%). rating_and_rates.py gives the 10-year level where the SELL turns into a HOLD (about 3.88%) and the SELL and BUY prices ($36.50 and $33.38).

- pde_check.py splits my 2027 DE into fees and carry in proportion to pre-tax DE, so the per-share split carries the model's blended tax rate and share count. It prints the P/DE multiples (9.4x mine, 8.5x Seeking Alpha), the price of the carry dollar at that multiple against the accrued balance, the multiple left on fee DE (10.4x), and the buyback figures from the Q3 10-Q (data/buyback_2026_09_30.csv).

- future_carry_and_stock_pay.py treats new carry as one steady stream growing 3%, with each new dollar worth what today's balance is worth without marks (48% after tax). Carlyle's history of new carry swings from +$1.1bn to -$1.1bn a year, so the averages depend heavily on the window, and the script prints three. Carlyle only discloses accrued carry by segment and for its largest fund, so the fund-level view stops at CP VIII's share.
- The stock-pay figure is what Carlyle adds back to reach DE. Some of it relates to carry and principal income, not fees, which is why the script shows both 100% and 50% charged to the fee business. Peers add it back too, so the peer multiples in the piece are on the same as-reported basis.

- tieout.py checks 127 figures in the piece against what the scripts print or the data files hold, and fails loudly if any drift. A handful of figures are taken straight from documents rather than computed: the $1.40 dividend, management's 2028 targets, the $15bn CP IX target (Bloomberg via Seeking Alpha), Potomac's "more than $5 billion" (Q3 call), the January 31 lock-up and the October 2027 step-down. The $0.80, $100m and $4.60 calls and the $100m carry assumption are my own thresholds, not outputs. The 2021, 2024 and 2025 10-year averages are FRED annual averages (data/dgs10_annual_avg.csv).
- valuation_base.py's stock pay uses the cash flow statement ($336.6m for nine months). future_carry_and_stock_pay.py uses the DE reconciliation's add-back ($341.1m), which is the one the piece quotes. They differ by $4.5m.

- window_test.py prints every window of Carlyle's own new-carry history since 2021, and what dropping one year does. The point is that the history can't settle the future-carry question, which is why the piece gives the $338m break-even instead of a window. Since 2022, one multi-year window (2024 to 2025, +$602m) breaks the SELL, and so does dropping 2023 from the 2022 to Q3 2026 average.

- technicals.py reads the weekly points behind the two price charts. The moving averages were computed on daily Seeking Alpha closes from December 2024, so the weekly CSV can't recompute them by itself. The peer average is an equal-weight average of five stocks, each indexed to its 31 December 2025 close, not a market-cap index.

## Corrections

The earlier version said Credit's funds grew 56% and that direct lending sat in that part. $2.4bn of the growth came in one quarter with the aviation fund's final close (45% without it), and the BDCs are charged on gross assets, so they sit in the fair-value part with Fortitude.

Carry was counted at 75% before tax. Carlyle's own conversion history gives 70% before tax and 58% after, which takes $1.03 off the target. The target moved from $41.29 to $40.27.

The discount rate was 11%, below every CAPM version of it. It's now 11.75% (cost_of_equity.py), which takes the target from $40.27 to $37.63 and the rating from HOLD to SELL. The carry factor at the new rate is 56% after tax.

The pension check was described as investors agreeing with Carlyle's marks. Pensions report the values Carlyle gives them, so it's a consistency check, not independent valuation.

quarterly_model.py used 8% growth for Credit and AlpInvest while the valuation used 1% and 10%. It now uses the valuation's rates, which lowers 2027 FRE to $1,274m and 2028 to $1,302m.

The pension census was headlined as a 47% cut. Most of that is CalSTRS. Without it the four plans cut 21%, in line with the fund, so the piece now says three of four cut or held flat.

An earlier version said AlpInvest's fees were flat. Reported fees were, but after catch-up fees they grew about 14%. AlpInvest now gets its own growth rate (10% base), and Credit gets 1%.

An earlier target used a single perpetuity multiple (5.8x) for private equity fees. It now comes from the fund-by-fund schedule (7.8x in the base case), and Credit and AlpInvest are valued on their fee growth rather than an assumed 15x and 14x. The target moved from $41.28 to $40.51.

The earlier version counted Blackstone's BCP VIII as a 2017 to 2019 fund. Its investment period starts in February 2020, so it's now outside the sample and shown for reference only. That makes it two of seven peer funds near 8%, not three of eight.

The November Medline sale was first counted at the base size (9.06m shares). The option was exercised, and the Form 4 shows 11.28m shares and units sold or repurchased. carry_math.py now uses the Form 4.

A review of the previous draft said the SELL flips if the 10-year falls to about 4.5%. That used an older rating threshold. Under the rule I actually use (SELL when expected return is at least 5 points under the cost of equity), rating_and_rates.py puts the flip at about 3.88%. The previous draft also said the stock would be a HOLD at an 11% cost of equity. On the same rule it's still a SELL there. Both are fixed.

sotp_build.py labelled the old 75% carry case "pre-tax". It was applied with no tax, so the label now says so. The high end of the carry range ($38.15) is now printed too.

An earlier draft left 2021 out of the carry history because rates were near zero, but kept 2022, when the 10-year averaged 2.95%. That cutoff looked chosen. The piece now gives the break-even and puts every window in window_test.py.

In the final check before submission, three things in the text were fixed:
- The $626.6 million link pointed to the Q3 press-release exhibit, which doesn't carry that figure. It now points to the 10-Q statement of operations.
- The Potomac quote was attributed to the CEO and hyphenated as "sub-component". The transcript has the CFO saying the $5 billion structured commitment "will be a subcomponent of the first close", and the piece now quotes that.
- The $110 billion of perpetual capital is fee-earning AUM from the 10-Q, about $75 billion of it Fortitude. The source note had said the earnings call.
