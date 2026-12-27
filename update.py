"""Fetch air quality data, store it in SQLite, train a model, save tomorrow's forecast."""
import sqlite3
import pandas as pd
import requests
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

AREAS = {
    "Whitefield": (12.97, 77.75),
    "Electronic City": (12.85, 77.66),
    "Hebbal": (13.04, 77.59),
    "Banashankari": (12.93, 77.55),
}
FEATURES = ["pm2_5", "week_avg", "weekday", "area_id"]


def now_ist():
    return pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None)


def fetch(name, lat, lon):
    r = requests.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={"latitude": lat, "longitude": lon, "hourly": "pm2_5,pm10",
                "past_days": 92, "forecast_days": 1, "timezone": "Asia/Kolkata"},
        timeout=30,
    )
    r.raise_for_status()
    df = pd.DataFrame(r.json()["hourly"]).dropna()
    df = df[pd.to_datetime(df["time"]) <= now_ist()]
    df["area"] = name
    return df[["area", "time", "pm2_5", "pm10"]]


def save(con, df):
    con.execute("""CREATE TABLE IF NOT EXISTS readings
                   (area TEXT, time TEXT, pm2_5 REAL, pm10 REAL,
                    PRIMARY KEY (area, time))""")
    con.executemany("INSERT OR REPLACE INTO readings VALUES (?,?,?,?)",
                    df.itertuples(index=False, name=None))
    con.commit()


def daily_table(con):
    # only full days (24 hourly values)
    return pd.read_sql("""SELECT area, date(time) AS date, AVG(pm2_5) AS pm2_5
                          FROM readings GROUP BY area, date(time)
                          HAVING COUNT(*) = 24 ORDER BY area, date""",
                       con, parse_dates=["date"])


def train_and_forecast(daily):
    d = daily.copy()
    d["area_id"] = d["area"].astype("category").cat.codes
    d["week_avg"] = d.groupby("area")["pm2_5"].transform(lambda s: s.rolling(7).mean())
    d["weekday"] = (d["date"] + pd.Timedelta(days=1)).dt.dayofweek
    d["target"] = d.groupby("area")["pm2_5"].shift(-1)
    known = d.dropna(subset=["week_avg", "target"])

    # test on the most recent 20% of dates
    cut = known["date"].quantile(0.8)
    train, test = known[known["date"] <= cut], known[known["date"] > cut]
    model = RandomForestRegressor(n_estimators=200, max_depth=3, min_samples_leaf=10, random_state=42)
    model.fit(train[FEATURES], train["target"] - train["pm2_5"])
    predicted = test["pm2_5"] + model.predict(test[FEATURES])
    scores = pd.DataFrame([{
        "model_error": mean_absolute_error(test["target"], predicted),
        "baseline_error": mean_absolute_error(test["target"], test["pm2_5"]),
    }])

    model.fit(known[FEATURES], known["target"] - known["pm2_5"])
    latest = d.groupby("area").tail(1).copy()
    latest["predicted_pm2_5"] = (latest["pm2_5"] + model.predict(latest[FEATURES])).round(1)
    latest["for_date"] = latest["date"] + pd.Timedelta(days=1)
    return latest[["area", "for_date", "predicted_pm2_5"]], scores.round(2)


if __name__ == "__main__":
    con = sqlite3.connect("air.db")
    for name, (lat, lon) in AREAS.items():
        save(con, fetch(name, lat, lon))
    forecast, scores = train_and_forecast(daily_table(con))
    forecast.to_csv("forecast.csv", index=False)
    scores.to_csv("scores.csv", index=False)
    print(forecast, scores, sep="\n")

    pd.read_sql("SELECT * FROM readings", con).to_csv("readings.csv", index=False)
