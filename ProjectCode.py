import streamlit as st
import pandas as pd

import matplotlib.pyplot as plt
import seaborn as sns

from langchain_google_genai import ChatGoogleGenerativeAI

RESEARCH_QUESTION = (
    "During the period covered by this dataset, do retail sales of alcoholic beverages show "
    "consistent seasonal differences across months?"
)

llm = ChatGoogleGenerativeAI(model = "gemini-2.5-flash", temperature = 0.1)

st.title("AI-assistant Data Scienece Report")

st.write("Example of something")

# cleans the currency column by removing commas and converting to numeric
def clean_currency_col(series: pd.Series):
    cleaned = (
        series.astype(str)
        .str.strip()
        .str.replace(",", "", regex=False)
        .str.replace(r"^\((.*)\)$", r"-\1", regex=True)
    )
    cleaned = cleaned.where(~series.isna(), other=None)
    return pd.to_numeric(cleaned, errors="coerce")


@st.cache_data
def load_data(file):
    df = pd.read_csv(file)
    for col in ["RETAIL SALES", "RETAIL TRANSFERS", "WAREHOUSE SALES"]:
        if col in df.columns:
            df[col] = clean_currency_col(df[col])
    return df


# Define alcoholic beverage categories
ALCOHOLIC_TYPES = ["WINE", "LIQUOR", "BEER"]
# filter the dataset to include only alcoholic beverage types and aggregate sales by year and month
@st.cache_data
def build_monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    required_cols = {"YEAR", "MONTH", "RETAIL SALES", "ITEM TYPE"}
    if not required_cols.issubset(df.columns):
        return pd.DataFrame()

    item_types = df["ITEM TYPE"].astype(str).str.strip().str.upper()
    filtered_df = df[df["ITEM TYPE"].notna() & item_types.isin(ALCOHOLIC_TYPES)]

    return (
        filtered_df.groupby(["YEAR", "MONTH"], as_index=False)
        .agg(
            total_retail_sales=("RETAIL SALES", "sum"),
            mean_item_retail_sales=("RETAIL SALES", "mean"),
            median_item_retail_sales=("RETAIL SALES", "median"),
            item_rows=("RETAIL SALES", "count"),
        )
        .sort_values(["YEAR", "MONTH"])
    )


upload_file = st.file_uploader(
    "Upload your CSV dataset",
    max_upload_size=150,
    type="csv"
)


# Example 
if upload_file is not None:
    data = load_data(upload_file)


    st.subheader("Data Overview")
    # print the header
    st.dataframe(data.head())


    summary = f"""
    Dataset Shape:
    {data.shape}

    Columns:
    {data.dtypes}

    Missing Values:
    {data.isnull().sum()}

    Basic Statistics:
    {data.describe(include='all').transpose()}



    """


    if "overview" not in st.session_state:
        #st.session_state.overview = [] Thes list is not None 
        st.session_state.overview = None


    if st.session_state.overview is None: 
        prompt = f"""
        You are a data analyst

        Analyze the following dataset summary and give:
        1. Data quality assement
        2. Key insights
        3. Possible use cases

        Dataset:
        {summary}
        """

        response = llm.invoke(prompt)

        st.session_state.overview = response.content

    st.subheader("AI Analysis Overview")
    st.write(st.session_state.overview)



    st.header("Date Cleaning")
    # the stratage for how to clean the data goes here as well

    if "EDA_figure" not in st.session_state:
        st.session_state.EDA_figure = None

    if st.session_state.EDA_figure is None:
        prompt = f"""
        You are a data analyst

        Dataset Summary:
        {summary}

        Research Question
        please return a JSON object describing which EDA plots should be generated
        For each plot, please provide the following information:
        - plot_type
        - columns
        - reason

        only return JSON
        """ 
# to add



    if "EDA_figure" not in st.session_state:
        st.session_state.EDA_figure = None

    if st.session_state.EDA_figure is None:

        prompt = f"""
        You are a data analyst.

        Dataset Summary:

        {summary}
        
        My research question is which attribute has the strongest association with the label.
        Please return a JASON object describing which EDA plots should be generated.

        For each plot, include:
        - plot_type
        - columns
        - reason

        Only return JSON
    """
        response = llm.invoke(prompt)
        st.session_state.EDA_figure = response.content

    st.subheader("AI Suggested Plot")
    st.write(st.session_state.EDA_figure)

    if "EDA_figure_code" not in st.session_state:
        st.session_state.EDA_figure_code = None

    if st.session_state.EDA_figure_code is None:
        prompt = f"""
            You are an expert Python data visualization assistant.

            Dataset Summary:
        
            {summary}
            
            Write clear, executable Python code using Matplotlib and Seaborn to create one figure containing exactly two subplots.

            I will provide:
            1. A pandas DataFrame named `data`
            2. A JSON specification describing the two subplots

            Requirements:
            - Use `matplotlib.pyplot` and `seaborn`.
            - Create exactly two subplots in one figure.
            - Use only columns that exist in `data`. Do not invent column names or data.
            - If a required column or setting is missing or invalid, add a short Python comment identifying the issue and use a reasonable fallback.

            <json_specification>
            [
            {{
                "plot_type": "scatterplot",
                "columns": ["children", "label"],
                }},
            {{
                "plot_type": "boxplot",
                "columns": ["sex", "label"],
                }}
            ]
            </json_specification>
        """

        response = llm.invoke(prompt)
        st.session_state.EDA_figure_code = response.content

    st.subheader("AI Suggested Plot code")
    st.write(st.session_state.EDA_figure_code)


    # AI code execution

    # Create a dummy DataFrame for demonstration purposes,

    # Create a figure with two subplots
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle('Data Visualization', fontsize=16)

    # Subplot 1: scatterplot
    # Check if 'children' and 'label' columns exist
    if 'children' in data.columns and 'label' in data.columns:
        sns.scatterplot(x='children', y='label', data=data, ax=axes[0])
        axes[0].set_title('Scatter Plot of Children vs. Label')
        axes[0].set_xlabel('Number of Children')
        axes[0].set_ylabel('Label')
    else:
        # Fallback if columns are missing
        axes[0].text(0.5, 0.5, "Required columns 'children' or 'label' for scatterplot not found.",
                    horizontalalignment='center', verticalalignment='center', transform=axes[0].transAxes)
        axes[0].set_title('Scatter Plot (Columns Missing)')

    # Subplot 2: boxplot
    # Check if 'sex' and 'label' columns exist
    if 'sex' in data.columns and 'label' in data.columns:
        sns.boxplot(x='sex', y='label', data=data, ax=axes[1])
        axes[1].set_title('Box Plot of Label by Sex')
        axes[1].set_xlabel('Sex')
        axes[1].set_ylabel('Label')
    else:
        # Fallback if columns are missing
        axes[1].text(0.5, 0.5, "Required columns 'sex' or 'label' for boxplot not found.",
                    horizontalalignment='center', verticalalignment='center', transform=axes[1].transAxes)
        axes[1].set_title('Box Plot (Columns Missing)')

    plt.tight_layout(rect=[0, 0.03, 1, 0.95]) # Adjust layout to prevent title overlap
    # plt.show()

    st.pyplot(fig)


    @st.cache_data
    def steps_eda():
        steps_eda = llm.invoke('What are the steps of EDA? Please provide a concise answer')
        return steps_eda.content

    # sidebar
    with st.sidebar:
        st.write('What are the steps of EDA')
        st.write(steps_eda())