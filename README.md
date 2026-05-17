# Business Cycle Signaling Engine: Macro Lead-Lag Modeling

An end-to-end quantitative data pipeline designed to ingest, process, and map macroeconomic indicators from the Federal Reserve (FRED) API to visually model the distinct structural phases of the US business cycle.

## Core Structural Logic
This engine tracks the relationship between consumer investment behaviors and resultant economic output vectors by isolating three distinct forms of economic data:
* **Leading Indicator (White):** `US Durable Goods New Orders (ex. Transportation)`. Capital investments in long-horizon goods serve as a leading proxy for business and consumer sentiment shifts.
* **Coincident Indicator (Blue):** `US Real GDP Growth`. Captures systemic operational activity happening in real-time.
* **Lagging Indicator (Purple):** `JOLTS Total Job Openings`. Labor markets react systematically with a multi-month lag as corporations scale back or implement hiring surges only *after* cyclical output shifts solidify.

## Methodology & Math
To strip out raw scale disparities (e.g., billions in GDP vs. nominal worker counts) and seasonal variance, the pipeline transforms the raw values into standardized Year-over-Year growth rates:

$$\text{YoY \% Change} = \left( \frac{X_t}{X_{t-12}} - 1 \right) \times 100$$

Data is uniformly aligned along a monthly rolling time-series framework using forward-fill data imputation to account for quarterly vs. monthly discrepancies.

## Pipeline Requirements
To run the model and fetch the data from the FRED API, install the necessary dependencies:

```bash
pip install -r requirements.txt
```

Then, run the data pipeline:
```bash
python macro_lead_lag_analysis.py
```

This will fetch the data and output `macro_signal_matrix.png`.

## Visual Output
![Macro Signal Matrix](macro_signal_matrix.png)
