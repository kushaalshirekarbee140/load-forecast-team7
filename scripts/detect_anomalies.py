"""Detect abnormal load readings: missing values and spikes/dips (> 3 sigma)."""
import pandas as pd

df = pd.read_csv("data/campus_load_simulated.csv", parse_dates=["timestamp"])
df["hour"] = df["timestamp"].dt.hour
df["weekend"] = df["timestamp"].dt.dayofweek >= 5

# z-score of each reading versus the same hour on the same day type
grp = df.groupby(["hour", "weekend"])["load_kw"]
df["z"] = (df["load_kw"] - grp.transform("mean")) / grp.transform("std")

lines = []
for _, r in df.iterrows():
    if pd.isna(r["load_kw"]):
        lines.append(f"{r['timestamp']} MISSING load_kw=NaN")
    elif r["z"] > 3:
        lines.append(f"{r['timestamp']} SPIKE load_kw={r['load_kw']} z={r['z']:.1f}")
    elif r["z"] < -3:
        lines.append(f"{r['timestamp']} DIP load_kw={r['load_kw']} z={r['z']:.1f}")

with open("logs/anomalies.log", "w") as f:
    f.write("\n".join(lines) + "\n")

print("Anomalies found:", len(lines))
