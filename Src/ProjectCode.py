import streamlit as st
import pandas as pd
import json
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from langchain_google_genai import ChatGoogleGenerativeAI

# note all analysis of the AI-generated content is done based off of the version that is in the PDF report

RESEARCH_QUESTION = (
    "During the period covered by this dataset, do retail sales of alcoholic beverages show "
    "consistent seasonal differences across months?"
)

primary = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash", temperature=0.1, max_retries=6, timeout=90
)
backup = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite", temperature=0.1, max_retries=3, timeout=90
)
llm = primary.with_fallbacks([backup])

st.title("AI-assistant Data Science Report")

st.markdown(f"**Research Question:** {RESEARCH_QUESTION}")

# Define alcoholic beverage categories
ALCOHOLIC_TYPES = ["WINE", "LIQUOR", "BEER", "KEGS"]
# Define month names
MONTH_NAMES = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
}
NUMERIC_COLS = ["RETAIL SALES", "RETAIL TRANSFERS", "WAREHOUSE SALES"]

# helper start

# cleans the currency column by removing commas, converting to numeric removing $, and converting negative values in parentheses to negative numbers
def clean_currency_col(series: pd.Series):
    cleaned = (
        series.astype(str)
        .str.strip()
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.replace(r"^\((.*)\)$", r"-\1", regex=True)
    )
    return pd.to_numeric(cleaned, errors="coerce")


