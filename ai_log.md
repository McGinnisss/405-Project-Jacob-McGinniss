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

# Reason to Change the Prompt 
For the older prompt part of the data that was given included the non alcoholic items as well. The new prompt reflects the change in what data I am giving the LLM.


