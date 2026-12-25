# PM2.5 Seasonal Forecasting

**Do seasonal features improve next-day PM2.5 forecasting across ten Pakistani cities?**

Deep Learning Theory (CS455) Complex Computing Problem.

## Dataset
- File: `pak_air_quality.csv` (not included in this repository)
- Source: https://github.com/junaidaslam2006/pakData
- Licence: CC BY 4.0 (attribution: Open-Meteo and Copernicus)
- 12,450 daily rows, 10 cities, 5 August 2022 to 31 December 2025
- PM2.5 values are CAMS model estimates, not ground-monitor measurements.

## Method
- Input: previous 7 days of PM2.5, five weather variables and a one-hot city indicator
- Seasonal block: `month`, `month_sin`, `month_cos`
- Model: LSTM or GRU (32 units), Dropout 0.2, Dense(1), Keras Sequential
- Training: Adam (0.001), MSE, batch 32, up to 50 epochs, early stopping (patience 5)
- Seeds: 42, 123, 2026 (12 runs), trained on Colab CPU
- Split: train to 22 Dec 2024, validation to 27 Jun 2025, test 28 Jun to 31 Dec 2025
- Scalers fitted on training data only
- Baseline: persistence (tomorrow equals today)

## Test results (mean of three seeds, µg/m³)

| Model | MAE | RMSE | R² (pooled) | R² (city average) |
|---|---|---|---|---|
| Persistence | 9.185 | 14.558 | 0.836 | 0.664 |
| LSTM without season | 8.707 | 13.256 | 0.864 | 0.703 |
| LSTM with season | 8.657 | 13.183 | 0.866 | 0.707 |
| GRU without season | 8.684 | 13.213 | 0.865 | 0.702 |
| GRU with season | 8.683 | 13.151 | 0.866 | 0.706 |

## Findings
- Seasonal features changed test MAE by -0.57% (LSTM) and -0.02% (GRU). This is below the 2% threshold, so no meaningful benefit was shown.
- All four configurations beat persistence overall.
- Every configuration beat persistence MAE in 7 of 10 cities, short of the target of 8.
- The selected GRU did not beat persistence in Hyderabad, Karachi and Quetta.

| Season in test period | GRU with season MAE | Persistence MAE | GRU bias |
|---|---|---|---|
| Summer (28 Jun to Aug) | 7.10 | 7.63 | -0.40 |
| Autumn (Sep to Nov) | 7.63 | 7.70 | +1.68 |
| Winter (December only) | 15.08 | 16.81 | -1.62 |

Bias is predicted minus actual. The model understated PM2.5 on average in December, when errors were largest.

## Selected model: GRU with seasonal features
It was chosen on validation MAE (9.95). LSTM with season was within one seed standard deviation (9.99), so the smaller model was preferred. This tie rule was set after seeing validation results and before test evaluation.

| Success measure | Result | Status |
|---|---|---|
| S1: beat persistence MAE and RMSE | yes | Pass |
| S2: beat persistence in at least 8 cities | 7 | Fail |
| S3: seasonal MAE gain of at least 2% | 0.02% | Fail |
| S4: at most 50,000 parameters | 5,121 | Pass |
| S5: training and inference time limits | within limits | Pass |
| S6: seed standard deviation at most 5% of mean | yes | Pass |

## Limitations
- The target is modelled data, so results do not validate against ground measurements.
- Islamabad and Rawalpindi have identical PM2.5 series, so there are only nine distinct series.
- The test period has no spring, and winter covers December only.
- Predictions often lag sudden changes.
- Three seeds give a limited estimate of run-to-run variation.

## How to run
1. Open `PM25_Prediction.ipynb` in Google Colab (CPU runtime).
2. Run all cells and upload `pak_air_quality.csv` when asked.
3. Files are saved in `MyDrive/PM2.5-Seasonal-Forecasting/`.

Completed runs listed in `results/metrics/run_log.csv` are skipped. To retrain from scratch, rename that file first. Exact numbers and timings may differ slightly on other hardware or library versions.
