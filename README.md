# Bengaluru Air Quality Tracker and Forecaster

Collects PM2.5 and PM10 estimates for four Bengaluru areas daily, stores them in SQLite and predicts next-day PM2.5.

**Live app:** https://bengaluru-air-quality-gckappppgu9km9uhkelrr4sp.streamlit.app

**Stack:** Python, SQL, pandas, scikit-learn, Streamlit, GitHub Actions, Power BI

![Dashboard](dashboard.png)

## Findings
- PM2.5 peaks around 7 AM and is lowest around 2-3 PM.
- Banashankari, Electronic City and Whitefield show the same average, likely because the model grid is coarse. Hebbal is slightly lower.
- Model error: MODEL_ERROR vs "same as today" baseline: BASELINE_ERROR (µg/m³).

## Limitations
- Data is modelled (Open-Meteo / CAMS), not measured by ground sensors.
- Only about 3 months of history, so no seasonal conclusions.
