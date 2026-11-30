"""Automated test table: normal, boundary and abnormal cases (SIMULATED data)."""
import pandas as pd

df = pd.read_csv("data/campus_load_simulated.csv")
log = open("logs/anomalies.log").read().splitlines()
fc = pd.read_csv("reports/forecast_next_24h.csv")
plog = open("logs/pipeline.log").read()
real_fail = sum(l.startswith("FAILED:") for l in plog.splitlines())

metrics = {}
for line in open("reports/metrics.txt").read().splitlines()[1:]:
    p = [x.strip() for x in line.split("|")]
    metrics[p[0]] = [float(x) for x in p[1:]]
reg = metrics["Linear regression"]
base = [v for k, v in metrics.items() if k.startswith("Baseline")][0]

n_missing = int(df["load_kw"].isna().sum())
n_missing_logged = sum("MISSING" in l for l in log)
n_spikes = sum("SPIKE" in l for l in log)
max_load = df["load_kw"].max()

tests = [
    ("T1", "Normal", "Dataset row count (90 days x 24 h)", "2160", str(len(df)), len(df) == 2160),
    ("T2", "Normal", "Required columns present", "4 columns",
     f"{len(df.columns)} columns",
     list(df.columns) == ["timestamp", "load_kw", "temperature_c", "occupancy_pct"]),
    ("T3", "Normal", "Forecast has 24 hourly values", "24", str(len(fc)), len(fc) == 24),
    ("T4", "Boundary", "Occupancy within 0-100 %", "0 to 100",
     f"{df['occupancy_pct'].min()} to {df['occupancy_pct'].max()}",
     df["occupancy_pct"].between(0, 100).all()),
    ("T5", "Boundary", "Forecast positive and below 1.2 x historical max", f"0 to {1.2*max_load:.0f} kW",
     f"{fc['forecast_kw'].min():.0f} to {fc['forecast_kw'].max():.0f} kW",
     fc["forecast_kw"].between(0, 1.2 * max_load).all()),
    ("T6", "Abnormal", "All missing readings are logged", f"{n_missing} MISSING lines",
     f"{n_missing_logged} MISSING lines", n_missing == n_missing_logged),
    ("T7", "Abnormal", "Injected spikes (6) are detected", ">= 5 SPIKE lines",
     f"{n_spikes} SPIKE lines", n_spikes >= 5),
    ("T8", "Accuracy", "Regression MAPE below 10 %", "< 10 %", f"{reg[2]:.2f} %", reg[2] < 10),
    ("T9", "Accuracy", "Regression MAE lower than baseline", f"< {base[0]:.2f} kW",
     f"{reg[0]:.2f} kW", reg[0] < base[0]),
    ("T10", "Automation", "No failed step in pipeline log", "0 FAILED", f"{real_fail} FAILED",
     real_fail == 0),
]

out = "ID | Type | Test case | Expected | Obtained | Result\n"
for t in tests:
    out += f"{t[0]} | {t[1]} | {t[2]} | {t[3]} | {t[4]} | {'PASS' if t[5] else 'FAIL'}\n"
passed = sum(t[5] for t in tests)
out += f"\n{passed}/{len(tests)} tests passed\n"
print(out)
open("reports/test_results.txt", "w").write(out)
