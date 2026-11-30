#!/bin/bash
# Run the full load-forecasting pipeline and log every step.
PROJECT="$HOME/load_forecast"
LOG="$PROJECT/logs/pipeline.log"
cd "$PROJECT" || exit 1
mkdir -p "$PROJECT/logs" "$PROJECT/reports"

echo "===== Pipeline started: $(date '+%Y-%m-%d %H:%M:%S') =====" >> "$LOG"

# Networking check: is the data source reachable?
if ping -c 1 -W 3 github.com > /dev/null 2>&1; then
    echo "NETWORK: data source reachable" >> "$LOG"
else
    echo "NETWORK: data source NOT reachable (using local dataset)" >> "$LOG"
fi

# Run each stage; stop if one fails
for step in generate_data.py detect_anomalies.py forecast.py run_tests.py; do
    if python3 "scripts/$step" >> "$LOG" 2>&1; then
        echo "OK: $step" >> "$LOG"
    else
        echo "FAILED: $step" >> "$LOG"
        exit 1
    fi
done

echo "===== Pipeline finished: $(date '+%Y-%m-%d %H:%M:%S') =====" >> "$LOG"
