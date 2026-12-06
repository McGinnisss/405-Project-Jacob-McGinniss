import streamlit as st
import pandas as pd
import json
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from langchain_google_genai import ChatGoogleGenerativeAI

RESEARCH_QUESTION = (
    "During the period covered by this dataset, do retail sales of alcoholic beverages show "
    "consistent seasonal differences across months?"
)

primary = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash", temperature=0.1, max_retries=6, timeout=90
)
backup = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", temperature=0.1, max_retries=3, timeout=90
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
    for col in ["RETAIL SALES", "RETAIL TRANSFERS", "WAREHOUSE SALES"]:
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

def build_compact_summary(df: pd.DataFrame, alc_df: pd.DataFrame, monthly_df: pd.DataFrame):
    numeric_cols = [c for c in ["RETAIL SALES", "RETAIL TRANSFERS", "WAREHOUSE SALES"] if c in alc_df.columns]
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


st.subheader("Data Overview")
# print the header
st.dataframe(data.head())

st.subheader("Descriptive Statistics")

alc_data = filter_alcoholic(data)
monthly_df = build_monthly_sales(data)
summary = build_compact_summary(data, alc_data, monthly_df)

stats_cols = ["total_retail_sales", "mean_item_retail_sales", "median_item_retail_sales", "item_rows"]
st.write("**All alcoholic sales, monthly totals**")
st.dataframe(monthly_df[stats_cols].describe().round(2))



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



# st.header("Date Cleaning")
# the stratage for how to clean the data goes here as well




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


@st.cache_data
def steps_eda():
    return get_text(llm.invoke("What are the steps of EDA? Please provide a concise answer"))









st.write("https://github.com/McGinnisss/405-Project-Jacob-McGinniss")