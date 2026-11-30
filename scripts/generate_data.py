"""Generate SIMULATED hourly electrical load data for a campus building."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# 90 days of hourly timestamps
ts = pd.date_range("2026-08-01 00:00", periods=90 * 24, freq="h")
hour = ts.hour.to_numpy()
dow = ts.dayofweek.to_numpy()   # 0 = Monday, 6 = Sunday
n = len(ts)

# Outdoor temperature (deg C): daily cycle, warmest around 15:00
temp = 28 + 4 * np.sin(2 * np.pi * (hour - 9) / 24) + rng.normal(0, 0.8, n)

# Occupancy (%): high in working hours, low at night, very low on weekends
occ = np.where((hour >= 8) & (hour <= 17), 85.0,
      np.where(((hour >= 6) & (hour < 8)) | ((hour > 17) & (hour <= 20)), 30.0, 5.0))
occ = np.where(dow >= 5, occ * 0.2, occ)
occ = np.clip(occ + rng.normal(0, 4, n), 0, 100)

# Load (kW) = base load + occupancy effect + cooling effect + noise
load = 40 + 1.5 * occ + 4.0 * (temp - 25) + rng.normal(0, 4, n)

# Inject abnormal conditions: 6 spikes and 4 missing readings
idx = rng.choice(n, size=10, replace=False)
load[idx[:6]] = load[idx[:6]] * 1.8
load[idx[6:]] = np.nan

df = pd.DataFrame({
    "timestamp": ts,
    "load_kw": np.round(load, 2),
    "temperature_c": np.round(temp, 1),
    "occupancy_pct": np.round(occ, 1),
})
df.to_csv("data/campus_load_simulated.csv", index=False)
print("Saved", len(df), "rows to data/campus_load_simulated.csv")
print("Missing load values:", int(df["load_kw"].isna().sum()))
print(df.describe().round(2))
