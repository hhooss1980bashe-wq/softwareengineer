import pandas as pd
import numpy as np


def readable(df):
    view = pd.DataFrame({"Date": df.dteday.dt.strftime("%Y-%m-%d")})
    if "hr" in df:
        view["Hour"] = df.hr.map("{:02d}:00".format)
    view["Weekday"] = df.dteday.dt.day_name()
    view["Total rentals"] = df.cnt
    view["Casual"] = df.casual
    view["Registered"] = df.registered
    view["Season"] = df.Season
    view["Weather"] = df.Weather
    view["Day type"] = np.where(
        df.holiday == 1, "Holiday", np.where(df.workingday == 1, "Workday", "Weekend")
    )
    view["Humidity (%)"] = df.hum.mul(100).round(6)
    view["Temperature index"] = df.temp
    view["Feels-like index"] = df.atemp
    view["Wind speed index"] = df.windspeed
    return view


def daily_rentals():
    """Read the original archive and give the lessons one row per date."""
    from data import load

    day, hour = load(verbose=False)
    return readable(day)
