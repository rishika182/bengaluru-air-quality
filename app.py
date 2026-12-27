import sqlite3
import pandas as pd
import streamlit as st

st.title("Bengaluru Air Quality Tracker")
st.caption("Modelled estimates from Open-Meteo (CAMS), not ground sensor readings.")

con = sqlite3.connect("air.db")
daily = pd.read_sql("""SELECT area, date(time) AS date, AVG(pm2_5) AS pm2_5
                       FROM readings GROUP BY area, date(time)
                       HAVING COUNT(*) = 24""", con, parse_dates=["date"])
hourly = pd.read_sql("""SELECT area, CAST(strftime('%H', time) AS INTEGER) AS hour,
                        AVG(pm2_5) AS pm2_5 FROM readings GROUP BY area, hour""", con)

st.subheader("Forecast (PM2.5, µg/m³)")
st.dataframe(pd.read_csv("forecast.csv"), hide_index=True)

st.subheader("Daily average")
st.line_chart(daily.pivot(index="date", columns="area", values="pm2_5"))

st.subheader("Pattern by hour of day")
st.line_chart(hourly.pivot(index="hour", columns="area", values="pm2_5"))

scores = pd.read_csv("scores.csv").iloc[0]
st.subheader("Model check (average error, lower is better)")
a, b = st.columns(2)
a.metric("Random forest", scores["model_error"])
b.metric("Same as today", scores["baseline_error"])
