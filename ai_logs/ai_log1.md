# Old prompt 1
You are a data analyst.

You are a data analyst.

Research question: {RESEARCH_QUESTION}

Using ONLY the dataset summary below, provide:
1. Data quality assessment
2. What the summary suggests about seasonal patterns. Pay particular attention to
   whether the same months are high or low across every year, not just on average.
3. Limitations that affect answering the research question

Notes on reading the summary:
1. In the monthly grid, rows are years and columns are months. NaN means there is
   no data for that month, so treat years with NaN cells as partial years.
2. Sales totals may include year-over-year growth, so compare months within the
   same year where possible.
3. Statistics labeled "alcoholic rows only" cover WINE, LIQUOR, BEER, and KEGS.
   Only the ITEM TYPE counts cover the whole file.

If the summary doesn't contain enough information for a point, say so
instead of guessing.

Dataset summary:
{summary}

Dataset summary:
{summary}
## Response
AI Analysis Overview
Based on the provided dataset summary, here is the analysis:

1. Data Quality Assessment
Data Gaps / Incompleteness: There is substantial missing monthly data across all years:
2017: Only 7 months recorded (June–December).
2018: Only 2 months recorded (January–February).
2019: 11 months recorded (December is missing).
2020: Only 4 months recorded (January, March, July, September).
2026: Only 3 months recorded (June, July, August).
No single year contains a full 12-month sequence.
Invalid / Corrupted Values:
Anomalous Year: The dataset includes records for the year 2026, which is likely a data-entry error (e.g., mistyped year).
Negative Sales Values: RETAIL SALES contains negative values (minimum of -6.49), as do RETAIL TRANSFERS (-38.49) and WAREHOUSE SALES (-7800.0). These may represent returns or accounting adjustments, but they distort gross sales figures.
Scope Contamination (Product Types): ITEM TYPE includes non-alcoholic items such as NON-ALCOHOL (2,608 rows), STR_SUPPLIES (471 rows), REF (132 rows), and DUNNAGE (107 rows). These contaminate the sales metrics since the research question specifically targets alcoholic beverages.
Missing Values: There are 6 missing values in RETAIL SALES, 204 missing supplier values, and 1 missing ITEM TYPE.
2. Seasonal Patterns Suggested by the Summary
Looking strictly at month-to-month changes within the same year where data overlaps:

Early-Year Consistency (Jan–Feb):
In both years with January and February data (2018 and 2019), sales increase slightly from January to February (2018: 74,979 to 76,902; 2019: 75,090 to 79,024). January represents a low point relative to later months in both years.
Late-Year Surge (Nov–Dec):
November shows a consistent increase over October in both 2017 (88,184 to 97,142) and 2019 (86,211 to 99,460).
December shows a massive peak in 2017 (129,837, the highest sales figure in the dataset). However, December is missing for all other years, so its consistency across years cannot be confirmed.
Inconsistent Summer Months (Jun–Aug):
In 2017, summer sales consistently decline month-over-month (June: 96,028 
→
→ July: 91,248 
→
→ August: 85,924).
In 2019, summer sales remain virtually flat across June (89,443), July (89,299), and August (89,193).
In 2026, July (67,930) is higher than both June (66,661) and August (61,574).
Conclusion: Summer months do not show a consistent pattern across different years.
March Anomaly:
In 2019, March sales (83,256) are moderate. In 2020, March spikes sharply to 107,184 (substantially higher than Jan, Jul, or Sep of 2020). This suggests an isolated shock (e.g., pandemic pantry-loading) rather than a predictable seasonal pattern.
Summary on Seasonality: There are indications of repeatable low periods in January and peaks in November/December. However, pattern consistency across every year cannot be established due to conflicting trends in summer months, isolated anomalous spikes (e.g., March 2020), and extensive missing data.

3. Limitations Affecting the Research Question
Severe Lack of Overlapping Full-Year Data: Because no year contains all 12 months and most years have massive multi-month gaps, year-over-year monthly comparisons cannot be conducted reliably for most of the calendar. Key holiday months like December only appear once in the dataset.
Product Aggregation (Alcohol vs. Non-Alcohol): The monthly grid aggregates total retail sales across all item types without filtering out non-alcoholic items, store supplies, or dunnage.
Data Quality Errors distorting Totals: The presence of negative sales values and an erroneous year (2026) skews the total monthly aggregates.
Confounding External Shocks: External non-seasonal events (such as the March 2020 spike) disrupt normal monthly baselines, making true seasonality hard to isolate without longer, uninterrupted time-series data.