@st.cache_data
def load_data(file):
    df = pd.read_csv(file)
    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = clean_currency_col(df[col])
    for col in ["YEAR", "MONTH"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    return df

# make it so that only alcoholic beverage types are included in the dataset
def filter_alcoholic(df: pd.DataFrame):
    if "ITEM TYPE" not in df.columns:
        return df.iloc[0:0]  # empty frame with the same columns
    item_types = df["ITEM TYPE"].astype(str).str.strip().str.upper()
    return df[item_types.isin(ALCOHOLIC_TYPES)].copy()

# filter the dataset to include only alcoholic beverage types and aggregate sales by year and month
@st.cache_data
def build_monthly_sales(df: pd.DataFrame):
    required_cols = {"YEAR", "MONTH", "RETAIL SALES", "ITEM TYPE"}
    if not required_cols.issubset(df.columns):
        return pd.DataFrame()
    
    filtered_df = filter_alcoholic(df)

    monthly = (
        filtered_df.groupby(["YEAR", "MONTH"], as_index=False)
        .agg(
            total_retail_sales=("RETAIL SALES", "sum"),
            mean_item_retail_sales=("RETAIL SALES", "mean"),
            median_item_retail_sales=("RETAIL SALES", "median"),
            item_rows=("RETAIL SALES", "count"),
        )
        .sort_values(["YEAR", "MONTH"])
    )
    monthly["month_label"] = monthly["MONTH"].map(MONTH_NAMES)
    monthly["year_month"] = (
        monthly["YEAR"].astype(str) + "-" + monthly["MONTH"].astype(str).str.zfill(2)
    )
    return monthly
# is done so that the summary can be passed to the AI model for analysis without sending the entire dataset; uses less tokens and is faster
def build_compact_summary(df: pd.DataFrame, alc_df: pd.DataFrame, monthly_df: pd.DataFrame):
    numeric_cols = [c for c in NUMERIC_COLS if c in alc_df.columns]
    item_counts = df["ITEM TYPE"].value_counts(dropna=False).to_dict() if "ITEM TYPE" in df.columns else {}
    monthly_grid = (
        monthly_df.pivot(index="YEAR", columns="MONTH", values="total_retail_sales")
        .round(0)
        .rename(columns=MONTH_NAMES)
        .to_string()
        if not monthly_df.empty
        else "N/A"
    )
    return (
        f"Full file shape: {df.shape}; alcoholic rows only: {alc_df.shape}\n"
        f"Dtypes: {alc_df.dtypes.astype(str).to_dict()}\n"
        f"Missing values (alcoholic rows only): {alc_df.isnull().sum().to_dict()}\n"
        f"ITEM TYPE counts (full file, before filtering): {item_counts}\n"
        f"Numeric summary (alcoholic rows only):\n{alc_df[numeric_cols].describe().to_string() if numeric_cols else 'N/A'}\n"
        f"Monthly retail sales totals, alcoholic only (rows = year, columns = month):\n{monthly_grid}\n"
        f"Monthly sales summary:\n{monthly_df[['total_retail_sales', 'mean_item_retail_sales', 'item_rows']].describe().to_string() if not monthly_df.empty else 'N/A'}"
    )

def get_text(response):
    content = response.content
    if isinstance(content, str):
        return content
    # content is a list of blocks: join the text parts, skip metadata
    return "".join(
        block.get("text", "") for block in content
        if isinstance(block, dict) and block.get("type") == "text"
    )

def extract_code(response):
    text = get_text(response).strip()
    text = text.removeprefix("```python").removeprefix("```").removesuffix("```")
    return text.strip()

def parse_json_response(response):
    text = get_text(response).strip()
    text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(text)

# helper end

upload_file = st.file_uploader(
    "Upload your CSV dataset",
    max_upload_size=150,
    type="csv"
)



if upload_file is None:
    st.info("Upload a CSV to get started.")
    st.stop()

data = load_data(upload_file)


st.header("Data Overview")
# print the header
st.dataframe(data.head())

st.write("The dataset had non-alcoholic items and those were filtered out for the analysis. " \
        "The rest of the project is based on the alcoholic beverage rows only. This was done " \
        "because the research question is about alcoholic beverage sales, and including " \
        "non-alcoholic items would skew the results.")

alc_data = filter_alcoholic(data)
monthly_df = build_monthly_sales(data)
summary = build_compact_summary(data, alc_data, monthly_df)


if "overview" not in st.session_state:
    st.session_state.overview = None


if st.session_state.overview is None: 
    prompt  = (f"""\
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
    """)

    response = llm.invoke(prompt)

    st.session_state.overview = get_text(response)

st.subheader("AI Analysis Overview")
st.write(st.session_state.overview)

st.subheader("Data Quality")

missing = alc_data.isnull().sum().to_frame("missing")
missing["pct"] = (missing["missing"] / len(alc_data) * 100).round(4)
missing_nonzero = missing[missing["missing"] > 0]
if missing_nonzero.empty:
    st.write("No missing values in the alcoholic-beverage rows.")
else:
    st.dataframe(missing_nonzero)

def iqr_outliers(s: pd.Series):
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    return (s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)

# for the values including zeros
rows = []
for col in NUMERIC_COLS:
    if col not in alc_data.columns:
        continue
    values = alc_data[col].dropna()
    mask = iqr_outliers(values)
    rows.append({
        "column": col,
        "non-missing rows": len(values),
        "IQR outliers": int(mask.sum()),
        "outlier%": round(mask.mean() * 100, 3),
        "negative rows": int((values < 0).sum()),
        "negative rows%": round((values < 0).mean() * 100, 4),
        "zero rows": int((values == 0).sum()),
        "zero rows%": round((values == 0).mean() * 100, 1),
    })

st.write("**Outliers and negative values by column (IQR rule)**")
st.dataframe(pd.DataFrame(rows).set_index("column"))
# for the non-zero values
rows = []
for col in NUMERIC_COLS:
    if col not in alc_data.columns:
        continue
    values = alc_data[col].dropna()
    nonzero = values[values != 0]
    mask = iqr_outliers(nonzero)
    rows.append({
        "column": col,
        "non-zero rows": len(nonzero),
        "IQR outliers": int(mask.sum()),
        "outlier%": round(mask.mean() * 100, 3),
    })
st.write("**Outliers without the zero values by column (IQR rule)**")
st.dataframe(pd.DataFrame(rows).set_index("column"))


st.markdown("""
**Handling decisions**
- Missing values: In the part of the dataset that is getting used in this project 
                There are only missing values in the SUPPLIER column and 
                because SUPPLIER is not relevant to the total sales it does 
                not need to be directly handled.
- Outliers: The IQR rule flagged 15.5% (RETAIL SALES), 16.5% (RETAIL TRANSFERS), and 14.5% (WAREHOUSE SALES) 
            of rows. Many values are zero, which inflates the outlier count, most noticeably for RETAIL TRANSFERS. 
            The outliers that remain reflect the heavy right skew of sales data, where a few high-volume 
            items sell far more than most.  Excluding the zeros lowers these to 12.7% (RETAIL SALES), 10.4%
            (RETAIL TRANSFERS), and 13.8% (WAREHOUSE SALES). Because the analysis uses monthly sales totals, 
            removing them would understate those totals, so they were kept.
- Negative values: The negative values are likely to be real returns or adjustments because that is 
                    a common way to represent negative values in accounting. There are also very 
                    few of them compared to the amount of other values, so they were kept.
                    The negative values are 0.0349% (RETAIL SALES), 0.3017% (RETAIL TRANSFERS), and 0.1747% (WAREHOUSE SALES) of the rows.
""")

st.subheader("Descriptive Statistics")

stats_cols = ["total_retail_sales", "mean_item_retail_sales", "median_item_retail_sales", "item_rows"]
st.write("**All alcoholic sales, monthly totals**")
st.dataframe(monthly_df[stats_cols].describe().round(2))



if "EDA_figure" not in st.session_state:
    st.session_state.EDA_figure = None

if st.session_state.EDA_figure is None:

    prompt = f"""
    You are a data analyst.

    Dataset Summary:

    {summary}

    Research Question: {RESEARCH_QUESTION}
    
    Please return a JSON object describing which EDA plots should be 
    generated that would best fit with the data and the research question.
    Provide at most 4 different plots.

    For each plot, include:
    - plot_type
    - columns
    - reason

    Return ONLY a JSON list (no markdown, no extra text) in this format:
    [{{"plot_type": "boxplot", "columns": ["MONTH", "total_retail_sales"], "reason": "one sentence"}}]

"""
    response = llm.invoke(prompt)
    try:
        st.session_state.EDA_figure = parse_json_response(response)
    except json.JSONDecodeError:
        st.error("The model returned invalid JSON.")
        st.code(get_text(response))  # shows the raw text so you can see what went wrong
        st.stop()

st.subheader("AI Suggested Plots")
for i, plot in enumerate(st.session_state.EDA_figure, start=1):
    with st.expander(f"{i}. {plot['plot_type'].title()}", expanded=True):
        st.write(f"**Columns:** {', '.join(plot['columns'])}")
        st.write(plot["reason"])

if "EDA_figure_code" not in st.session_state:
    st.session_state.EDA_figure_code = None

if st.session_state.EDA_figure_code is None:
    spec = json.dumps(st.session_state.EDA_figure, indent=2)
    prompt = f"""
You are an expert Python data visualization assistant.

Write executable Python code using Matplotlib and Seaborn that creates one
separate figure per plot in the JSON specification below.

Rules:
1. A pandas DataFrame named `monthly_df` already exists. Do not load or create data.
2. Its only columns are: YEAR, MONTH, total_retail_sales, mean_item_retail_sales,
  item_rows, month_label, year_month.
3. `plt`, `sns`, and `pd` are already imported. Do not import anything.
4. Use only those columns. If a spec uses a column that is not in the list,
  substitute the closest valid column and add a short comment saying so.
5. Give every subplot a title and axis labels.
6. Do not call plt.show() or any st.* function.
7. Return ONLY Python code, no markdown fences, no explanation.
8. Append every figure to a list named `figs`, in the same order as the specification.


<json_specification>
{spec}
</json_specification>
"""
    response = llm.invoke(prompt)
    st.session_state.EDA_figure_code = extract_code(response)

st.markdown("""
**Handling decisions for AI Suggested Plots**

Accepted the AI-suggested plots as they are appropriate for the data and research question. 
The plots will help visualize the seasonal patterns in retail sales of alcoholic beverages 
across different months and years, which is essential for answering the research question.

""")

st.subheader("AI Suggested Plot code")
st.code(st.session_state.EDA_figure_code, language="python")

# Run the AI generated code to create the plots
namespace = {"monthly_df": monthly_df.copy(), "plt": plt, "sns": sns, "pd": pd}
try:
    exec(st.session_state.EDA_figure_code, namespace)
    for i, fig in enumerate(namespace["figs"]):
        with st.container(border=True):
            if i < len(st.session_state.EDA_figure):
                st.markdown(f"**{st.session_state.EDA_figure[i]['plot_type'].title()}**")
            st.pyplot(fig)
            plt.close(fig)
except Exception as e:
    st.error(f"The AI-generated plot code failed: {e}")
st.markdown("""
**Handling decisions for AI Suggested Plots code and the Plots**

Accepted code as there was no issue with it. 
Something to note about some of the plots is that when it is 
based off of the total from specific months across several years, the plots are likely to be 
missleading because the data is not evenly distributed across the years.
Some months have more data than others, which can skew the results.
There is also a trend of increasing sales over the years, which can also affect the results.

""")

# prompt for the steps of a formal statistical analysis
@st.cache_data
def steps_stats_analysis():
    prompt = f"""
        You are a data analyst.

        Dataset Summary:

        {summary}

        Research Question: {RESEARCH_QUESTION}

        Describe the steps to perform a formal statistical analysis (e.g., t-test, ANOVA,
        Chi-square test, correlation analysis) that answers the research question. Choose
        the test(s) that fit the data and the question, and briefly justify the choice.
        
        Data problems the analysis must address:
        1. Some years are missing entirely, and some years only have a few months.
        2. Overall sales levels differ between years, which could be mistaken
           for a month effect.
        Explain how your chosen test handles these problems.

        
        Rules:
        1. Use a numbered list.
        2. For each test: Include the null and alternative hypotheses; The assumption checks; The
        test itself; Explain why the test is appropriate.
        3. If the summary doesn't contain enough information for a step, say so
        instead of guessing.
    """
    return get_text(llm.invoke(prompt))

st.subheader("Steps of a Formal Statistical Analysis")
st.markdown(steps_stats_analysis())

st.subheader("Interpretation of the Statistical Analysis Steps and Decision Making")
st.markdown("""
            ### Hypothesis
            The Null Hypothesis: Controlling for differences between years, there is no difference in 
            mean monthly retail sales across months.
            Alternative Hypothesis: Controlling for differences between years, at least one month has 
            a significantly different mean retail sale level compared to other months.
            The Null Hypothesis and the Alternative Hypothesis are acceptable Hypothesiss becuase they 
            match the research question and are mutually exclusive. The Null Hypothesis assumes that there 
            is no effect or difference, while the Alternative Hypothesis suggests that there is an effect or 
            difference. 

            """)


if "stats_code" not in st.session_state:
    st.session_state.stats_code = None

if st.session_state.stats_code is None:
    plan = steps_stats_analysis()   # the AI-written plan shown above
    prompt = f"""
You are an expert Python data analyst.

Write executable Python code that carries out the statistical analysis plan below
on the data provided. Follow the plan: use the tests it names, in its order.

Research question: {RESEARCH_QUESTION}

<analysis_plan>
{plan}
</analysis_plan>

Data:
- A pandas DataFrame named `monthly_df` already exists. Do not load or create data.
- Columns: YEAR, MONTH, total_retail_sales, mean_item_retail_sales,
  median_item_retail_sales, item_rows, month_label, year_month.
- One row per year-month (about 27 rows). Many year-month combinations are
  missing, so the design is unbalanced. Overall sales levels differ by year.

Rules:
1. `monthly_df`, `pd`, `np`, `plt`, `sns`, `sm`
2. Store all numeric results in a dict named `results`, with clear keys
   (for example "primary_F", "primary_p", "shapiro_p", "log_primary_p").
   Values must be plain Python floats or strings, not model objects.
3. Store any ANOVA tables or post-hoc tables as DataFrames in a dict named `tables`.
4. Append every figure to a list named `figs`. Give each a title and axis labels.
5. Wrap each test in try/except. If a test fails, set its entry in `results`
   to a string starting with "FAILED:" and the error message, and continue.
6. Add a short comment above each section saying which step of the plan it implements.
7. Return ONLY Python code, no markdown fences, no explanation.
"""
    st.session_state.stats_code = extract_code(llm.invoke(prompt))

st.subheader("AI-Written Statistical Analysis Code")
st.code(st.session_state.stats_code, language="python")
st.markdown("""
**Handling decisions for AI Generated Code for Statistical Analysis**
The AI-generated code was accepted as it is appropriate for the data and the research question.
With a few small changes such as:
from 
    V[j, j] += (t_i - 1.0) / t_i
to 
    V[j, j] += (t_i - 1.0)
and from 
    V[j, j2] -= 1.0 / t_i
to
    V[j, j2] -= 1.0


""")


# the following code is the AI-generated statistical analysis code. More iformation can be found in ai_log5
# ai code start
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.multicomp import pairwise_tukeyhsd

# Initialize required output structures
results = {}
tables = {}
figs = []

# ---------------------------------------------------------
# Step 1: Data Preparation and Modeling Approach for Structural Data Problems
# ---------------------------------------------------------
try:
    monthly_df['MONTH_cat'] = monthly_df['MONTH'].astype(str)
    monthly_df['YEAR_cat'] = monthly_df['YEAR'].astype(str)
    results['n_observations'] = int(len(monthly_df))
    results['n_years'] = int(monthly_df['YEAR'].nunique())
    results['n_months'] = int(monthly_df['MONTH'].nunique())
except Exception as e:
    results['step1_prep'] = f"FAILED: {str(e)}"

# ---------------------------------------------------------
# Step 2: Primary Test: Two-Way Fixed-Effects Linear Regression (or Unbalanced Two-Way ANOVA)
# ---------------------------------------------------------
try:
    # Fit OLS Two-Way Fixed-Effects model controlling for baseline year differences
    fe_model = smf.ols('total_retail_sales ~ C(MONTH_cat) + C(YEAR_cat)', data=monthly_df).fit()
    
    # Unbalanced Two-Way ANOVA Table (Type 2 SS)
    anova_tbl = sm.stats.anova_lm(fe_model, typ=2)
    tables['anova_table'] = anova_tbl
    
    results['primary_F'] = float(anova_tbl.loc['C(MONTH_cat)', 'F'])
    results['primary_p'] = float(anova_tbl.loc['C(MONTH_cat)', 'PR(>F)'])
    results['year_effect_F'] = float(anova_tbl.loc['C(YEAR_cat)', 'F'])
    results['year_effect_p'] = float(anova_tbl.loc['C(YEAR_cat)', 'PR(>F)'])
    
    # Assumption Check 1: Normality of Residuals (Shapiro-Wilk)
    residuals = fe_model.resid
    shapiro_stat, shapiro_p = stats.shapiro(residuals)
    results['shapiro_stat'] = float(shapiro_stat)
    results['shapiro_p'] = float(shapiro_p)
    
    # Assumption Check 2: Homoscedasticity (Breusch-Pagan)
    bp_stat, bp_p, f_stat, f_p = het_breuschpagan(residuals, fe_model.model.exog)
    results['breusch_pagan_stat'] = float(bp_stat)
    results['breusch_pagan_p'] = float(bp_p)
    
    # Assumption Check 3: Independence (Durbin-Watson Autocorrelation)
    dw_stat = durbin_watson(residuals)
    results['durbin_watson'] = float(dw_stat)

    # Visualization 1: Monthly Distribution of Sales
    fig1, ax1 = plt.subplots(figsize=(10, 6))
    sns.boxplot(data=monthly_df, x='MONTH', y='total_retail_sales', ax=ax1, palette='Blues')
    sns.stripplot(data=monthly_df, x='MONTH', y='total_retail_sales', color='black', alpha=0.6, jitter=0.2, ax=ax1)
    ax1.set_title('Retail Sales of Alcoholic Beverages Across Months (Seasonal Pattern)')
    ax1.set_xlabel('Month')
    ax1.set_ylabel('Total Retail Sales ($)')
    figs.append(fig1)

    # Visualization 2: Q-Q Plot of Model Residuals
    fig2, ax2 = plt.subplots(figsize=(8, 6))
    sm.qqplot(residuals, line='s', ax=ax2)
    ax2.set_title('Q-Q Plot of Fixed-Effects Regression Residuals')
    ax2.set_xlabel('Theoretical Quantiles')
    ax2.set_ylabel('Sample Quantiles')
    figs.append(fig2)

except Exception as e:
    results['primary_test'] = f"FAILED: {str(e)}"

# ---------------------------------------------------------
# Step 3: Secondary/Robustness Test: Skillings-Mack Test (Non-Parametric Unbalanced Block Test)
# ---------------------------------------------------------
try:
    df_sm = monthly_df[['YEAR', 'MONTH', 'total_retail_sales']].dropna()
    months = sorted(df_sm['MONTH'].unique())
    k = len(months)
    month_idx = {m: i for i, m in enumerate(months)}
    
    A = np.zeros(k)
    V = np.zeros((k, k))
    
    for y, group in df_sm.groupby('YEAR'):
        t_i = len(group)
        if t_i < 2:
            continue
        w_i = np.sqrt(12.0 / (t_i + 1))
        ranks = stats.rankdata(group['total_retail_sales'])
        
        m_list = group['MONTH'].values
        for idx_in_g, m in enumerate(m_list):
            j = month_idx[m]
            r_ij = ranks[idx_in_g]
            A[j] += w_i * (r_ij - (t_i + 1) / 2.0)
            V[j, j] += (t_i - 1.0)
            for idx_in_g2, m2 in enumerate(m_list):
                if idx_in_g != idx_in_g2:
                    j2 = month_idx[m2]
                    V[j, j2] -= 1.0

    V_pinv = np.linalg.pinv(V)
    sm_stat = float(A.T @ V_pinv @ A)
    sm_df_val = k - 1
    sm_p = float(stats.chi2.sf(sm_stat, sm_df_val))
    
    results['skillings_mack_stat'] = sm_stat
    results['skillings_mack_df'] = int(sm_df_val)
    results['skillings_mack_p'] = sm_p

except Exception as e:
    results['skillings_mack_test'] = f"FAILED: {str(e)}"

# ---------------------------------------------------------
# Step 4: Post-Hoc Pairwise Comparisons (If Main Test is Significant)
# ---------------------------------------------------------
try:
    tukey_res = pairwise_tukeyhsd(endog=monthly_df['total_retail_sales'], groups=monthly_df['MONTH'], alpha=0.05)
    tukey_data = tukey_res._results_table.data
    tukey_df = pd.DataFrame(tukey_data[1:], columns=tukey_data[0])
    tables['post_hoc_tukey'] = tukey_df
    results['min_post_hoc_p_adj'] = float(tukey_df['p-adj'].min())
except Exception as e:
    results['post_hoc_test'] = f"FAILED: {str(e)}"

# ai code end

st.subheader("Statistical Analysis Results")

st.write("**Key results**")
results_df = pd.DataFrame(
    {"value": [str(v) for v in results.values()]},
    index=list(results.keys()),
)
st.dataframe(results_df)

# ANOVA table, Tukey table, etc.
for name, tbl in tables.items():
    st.write(f"**{name}**")
    st.dataframe(tbl)

# figures
for fig in figs:
    st.pyplot(fig)
    plt.close(fig)





# prompt = f"""
# You are an expert Python data analyst.

# Research question: {RESEARCH_QUESTION}

# Give:
# 1. One baseline machine learning model (e.g., Logistic Regression, Decision Tree, Linear Regression)
# 2. One more advanced model (e.g., Random Forest, XGBoost, LightGBM, Neural Networks)
# That fits the data and the research question. For each model, provide:
# - Model type and library to use
# - How to prepare the data for the model
# - Reasoning for why the model is appropriate
# - How to evaluate the model's performance (metrics, cross-validation, etc.)
# - Any hyperparameter tuning or feature engineering steps that should be considered.

# <analysis_plan>
# {plan}
# </analysis_plan>

# Data:


# Rules:

# """


# st.subheader("AI-Written Statistical Analysis Code")
# st.code(st.session_state.stats_code, language="python")


st.write("https://github.com/McGinnisss/405-Project-Jacob-McGinniss")

