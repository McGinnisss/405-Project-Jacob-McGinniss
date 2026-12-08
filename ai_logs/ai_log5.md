# Prompt 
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


# Output that was used as input
        in {plan}
## Steps of a Formal Statistical Analysis
To determine whether retail sales of alcoholic beverages show consistent seasonal differences across months, the statistical analysis must account for the panel structure of the data, year-to-year baseline sales differences, and missing month-year observations.

Here is the step-by-step plan for the formal statistical analysis:

## 1. Data Preparation and Modeling Approach for Structural Data Problems

* Addressing Baseline Year Differences (Problem 2): Overall sales vary by year (e.g., 2017 baseline vs. 2026 baseline). To prevent mistaking year-over-year growth or decline for seasonal monthly variation, `YEAR` must be included as a control variable (blocking factor or fixed/random effect).
* Addressing Missing Months and Uncomplete Years (Problem 1): Because several years are missing entirely or contain only a subset of months (yielding an unbalanced panel of 27 monthly observations), standard repeated-measures ANOVA (which requires complete blocks) cannot be directly applied. Instead, a Fixed-Effects Regression / Linear Mixed-Effects Model or an Unbalanced Block Non-Parametric Test (Skillings-Mack Test) must be used.

## 2. Primary Test: Two-Way Fixed-Effects Linear Regression (or Unbalanced Two-Way ANOVA)

- **Null Hypothesis ($H_0$):** Controlling for differences between years, there is no difference in mean monthly retail sales across months ($\mu_{\text{Jan}} = \mu_{\text{Feb}} = \cdots = \mu_{\text{Dec}}$).
- **Alternative Hypothesis ($H_a$):** Controlling for differences between years, at least one month has a significantly different mean retail sale level compared to other months.

**Assumption Checks:**

- **Normality of Residuals:** Model residuals should be normally distributed (checked via Shapiro-Wilk test or Q-Q plot). *Note: The provided dataset summary does not contain residual values, so this assumption cannot be verified prior to fitting the model.*
- **Homoscedasticity:** Constant variance of residuals across months and fitted values (checked via Breusch-Pagan or White test). *Note: The summary lacks sufficient information to evaluate this directly.*
- **Independence:** Residuals should not exhibit autocorrelation across sequential months (checked via Durbin-Watson test).

**The Test:** An $F$-test on the MONTH coefficient vector within an ordinary least squares (OLS) fixed-effects model:

$$
\text{Retail Sales} = \beta_0 + \sum_{m=2}^{12} \beta_m \cdot I(\text{MONTH}=m) + \sum_{y} \gamma_y \cdot I(\text{YEAR}=y) + \epsilon
$$

**Why Appropriate:**

- Including YEAR dummy variables ($\gamma_y$) isolates and absorbs annual baseline shifts, ensuring that estimated month parameters ($\beta_m$) purely reflect seasonal deviations.
- OLS regression naturally accommodates unbalanced designs and missing month-year pairs without dropping valid observations.

## 3. Secondary/Robustness Test: Skillings–Mack Test (Non-Parametric Unbalanced Block Test)

If residual normality or homoscedasticity assumptions are violated in Step 2:

- **Null Hypothesis ($H_0$):** Controlling for year blocks, the distribution of retail sales is identical across all 12 months.
- **Alternative Hypothesis ($H_a$):** Controlling for year blocks, retail sales systematically differ in rank/level for at least one month.

**Assumption Checks:**

- Observations across different years (blocks) are mutually independent.
- The ordinal ranking of monthly sales within available years is meaningful.

**The Test:** The Skillings–Mack test, which generalizes the Friedman rank-sum test to incomplete block designs with missing observations.

**Why Appropriate:**

- The standard Friedman test fails when blocks have missing data (e.g., 2017 lacking Jan–May). The Skillings–Mack test accounts for missing month-year combinations while holding year effects constant by ranking sales relative to available months within the same year.
- It requires no distributional assumptions regarding normality.

## 4. Post-Hoc Pairwise Comparisons (If Main Test is Significant)

If the overall $F$-test (or Skillings-Mack test) yields $p < 0.05$, perform post-hoc testing to identify specific month-to-month seasonal patterns (e.g., comparing December peak sales against other months):

- **Null Hypothesis ($H_0$):** $\mu_{\text{Month }A} - \mu_{\text{Month }B} = 0$ for month pair $(A, B)$, adjusted for year effects.
- **Alternative Hypothesis ($H_a$):** $\mu_{\text{Month }A} - \mu_{\text{Month }B} \neq 0$.
- **Assumption Checks:** Same as Step 2 (residual normality and homoscedasticity).
- **The Test:** Pairwise marginal mean comparisons using Tukey's Honestly Significant Difference (HSD) or Bonferroni-adjusted $t$-tests (or Nemenyi test for non-parametric).
- **Why Appropriate:** Controls the family-wise error rate (Type I error) across the 66 possible pairwise monthly comparisons while isolating which specific months drive seasonal differences.




# Output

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
            V[j, j] += (t_i - 1.0) / t_i
            for idx_in_g2, m2 in enumerate(m_list):
                if idx_in_g != idx_in_g2:
                    j2 = month_idx[m2]
                    V[j, j2] -= 1.0 / t_i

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


# Changes

from 
    V[j, j] += (t_i - 1.0) / t_i
to 
    V[j, j] += (t_i - 1.0)
from 
    V[j, j2] -= 1.0 / t_i
to
    V[j, j2] -= 1.0

## Reason
To correct the formula
