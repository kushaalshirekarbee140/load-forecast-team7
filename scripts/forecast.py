"""Short-term load forecasting: baseline vs linear regression (SIMULATED data)."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

df = pd.read_csv("data/campus_load_simulated.csv", parse_dates=["timestamp"])
df["hour"] = df["timestamp"].dt.hour
df["weekend"] = (df["timestamp"].dt.day_of_week >= 5).astype(int)

# ---- Cleaning: remove spikes/dips (|z| > 3), then fill gaps by interpolation
grp = df.groupby(["hour", "weekend"])["load_kw"]
z = (df["load_kw"] - grp.transform("mean")) / grp.transform("std")
df.loc[z.abs() > 3, "load_kw"] = np.nan
df["load_kw"] = df["load_kw"].interpolate()

def make_features(d):
    # separate hourly profile for weekdays and weekends (48 profiles) + temperature
    slot = d["hour"] + 24 * d["weekend"]
    f = pd.get_dummies(slot, prefix="s").reindex(
        columns=[f"s_{i}" for i in range(48)], fill_value=0).astype(float)
    f["temperature_c"] = d["temperature_c"]
    return f

# ---- Train / test split: last 7 days (168 h) are the test set
split = len(df) - 168
X = make_features(df)
y = df["load_kw"]
model = LinearRegression().fit(X.iloc[:split], y.iloc[:split])
pred_reg = model.predict(X.iloc[split:])
pred_base = y.shift(24).iloc[split:].to_numpy()   # same hour yesterday
actual = y.iloc[split:].to_numpy()

def metrics(a, p):
    mae = np.mean(np.abs(a - p))
    rmse = np.sqrt(np.mean((a - p) ** 2))
    mape = np.mean(np.abs((a - p) / a)) * 100
    return mae, rmse, mape

rows = [("Baseline (same hour yesterday)",) + metrics(actual, pred_base),
        ("Linear regression",) + metrics(actual, pred_reg)]
report = "Model | MAE (kW) | RMSE (kW) | MAPE (%)\n"
for name, mae, rmse, mape in rows:
    report += f"{name} | {mae:.2f} | {rmse:.2f} | {mape:.2f}\n"
print(report)
with open("reports/metrics.txt", "w") as f:
    f.write(report)

# ---- Forecast next 24 hours (assumes tomorrow's temperature = today's)
start = df["timestamp"].iloc[-1] + pd.Timedelta(hours=1)
fut = pd.DataFrame({"timestamp": pd.date_range(start, periods=24, freq="h")})
fut["hour"] = fut["timestamp"].dt.hour
fut["weekend"] = (fut["timestamp"].dt.day_of_week >= 5).astype(int)
fut["temperature_c"] = df["temperature_c"].iloc[-24:].to_numpy()
fut["forecast_kw"] = np.round(model.predict(make_features(fut)), 2)
fut[["timestamp", "forecast_kw"]].to_csv("reports/forecast_next_24h.csv", index=False)
print("Next-24h forecast saved. Peak:", fut["forecast_kw"].max(), "kW")

# ---- Plots
t = df["timestamp"].iloc[split:]
plt.figure(figsize=(11, 4))
plt.plot(t, actual, label="Actual")
plt.plot(t, pred_reg, label="Regression")
plt.plot(t, pred_base, label="Baseline", alpha=0.6)
plt.ylabel("Load (kW)"); plt.title("Test week: actual vs forecast (simulated data)")
plt.legend(); plt.tight_layout(); plt.savefig("reports/test_week_forecast.png", dpi=150)

plt.figure(figsize=(8, 4))
plt.plot(fut["timestamp"], fut["forecast_kw"], marker="o")
plt.ylabel("Load (kW)"); plt.title("Next 24 h forecast")
plt.tight_layout(); plt.savefig("reports/next_24h_forecast.png", dpi=150)
