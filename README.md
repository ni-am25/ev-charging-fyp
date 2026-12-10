# AI-Driven EV Charging Station Recommendation: Availability Prediction Pilot

Final Year Project (Part A), Bachelor of Computer Engineering (Artificial Intelligence), UCSI University.
**Author:** Amjad Khairalla

Drivers in Malaysia often reach a public EV charger that is already in use. This project is building an app that recommends the nearest station that is **likely to be free when the driver arrives**. This repository holds the Part A pilot: a usage simulator and a machine learning model that predicts whether a station will be busy 1 to 4 hours ahead.

> **Note on data:** Malaysian charging operators do not publish usage data, so occupancy here is **simulated** from documented assumptions. The results show that the pipeline and evaluation design work. They do not describe real station behaviour.

## Quick start

```bash
pip install -r requirements.txt
python pilot_simulation.py     # about 30 s: single run, results table and 3 charts
python pilot_multiseed.py      # about 3 min: 5 seeds x 3 horizons
```

Outputs go to `pilot_output/`. Both scripts use fixed seeds, so you get the same numbers shown below.

**Optional: use real station locations.** Get a free key from [Open Charge Map](https://openchargemap.org/site/develop/api), then:

```bash
export OCM_API_KEY=your_key
python fetch_stations.py       # saves stations_my.csv and stations_map.html
```

When `stations_my.csv` exists, `pilot_simulation.py` uses those real Malaysian station locations instead of synthetic ones. The simulated results then change slightly.

## How it works

1. **Stations:** 40 stations, each given a location type (residential, workplace, mall, highway) and a charger type (AC or DC; highway stations are mostly DC).
2. **Simulation:** occupancy in 15-minute slots over 150 days. Arrival rates follow a daily pattern for each location type, with weekend effects and station-to-station variation. Session length depends on location and charger type. Residential (about 18%) and workplace (about 9%) utilisation targets come from published Singapore figures. The mall and highway patterns are assumptions.
3. **Task:** predict whether a station will be busy *H* slots ahead (1, 2 or 4 hours).
4. **Features:** location type, charger type, hour, day of week, weekend flag, current occupancy, occupancy one hour earlier, and the time features of the target slot.
5. **Models:** Random Forest (balanced class weights) compared with three baselines:
   - *Always available*: never predicts busy
   - *Persistence*: busy later if busy now
   - *Historical average*: average busy rate by location type, hour and weekend
6. **Evaluation:** time-based split with no shuffling (train, then validation, then test). Busy slots are only about 14% of the data, so accuracy alone is misleading. The main metrics are precision, recall, F1 for the busy class, and ROC-AUC.

## Results (simulated data)

### Single run, 1 hour ahead (`pilot_simulation.py`, seed 42, 115,040 test rows)

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Always available | 0.865 | 0.000 | 0.000 | 0.000 | 0.500 |
| Persistence | 0.905 | 0.648 | 0.649 | **0.649** | 0.797 |
| Historical average | 0.649 | 0.222 | 0.639 | 0.329 | 0.697 |
| Random Forest | 0.858 | 0.483 | **0.754** | 0.589 | **0.893** |

![Model comparison](pilot_output/fig_model_comparison.png)

### Five seeds, three horizons (`pilot_multiseed.py`, mean ± std)

The Random Forest decision threshold was tuned on a validation period.

| Horizon | Persistence F1 | RF F1 (threshold 0.5) | RF F1 (tuned) | RF ROC-AUC |
|---|---|---|---|---|
| 1 h | 0.684 ± 0.011 | 0.627 ± 0.015 | **0.685 ± 0.011** | 0.898 ± 0.005 |
| 2 h | 0.545 ± 0.010 | 0.493 ± 0.019 | **0.562 ± 0.011** | 0.841 ± 0.006 |
| 4 h | 0.395 ± 0.014 | 0.407 ± 0.013 | **0.432 ± 0.015** | 0.780 ± 0.009 |

### What the results show

- **The Random Forest ranks risk best.** It has the highest ROC-AUC at every horizon, which matters most for ranking stations in the app.
- **Persistence is a strong baseline.** Charging sessions are long, so a busy charger usually stays busy for the next hour. With a tuned threshold, the Random Forest only matches persistence on F1 at 1 hour, and beats it at 2 and 4 hours.
- **Accuracy is misleading here.** "Always available" scores about 86% accuracy but never detects a busy station.

![Simulated occupancy by hour](pilot_output/fig_occupancy_by_hour.png)

![Feature importance](pilot_output/fig_feature_importance.png)

## Limitations

- Data is simulated, so the model partly learns the simulator's own rules.
- The mall and highway demand patterns are assumptions that still need sources.
- In the pilot, each station's location type is assigned at random, not taken from its real location.

## Repository structure

```
fetch_stations.py     # download Malaysian stations from Open Charge Map, plot a map
pilot_simulation.py   # simulator + single-run model comparison + charts
pilot_multiseed.py    # repeated runs over seeds and prediction horizons
pilot_output/         # results CSVs and figures
requirements.txt
```

## Next steps (Part B)

- GPS-based web or mobile app that ranks stations by distance, predicted availability and charging speed
- Python (FastAPI) backend with near-real-time status updates and offline detection
- Response-time and update-latency tests under simulated load
