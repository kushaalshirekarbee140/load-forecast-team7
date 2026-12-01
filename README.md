# Team 7 - Electrical Load Forecasting for a Campus Building

Linux-based Python pipeline on SIMULATED hourly load data: detects abnormal readings and forecasts the next 24 hours.

## Structure
data/ (dataset), scripts/ (Python + shell), logs/, reports/, config/, docs/

## Run
    pip3 install -r requirements.txt
    ./scripts/run_pipeline.sh

## Method
Generate data, flag readings over 3 sigma per hour and day type, clean, fit regression (weekday/weekend hourly profiles + temperature), compare with a same-hour-yesterday baseline using MAE, RMSE, MAPE.

## Results (7-day test)
Baseline MAE 20.69 kW, MAPE 22.12 %. Regression MAE 5.79 kW, MAPE 7.27 %.
