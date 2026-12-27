# Bengaluru Air Quality Tracker and Forecaster

Collects PM2.5 and PM10 estimates for Bengaluru areas daily, stores them in SQLite,
and predicts next-day PM2.5.

**Stack:** Python, SQL (SQLite), pandas, scikit-learn, Streamlit, GitHub Actions

**Live app:** add link

## Run locally
    pip install -r requirements.txt
    python update.py
    streamlit run app.py

## Findings
Add 3 findings from your own dashboard, plus model error vs baseline.

## Limitations
- Data is modelled (Open-Meteo / CAMS), not measured by ground sensors.
- Nearby areas can share a model grid cell and show near-identical values.
- About 3 months of history to start, so no seasonal conclusions yet.
