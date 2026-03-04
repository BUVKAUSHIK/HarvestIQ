# 🌽 HarvestIQ — Early Warning Yield Intelligence for American Agriculture

> Built at the **University of Washington Databricks Hackathon 2026**

---

## 🎯 What Is HarvestIQ?

HarvestIQ is an end-to-end agricultural yield forecasting platform that predicts **corn and soybean yield 60–90 days in advance** at the US county level. It quantifies uncertainty so farmers and agronomists know not just the expected yield — but the **worst and best case scenarios** based on near-term weather forecasts.

> *"If temperatures exceed 95°F for more than 4 days during pollination, expected corn yield decreases by 12%."*

---

## 🔍 The Problem

Today, yield forecasting is reactive:

- Farmers discover yield losses **after harvest**
- Crop insurers price risk **without county-level data**
- Agronomists make irrigation decisions **without uncertainty quantification**
- There is **no early warning system** for weather-driven yield risk

---

## 💡 The Solution

HarvestIQ ingests **15 years of NOAA weather data**, engineers agriculturally meaningful features, and trains **XGBoost quantile regression models** to produce three forecast bands per county:

| Forecast | Meaning |
|---|---|
| Q10 (Pessimistic) | Worst case — yield could drop this low |
| Q50 (Median) | Most likely yield forecast |
| Q90 (Optimistic) | Best case — yield could reach this high |

> The gap between Q10 and Q90 is your **early warning signal**.

---

## 📊 Results

| Crop | MAE | R² |
|---|---|---|
| Corn | 20.65 bu/acre | 0.67 |
| Soybeans | 5.58 bu/acre | 0.62 |

- **83M+** weather observations processed
- **44,728** US weather stations matched to counties
- **108,573** training examples across 2010–2024
- **6 XGBoost models** tracked in MLflow (Q10/Q50/Q90 × 2 crops)

---

## 🏗️ Architecture

```
NOAA GHCN Daily (Databricks Marketplace — 10GB+)
        ↓
  Filter: US Stations (USC/USW/USR) + 2010 onwards
        ↓
  Delta Table: weather_us_2010_onwards (83M rows)
        ↓
  KDTree Spatial Join → 44,728 stations → nearest county
        ↓
  Delta Table: weather_with_county_matched
        ↓
  Feature Engineering (PySpark)
  - Growing Degree Days (GDD)
  - Heat stress days (Tmax > 35°C)
  - Frost days (Tmin < 0°C)
  - Growing season aggregates (Apr–Sep)
  - Pollination window aggregates (Jul–Aug)
        ↓
  Delta Table: county_weather_annual (40K+ county-year records)
        ↓
  Join with USDA RMA Yield Data
        ↓
  Delta Table: corn_soy_yield_weather_features (108,573 rows)
        ↓
  XGBoost Quantile Regression × 6 models
  Logged to MLflow with parameters, metrics, artifacts
        ↓
  Delta Table: yield_predictions_new (21,715 rows)
        ↓
  Plotly Interactive Dashboard
  - US County Choropleth Maps (toggle Q10/Q50/Q90)
  - Animated Year Slider Risk Heatmap
  - State × Year Yield Heatmap
  - Scenario Impact Heatmap
  - Top 20 Riskiest Counties Chart
```

---

## 🛠️ Tech Stack

| Component | Tool |
|---|---|
| Platform | Databricks Serverless |
| Data Storage | Unity Catalog (Delta Tables) |
| Data Processing | PySpark |
| Spatial Matching | scipy KDTree |
| ML Model | XGBoost Quantile Regression |
| Experiment Tracking | MLflow |
| Visualizations | Plotly |
| Weather Data | NOAA GHCN Daily (Databricks Marketplace) |
| Yield Data | USDA RMA County Yields Report |
| County Geometry | US Census TIGER/Line Shapefiles (2025) |

---

## 📁 Repository Structure

