import streamlit as st
import pandas as pd
import json

import matplotlib.pyplot as plt
import seaborn as sns

from langchain_google_genai import ChatGoogleGenerativeAI

RESEARCH_QUESTION = (
    "During the period covered by this dataset, do retail sales of alcoholic beverages show "
    "consistent seasonal differences across months?"
)

llm = ChatGoogleGenerativeAI(model = "gemini-3.5-flash", temperature = 0.1)

st.title("AI-assistant Data Science Report")

st.markdown(f"**Research Question:** {RESEARCH_QUESTION}")

# Define alcoholic beverage categories
ALCOHOLIC_TYPES = ["WINE", "LIQUOR", "BEER", "KEGS"]
# Define month names
MONTH_NAMES = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
}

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

def parse_json_response(response):
    text = get_text(response).strip()
    text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(text)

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

    Only return JSON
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

# if "EDA_figure_code" not in st.session_state:
#     st.session_state.EDA_figure_code = None

# if st.session_state.EDA_figure_code is None:
#     prompt = f"""
#         You are an expert Python data visualization assistant.

#         Dataset Summary:
    
#         {summary}
        
#         Write clear, executable Python code using Matplotlib and Seaborn to create one figure containing exactly two subplots.

#         I will provide:
#         1. A pandas DataFrame named `data`
#         2. A JSON specification describing the two subplots

#         Requirements:
#         - Use `matplotlib.pyplot` and `seaborn`.
#         - Create exactly two subplots in one figure.
#         - Use only columns that exist in `data`. Do not invent column names or data.
#         - If a required column or setting is missing or invalid, add a short Python comment identifying the issue and use a reasonable fallback.

#         <json_specification>
#         [
#         {{
#             "plot_type": "scatterplot",
#             "columns": ["children", "label"],
#             }},
#         {{
#             "plot_type": "boxplot",
#             "columns": ["sex", "label"],
#             }}
#         ]
#         </json_specification>
#     """

#     response = llm.invoke(prompt)
#     st.session_state.EDA_figure_code = response.content

# st.subheader("AI Suggested Plot code")
# st.write(st.session_state.EDA_figure_code)


# # AI code execution

# # Create a dummy DataFrame for demonstration purposes,

# # Create a figure with two subplots
# fig, axes = plt.subplots(1, 2, figsize=(16, 6))
# fig.suptitle('Data Visualization', fontsize=16)

# # Subplot 1: scatterplot
# # Check if 'children' and 'label' columns exist
# if 'children' in data.columns and 'label' in data.columns:
#     sns.scatterplot(x='children', y='label', data=data, ax=axes[0])
#     axes[0].set_title('Scatter Plot of Children vs. Label')
#     axes[0].set_xlabel('Number of Children')
#     axes[0].set_ylabel('Label')
# else:
#     # Fallback if columns are missing
#     axes[0].text(0.5, 0.5, "Required columns 'children' or 'label' for scatterplot not found.",
#                 horizontalalignment='center', verticalalignment='center', transform=axes[0].transAxes)
#     axes[0].set_title('Scatter Plot (Columns Missing)')

# # Subplot 2: boxplot
# # Check if 'sex' and 'label' columns exist
# if 'sex' in data.columns and 'label' in data.columns:
#     sns.boxplot(x='sex', y='label', data=data, ax=axes[1])
#     axes[1].set_title('Box Plot of Label by Sex')
#     axes[1].set_xlabel('Sex')
#     axes[1].set_ylabel('Label')
# else:
#     # Fallback if columns are missing
#     axes[1].text(0.5, 0.5, "Required columns 'sex' or 'label' for boxplot not found.",
#                 horizontalalignment='center', verticalalignment='center', transform=axes[1].transAxes)
#     axes[1].set_title('Box Plot (Columns Missing)')

# plt.tight_layout(rect=[0, 0.03, 1, 0.95]) # Adjust layout to prevent title overlap
# # plt.show()

# st.pyplot(fig)


# @st.cache_data
# def steps_eda():
#     steps_eda = llm.invoke('What are the steps of EDA? Please provide a concise answer')
#     return steps_eda.content

# # sidebar
# with st.sidebar:
#     st.write('What are the steps of EDA')
#     st.write(steps_eda())