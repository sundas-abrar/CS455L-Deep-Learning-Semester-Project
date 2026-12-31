
# SmogSight: Seeing Tomorrow's Air in Pakistan

**A Deep Learning Project for PM2.5 Forecasting and Air Quality Analysis Across Ten Pakistani Cities**

SmogSight is a Streamlit-based application developed as part of the CS455L Deep Learning semester project. It combines deep learning-based PM2.5 forecasting with historical air quality analysis to help users explore pollution patterns across ten cities in Pakistan.

The research investigates:

**Do seasonal features improve next-day PM2.5 forecasting across ten Pakistani cities?**

The project includes a research notebook, model experiments, historical analysis, and an interactive application.

---

## 1. Dataset

The project uses a public daily air quality and weather dataset covering ten Pakistani cities.

| Detail | Description |
|---|---|
| Source | [pakData – GitHub](https://github.com/junaidaslam2006/pakData) |
| Licence | CC BY 4.0 |
| Records | 12,450 daily rows |
| Cities | 10 |
| Date range | 5 August 2022 – 31 December 2025 |
| Target variable | `pm2_5_ugm3` |
| Data sources | Open-Meteo CAMS Global and historical weather data |

**Important:** PM2.5 values are CAMS Global modelled estimates, not direct ground-monitor measurements. Therefore, the research evaluates forecasting performance against modelled data rather than verified ground-level observations.

---

## 2. Research Methodology

The research compares deep learning models to investigate whether adding seasonal information improves PM2.5 forecasting.

### Input Features

- Previous seven days of PM2.5 values.
- Five meteorological variables.
- One-hot encoded city indicators.
- Seasonal features: `month`, `month_sin`, and `month_cos`.

### Models

- LSTM (32 units)
- GRU (32 units)
- Both models evaluated with and without seasonal features.
- Persistence baseline: tomorrow's PM2.5 equals today's PM2.5.

### Training Configuration

- Framework: TensorFlow / Keras
- Optimizer: Adam (learning rate 0.001)
- Loss function: Mean Squared Error
- Batch size: 32
- Maximum epochs: 50
- Early stopping: patience of 5
- Random seeds: 42, 123, and 2026
- Scalers fitted on training data only.

### Data Split

| Split | Period |
|---|---|
| Training | Up to 22 December 2024 |
| Validation | Up to 27 June 2025 |
| Testing | 28 June – 31 December 2025 |

---

## 3. Experimental Results

The following results represent the mean performance across three random seeds.

### Test Performance

| Model | MAE | RMSE | R² (Pooled) |
|---|---:|---:|---:|
| Persistence | 9.185 | 14.558 | 0.836 |
| LSTM without season | 8.707 | 13.256 | 0.864 |
| LSTM with season | 8.657 | 13.183 | 0.866 |
| GRU without season | 8.684 | 13.213 | 0.865 |
| GRU with season | 8.683 | 13.151 | 0.866 |

*MAE and RMSE are measured in µg/m³.*

### Seasonal Analysis

Average PM2.5 levels across all ten cities:

| Season | Average PM2.5 (µg/m³) |
|---|---:|
| Winter | 68.9 |
| Autumn | 48.4 |
| Summer | 36.8 |
| Spring | 30.9 |

### Key Findings

- LSTM seasonal features reduced test MAE by approximately 0.57%.
- GRU seasonal features reduced test MAE by approximately 0.02%.
- Neither improvement reached the predefined 2% target.
- All four deep learning configurations performed better than the persistence baseline overall.
- The selected GRU model did not outperform persistence in Hyderabad, Karachi, and Quetta.
- December showed the largest forecasting errors in the test period.

### Selected Model

**GRU with seasonal features** was selected based on validation MAE (9.95). The LSTM with seasonal features achieved a very similar validation MAE (9.99), so the smaller GRU model was preferred.

The selected configuration contains 5,121 parameters.

---

## 4. SmogSight Application

SmogSight provides an interactive interface for exploring historical air quality and generating current-day PM2.5 forecasts.

### Application Pages

**1. Home**
- Introduces the project and its research objective.
- Presents key project information and findings.

**2. Forecast Studio**
- Generates a current-day PM2.5 forecast.
- Fetches recent completed-day air quality and weather information using Open-Meteo APIs.
- Uses a seven-day input sequence.
- Displays predicted PM2.5, its air quality category, and recent trends.

**3. Historical Analysis**
- Displays a map of the ten cities.
- Provides city-wise pollution rankings.
- Explores historical PM2.5 trends and seasonal impact.
- Includes relevant visualizations and CSV data download.

**4. City & Season Explorer**
- Allows comparison of up to three cities.
- Explores seasonal pollution patterns.
- Displays a month-by-city heatmap.

### Forecasting Approach

The application uses three retrained GRU models with seasonal features, corresponding to random seeds 42, 123, and 2026.

The forecasting pipeline:

1. Retrieves recent air quality and weather data.
2. Prepares the required input features.
3. Applies the saved preprocessing configuration.
4. Creates a seven-day input sequence.
5. Generates the PM2.5 forecast using the GRU models.
6. Displays the forecast and relevant visual insights.

The app's retrained models are separate from the original research training runs. The original research results remain documented in the notebook.

---

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| TensorFlow / Keras | Deep learning models |
| Streamlit | Interactive web application |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations |
| Plotly | Interactive charts and visualizations |
| Requests | API requests |
| CSS | Application styling |
| Open-Meteo APIs | Air quality and weather data |
| Git & GitHub | Version control and project hosting |
| Anaconda | Python environment management |

---

## 6. Project Structure

```text
CS455L-Deep-Learning-Semester-Project/
│
├── PM25_Prediction.ipynb
├── .gitignore
│
└── smogsight/
    ├── app.py
    ├── requirements.txt
    ├── README.md
    ├── verify_local.py
    ├── test_phase1.py
    │
    ├── data/
    │   └── pak_air_quality.csv
    │
    ├── models/
    │   ├── preprocessing_config.json
    │   └── GRU model files
    │
    ├── utils/
    │   ├── config.py
    │   ├── openmeteo.py
    │   ├── predict.py
    │   ├── preprocessing.py
    │   └── ui.py
    │
    └── views/
        ├── home.py
        ├── forecast.py
        ├── history.py
        └── explorer.py
```

---

## 7. Installation and Setup

### Requirements

- Windows
- Anaconda
- Python 3.12
- Internet connection for live forecasts

### Create Environment

Open Anaconda Prompt and navigate to the `smogsight` directory.

```bash
conda create -n smogsight python=3.12 -y
conda activate smogsight
pip install -r requirements.txt
```

### Required Files

The following files are required locally:

- `data/pak_air_quality.csv`
- `models/preprocessing_config.json`
- `models/GRU_with_season_seed42.keras`
- `models/GRU_with_season_seed123.keras`
- `models/GRU_with_season_seed2026.keras`

These data and model files are not included in the public repository.

### Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

### Optional Verification

```bash
python verify_local.py
python test_phase1.py
```

---

## 8. Limitations

- The dataset contains CAMS Global modelled estimates rather than ground-monitor measurements.
- Seasonal features did not achieve the predefined 2% forecasting improvement target.
- Forecasts may not capture sudden pollution spikes.
- The application requires an internet connection for live forecasts.
- SmogSight is an educational and research application, not a health advisory service.
.
