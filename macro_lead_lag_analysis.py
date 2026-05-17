import datetime
import matplotlib.pyplot as plt
import pandas as pd
import pandas_datareader.data as web

# ==============================================================================
# 1. DATA ACQUISITION
# ==============================================================================
# Define the macroeconomic tickers from FRED
# DGNOXO: Durable Goods New Orders (Excluding Transportation)
# GDPC1: Real Gross Domestic Product (Coincident)
# JTSJOL: Job Openings: Total Nonfarm (Lagging)

tickers = {
    "Durable_Goods": "ADXTNO",
    "GDP": "GDPC1",
    "Job_Openings": "JTSJOL",
}

# Define trailing 5-year window matching the Bloomberg timeframe
end_date = datetime.date(2026, 3, 31)
start_date = datetime.date(2021, 7, 31)


def fetch_macro_data(ticker_dict, start, end):
    """Pulls macroeconomic indicators from the FRED API and aggregates them into a DataFrame."""
    df_list = []
    for name, ticker in ticker_dict.items():
        print(f"Fetching {ticker}...")
        try:
            data = web.DataReader(ticker, "fred", start, end)
            data.columns = [name]
            df_list.append(data)
        except Exception as e:
            print(f"Error fetching {ticker}: {e}")
            raise

    # Merge dataframes along the date axis
    merged_df = pd.concat(df_list, axis=1)
    # Resample to monthly to smooth out disparate reporting intervals
    return merged_df.resample("ME").ffill()


print("Fetching macroeconomic data from FRED API...")
macro_data = fetch_macro_data(tickers, start_date, end_date)

# ==============================================================================
# 2. DATA SIGNAL TRANSFORMATION (YoY Normalization)
# ==============================================================================
# To analyze cyclical signals accurately, calculate Year-over-Year (YoY) % changes
# This removes seasonal volatility and normalizes distinct units.

processed_signals = pd.DataFrame(index=macro_data.index)

# Durable goods is reported monthly, calculate 12-month trailing change
processed_signals["Durable_Goods_YoY"] = (
    macro_data["Durable_Goods"].pct_change(periods=12, fill_method=None) * 100
)

# GDP is reported quarterly. Forward fill then calculate 12-month change
processed_signals["GDP_YoY"] = macro_data["GDP"].pct_change(periods=12, fill_method=None) * 100

# Job openings is reported monthly, calculate 12-month trailing change
processed_signals["Job_Openings_YoY"] = (
    macro_data["Job_Openings"].pct_change(periods=12, fill_method=None) * 100
)

# Drop NaN rows resulting from the trailing transformations
processed_signals.dropna(inplace=True)

# ==============================================================================
# 3. SIGNAL VISUALIZATION (Dual-Axis Macro Model)
# ==============================================================================
fig, ax1 = plt.subplots(figsize=(14, 7), facecolor="#111111")
ax1.set_facecolor("#111111")

# Plot Leading and Coincident Indicators on the Left Axis (Y1)
line1 = ax1.plot(
    processed_signals.index,
    processed_signals["Durable_Goods_YoY"],
    color="#FFFFFF",
    linewidth=2,
    label="US Durable Goods New Orders YoY (Leading)",
)
line2 = ax1.plot(
    processed_signals.index,
    processed_signals["GDP_YoY"],
    color="#0077FF",
    linewidth=2,
    label="US Real GDP Growth YoY (Coincident)",
)

ax1.set_ylabel("Growth Rate (%) [Durable Goods & GDP]", color="#FFFFFF", fontsize=12)
ax1.tick_params(colors="#FFFFFF")
ax1.grid(True, color="#333333", linestyle="--", alpha=0.5)

# Instantiate a secondary axis for the Lagging Labor Signal (Y2)
ax2 = ax1.twinx()
line3 = ax2.plot(
    processed_signals.index,
    processed_signals["Job_Openings_YoY"],
    color="#BA55D3",
    linewidth=2,
    linestyle="-.",
    label="JOLTS Total Job Openings YoY (Lagging)",
)
ax2.set_ylabel("Labor Demand Growth (%) [JOLTS]", color="#BA55D3", fontsize=12)
ax2.tick_params(colors="#BA55D3")

# Consolidate legends across distinct axes
lines = line1 + line2 + line3
labels = [l.get_label() for l in lines]
ax1.legend(
    lines,
    labels,
    loc="upper right",
    facecolor="#222222",
    edgecolor="none",
    labelcolor="#FFFFFF",
)

plt.title(
    "Business Cycle Signaling Engine: Leading vs Coincident vs Lagging Indicators",
    color="#FFFFFF",
    fontsize=14,
    pad=20,
    weight="bold",
)

# Save visualization matrix to disk for documentation linkage
plt.tight_layout()
plt.savefig("macro_signal_matrix.png", facecolor=fig.get_facecolor(), edgecolor="none")
print("Signal analysis complete. Visualization output saved as 'macro_signal_matrix.png'.")
