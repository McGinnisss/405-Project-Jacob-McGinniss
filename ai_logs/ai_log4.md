# Stats Analysis
# Prompt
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
## Output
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

# Decision

    ### Hypothesis
    The Null Hypothesis: There is no significant difference in mean retail 
    sales of alcoholic beverages across the months of the year 
    (i.e., monthly retail sales are equal across all months). 
    Alternative Hypothesis: There is a significant difference in mean retail 
    sales of alcoholic beverages across at least one month compared to the others, 
    indicating seasonality.
    The Null Hypothesis and the Alternative Hypothesis are acceptable Hypothesiss becuase they 
    match the research question and are mutually exclusive. The Null Hypothesis assumes that there 
    is no effect or difference, while the Alternative Hypothesis suggests that there is an effect or 
    difference. 