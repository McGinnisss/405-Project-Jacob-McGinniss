# Old prompt
    You are an expert Python data visualization assistant.

    Write executable Python code using Matplotlib and Seaborn that creates ONE figure
    with one subplot per plot in the JSON specification below.

    Rules:
    1. A pandas DataFrame named `monthly_df` already exists. Do not load or create data.
    2. Its only columns are: YEAR, MONTH, total_retail_sales, mean_item_retail_sales,
    item_rows, month_label, year_month.
    3. `plt`, `sns`, and `pd` are already imported. Do not import anything.
    4. Use only those columns. If a spec uses a column that is not in the list,
    substitute the closest valid column and add a short comment saying so.
    5. Give every subplot a title and axis labels.
    6. Assign the figure to a variable named `fig`. Do not call plt.show() or any st.* function.
    7. Return ONLY Python code, no markdown fences, no explanation.

    <json_specification>
    {spec}
    </json_specification>

## Old Response
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Plot 1: Line Chart
    # Substituted 'RETAIL SALES' with 'total_retail_sales'
    sns.lineplot(data=monthly_df, x='MONTH', y='total_retail_sales', hue='YEAR', ax=axes[0, 0])
    axes[0, 0].set_title('Month-over-Month Retail Sales Trajectories by Year')
    axes[0, 0].set_xlabel('Month')
    axes[0, 0].set_ylabel('Total Retail Sales')

    # Plot 2: Box Plot
    # Substituted 'RETAIL SALES' with 'total_retail_sales'
    sns.boxplot(data=monthly_df, x='MONTH', y='total_retail_sales', ax=axes[0, 1])
    axes[0, 1].set_title('Distribution of Monthly Retail Sales')
    axes[0, 1].set_xlabel('Month')
    axes[0, 1].set_ylabel('Total Retail Sales')

    # Plot 3: Heatmap
    # Substituted 'RETAIL SALES' with 'total_retail_sales'
    heatmap_df = monthly_df.pivot(index='YEAR', columns='MONTH', values='total_retail_sales')
    sns.heatmap(heatmap_df, cmap='viridis', ax=axes[1, 0], cbar_kws={'label': 'Total Retail Sales'})
    axes[1, 0].set_title('Year vs Month Retail Sales Heatmap')
    axes[1, 0].set_xlabel('Month')
    axes[1, 0].set_ylabel('Year')

    # Plot 4: Bar Chart
    # Substituted 'RETAIL SALES' with 'total_retail_sales' and 'ITEM TYPE' with 'YEAR' (since item category column is unavailable)
    sns.barplot(data=monthly_df, x='MONTH', y='total_retail_sales', hue='YEAR', ax=axes[1, 1])
    axes[1, 1].set_title('Monthly Retail Sales Breakdown by Year')
    axes[1, 1].set_xlabel('Month')
    axes[1, 1].set_ylabel('Total Retail Sales')

    plt.tight_layout()

# Reason for Change
The code provided had all of the plots and graphs in a box that made the veiw cluterd

# New prompt 3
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



## New Response
    AI Suggested Plot code
    figs = []

    # Plot 1: Line plot of monthly retail sales trajectories by year
    # Substituted 'RETAIL SALES' with 'total_retail_sales'
    fig1, ax1 = plt.subplots(figsize=(10, 6))
    sns.lineplot(data=monthly_df, x='MONTH', y='total_retail_sales', hue='YEAR', marker='o', ax=ax1)
    ax1.set_title('Monthly Retail Sales Trajectories by Year')
    ax1.set_xlabel('Month')
    ax1.set_ylabel('Total Retail Sales')
    figs.append(fig1)

    # Plot 2: Boxplot of monthly retail sales
    # Substituted 'RETAIL SALES' with 'total_retail_sales'
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    sns.boxplot(data=monthly_df, x='MONTH', y='total_retail_sales', ax=ax2)
    ax2.set_title('Distribution of Monthly Retail Sales Across Years')
    ax2.set_xlabel('Month')
    ax2.set_ylabel('Total Retail Sales')
    figs.append(fig2)

    # Plot 3: Heatmap of total retail sales across year-month combinations
    # Substituted 'RETAIL SALES' with 'total_retail_sales'
    fig3, ax3 = plt.subplots(figsize=(10, 6))
    heatmap_df = monthly_df.pivot(index='YEAR', columns='MONTH', values='total_retail_sales')
    sns.heatmap(heatmap_df, cmap='Blues', ax=ax3)
    ax3.set_title('Total Retail Sales Intensity Heatmap')
    ax3.set_xlabel('Month')
    ax3.set_ylabel('Year')
    figs.append(fig3)

    # Plot 4: Barplot comparing monthly retail sales
    # Substituted 'RETAIL SALES' with 'total_retail_sales' and 'ITEM TYPE' with 'mean_item_retail_sales'
    fig4, ax4 = plt.subplots(figsize=(10, 6))
    sns.barplot(data=monthly_df, x='MONTH', y='total_retail_sales', ax=ax4)
    ax4.set_title('Average Total Retail Sales by Month')
    ax4.set_xlabel('Month')
    ax4.set_ylabel('Total Retail Sales')
    figs.append(fig4)