# New Prompt 1
    You are a data analyst.

    Research question: {RESEARCH_QUESTION}

    Using ONLY the dataset summary below, provide:
    1. Data quality assessment
    2. What the summary suggests about seasonal patterns. Pay particular attention to
       whether the same months are high or low across every year, not just on average.
    3. Limitations that affect answering the research question

    Notes on reading the summary:
    1. In the monthly grid, rows are years and columns are months. NaN means there is
      no data for that month, so treat years with NaN cells as partial years.
    2. Sales totals may include year-over-year growth, so compare months within the
      same year where possible.
    3. Statistics labeled "alcoholic rows only" cover WINE, LIQUOR, BEER, and KEGS.
      The full file shape and the ITEM TYPE counts cover the whole file.

    If the summary doesn't contain enough information for a point, say so
    instead of guessing.

    Dataset summary:
    {summary}

## New response
AI Analysis Overview
Based on the dataset summary provided, here is the analysis regarding monthly seasonal patterns in retail sales of alcoholic beverages.

1. Data Quality Assessment
Row Level & Missing Data: Out of 341,037 total rows, 337,718 rows correspond to alcoholic beverage categories (WINE, LIQUOR, BEER, KEGS). Within these alcoholic rows, missing data at the record level is negligible (3 missing values for SUPPLIER, and 0 missing values across date and sales metrics).
Negative Values: RETAIL SALES contains negative values (minimum of -6.49), as do RETAIL TRANSFERS (-38.49) and WAREHOUSE SALES (-229.33). Negative sales indicate uncleaned returns, credit adjustments, or data entry errors.
Date Integrity Issues: The dataset includes records under year 2026 (months Jun, Jul, Aug), which represents an invalid/future year or a data entry typo.
Severe Temporal Incompleteness: The dataset is extremely fragmented. Out of 60 possible month-year grid slots (5 years × 12 months), only 27 months contain data. There is not a single complete 12-month calendar year:
2017: Missing Jan–May (7 months present).
2018: Missing Mar–Dec (2 months present).
2019: Missing Dec (11 months present).
2020: Missing Feb, Apr, May, Jun, Aug, Oct, Nov, Dec (4 months present).
2026: Missing Jan–May, Sep–Dec (3 months present).
2. What the Summary Suggests About Seasonal Patterns
Comparing months within the same year across the available data reveals a mixture of consistent and inconsistent month-to-month patterns:

Consistent Multi-Year Patterns
Low Period (January–February): In every year where Jan and Feb are recorded, sales are at or near annual baseline lows.
January totals are consistently low: 75.0k (2018), 75.1k (2019), and 72.7k (2020).
February totals are similarly low and show a slight uptick from January in both years available: 2018 (75.0k → 76.9k) and 2019 (75.1k → 79.0k).
Late-Year Surge (November): November displays strong, consistent pre-holiday growth in both available years (97.1k in 2017; 99.5k in 2019), consistently outperforming October.
Inconsistent or Variable Multi-Year Patterns
March: Shows major year-over-year inconsistency. In 2019, March sales were moderate (83.3k). In 2020, March spiked to 107.2k—the second highest monthly total in the entire dataset—disrupting normal early-year seasonality (likely an exogenous shock, such as early COVID-19 stocking).
Summer Months (June–August):
June vs. July: In 2017, June was higher than July (96.0k vs. 91.2k). In 2019, June and July were virtually identical (89.4k vs. 89.3k). In 2026, June was lower than July (66.7k vs. 67.9k).
July vs. August: In 2017 and 2026, August dropped compared to July (2017: 91.2k → 85.9k; 2026: 67.9k → 61.6k). In 2019, August remained virtually unchanged from July (89.3k vs. 89.2k).
September: In 2017, September sales increased relative to August (85.9k → 89.3k). In 2019, September sales decreased relative to August (89.2k → 81.0k).
Unverifiable Months
December: Showed the highest single monthly sales volume in the entire dataset (129.8k in 2017). However, because December is missing for all other years (including 2019), it is impossible to verify whether December is consistently the peak month across every year.
May: Data exists only for 2019 (93.5k), so its seasonal standing cannot be evaluated across multiple years.
3. Limitations Affecting the Research Question
Lack of Complete 12-Month Cycles: Because no year contains all 12 months, true multi-year seasonal decomposition cannot be performed.
Single-Observation Months: Peak/trough candidate months such as December (1 observation) and May (1 observation) cannot be evaluated for multi-year consistency.
Data Anomaly in Year Tagging: The presence of year 2026 (with significantly lower overall monthly totals around 61k–67k) distorts multi-year comparisons unless corrected or excluded.
Exogenous Distortions (2020 Anomaly): The sudden spike in March 2020 (107.2k) distorts baseline spring seasonality, representing an external event rather than regular month-over-month seasonality.
Aggregated Category View: The monthly grid aggregates all alcoholic sub-categories (WINE, LIQUOR, BEER, KEGS). Different alcoholic categories often follow distinct seasonal patterns (e.g., beer peaking in summer vs. spirits/wine in winter holidays), which cannot be evaluated separately from this summary grid.

# Reason to Change the Prompt 
For the older prompt part of the data that was given included the non alcoholic items as well. The new prompt reflects the change in what data I am giving the LLM.


