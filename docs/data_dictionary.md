# Data Dictionary (SIMULATED data)

| Field | Unit | Meaning | Source | Range |
|---|---|---|---|---|
| timestamp | date-time | Hour of reading | Simulated | 2026-08-01 to 2026-10-29 |
| load_kw | kW | Building electrical demand | Simulated | about 23 to 217 |
| temperature_c | deg C | Outdoor temperature | Simulated | about 23 to 33 |
| occupancy_pct | % | Share of building in use | Simulated | 0 to 100 |

Size: 2160 hourly rows (90 days). Data quality: 6 injected spikes and 4 missing values;
spikes are detected by a 3-sigma rule per hour and day type, gaps are filled by interpolation.