```
HarvestIQ/
├── README.md                        ← You are here
│
├── preprocessing/                   ← Local scripts to build county geometry
│   ├── process_counties.py          ← Converts Census shapefile → centroids CSV
│   └── validate_counties.py         ← 8-check validation suite for the CSV
│
├── notebooks/                       ← Databricks notebooks (exported as .py)
│   ├── 01_data_pipeline.ipynb       ← Weather ingestion, KDTree matching, feature engineering
│   ├── 02_model_and_charts.ipynb    ← XGBoost quantile regression + MLflow + Plotly charts
│   └── 03_interactive_maps.ipynb    ← Full interactive dashboard with animated maps
│
└── data/
    └── README.md                    ← Data sources and access instructions
```

---

## 🚀 How to Reproduce

### Prerequisites

- Databricks account (free tier works)
- NOAA GHCN Daily dataset from Databricks Marketplace
- US Census TIGER/Line county shapefile (free from census.gov)

### Step 1 — Build County Geometry (Local)

```bash
pip install shapely
python preprocessing/process_counties.py
python preprocessing/validate_counties.py
```

Upload the output `counties_centroids.csv` to Databricks as `workspace.default.us_county_geometry`.

### Step 2 — Run Notebooks in Order (Databricks)

```
01_data_pipeline.ipynb   → Creates weather_us_2010_onwards, weather_with_county_matched,
                            county_weather_annual, corn_soy_yield_weather_features
02_model_and_charts.ipynb → Creates yield_predictions_new, logs 6 models to MLflow
03_interactive_maps.ipynb → Renders all 5 interactive Plotly visualizations
```

---

## 📈 Features Engineered

| Feature | Description | Why It Matters |
|---|---|---|
| avg_tmax | Avg daily max temp (growing season) | Heat stress indicator |
| avg_tmin | Avg daily min temp (growing season) | Cold stress indicator |
| total_precip | Total precipitation (growing season) | Water availability |
| total_gdd | Growing Degree Days (base 10°C) | Crop development rate |
| heat_days | Days with Tmax > 35°C | Extreme heat stress |
| frost_days | Days with Tmin < 0°C | Frost damage risk |
| poll_avg_tmax | Avg max temp (Jul–Aug) | Pollination heat stress |
| poll_total_precip | Total precip (Jul–Aug) | Pollination moisture |
| poll_heat_days | Heat days (Jul–Aug) | Critical yield impact window |
| yield_year | Year of observation | Technology trend (yield improves annually) |
| state_code | State FIPS code | Regional variation |

---

## 🌦️ Scenario Engine

HarvestIQ simulates 3 weather stress scenarios:

| Scenario | Modification | Avg Yield Impact |
|---|---|---|
| Drought | -30% precipitation | -12% yield |
| Heatwave | +5°C temperature | -15% yield |
| Excess Rain | +50% precipitation | -7% yield |

---

## 📊 Interactive Visualizations

### 1. US County Choropleth Map — Toggle Q10 / Q50 / Q90
![Corn Yield Forecast — Toggle Between Scenarios](data/newplot.png)

### 2. Animated Risk Heatmap — Year Slider 2010–2024
![Corn Yield Risk Heatmap by Year](data/newplot_1.png)

### 3. State × Year Yield Heatmap
![Corn Yield Heatmap — State × Year](data/newplot_2.png)

### 4. Scenario Impact Heatmap
![Scenario Impact Heatmap — Yield by State & Scenario](data/newplot_3.png)

### 5. Top 20 Highest Risk Counties
![Top 20 Highest Risk Counties — Yield Uncertainty Range](data/newplot_4.png)

---

## 🏆 Key Technical Achievements

- **KDTree spatial matching at scale** — matched 44,728 stations to 3,000+ counties in seconds vs hours for naive cross-join
- **Custom county geometry pipeline** — built and validated centroid data from raw Census shapefiles with 8-check validation suite
- **Quantile regression** — produces calibrated uncertainty intervals, not just point estimates
- **Full Databricks-native pipeline** — Unity Catalog, MLflow, Notebooks, all integrated
