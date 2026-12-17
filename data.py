from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import pandas as pd

ROOT = Path(__file__).resolve().parent
SEASONS = {1: "Winter", 2: "Spring", 3: "Summer", 4: "Fall"}
WEATHER = {1: "Clear/clouds", 2: "Mist/clouds", 3: "Light rain/snow", 4: "Severe"}
METRICS = ["cnt", "casual", "registered", "temp", "atemp", "hum", "windspeed"]
GROUPS = ["Season", "Weather", "Day type", "yr", "mnth", "weekday", "holiday"]


def load(folder=ROOT / "dataset", verbose=True):
    folder = Path(folder)

    def read(name):
        path = folder / name
        if path.exists():
            return pd.read_csv(path)
        for path in folder.glob("*.zip"):
            with ZipFile(path) as archive:
                for entry in archive.namelist():
                    if Path(entry).name == name:
                        return pd.read_csv(BytesIO(archive.read(entry)))
        raise FileNotFoundError(
            f"Place the UCI ZIP or both CSVs in {folder}. Missing {name}"
        )

    day, hour = read("day.csv"), read("hour.csv")
    for table, shape, key in [
        (day, (731, 16), ["dteday"]),
        (hour, (17379, 17), ["dteday", "hr"]),
    ]:
        if verbose:
            print(
                "Raw dimensions",
                table.shape,
                "missing cells",
                table.isna().sum().sum(),
                "duplicate rows",
                table.duplicated().sum(),
                "duplicate keys",
                table.duplicated(key).sum(),
            )
        if table.shape != shape or table.isna().any().any() or table.duplicated(key).any():
            raise ValueError(
                "Check the source file dimensions, missing cells and time keys."
            )
        if not (table.casual + table.registered == table.cnt).all():
            raise ValueError("Rental components do not match total.")
        table["dteday"] = pd.to_datetime(table.dteday, format="mixed")
        table["Season"] = table.season.map(SEASONS)
        table["Weather"] = table.weathersit.map(WEATHER)
        table["Day type"] = table.workingday.map({0: "Other", 1: "Working"})
        if table.isna().any().any():
            raise ValueError("Check category codes or dates.")
    totals = hour.groupby("dteday").cnt.sum()
    if not totals.equals(day.set_index("dteday").cnt.sort_index()):
        raise ValueError("Hourly totals disagree with daily counts.")
    return day, hour


def unusual(series):
    lo, hi = series.quantile([0.25, 0.75])
    return ~series.between(lo - 1.5 * (hi - lo), hi + 1.5 * (hi - lo))


def describe(x):
    modes = x.mode()
    return pd.Series(
        {
            "mean": x.mean(),
            "median": x.median(),
            "modes": list(modes) if len(modes) < len(x) else "No repeated value",
            "frequency": x.value_counts().max(),
            "min": x.min(),
            "max": x.max(),
            "range": x.max() - x.min(),
            "sample variance": x.var(),
            "sample SD": x.std(),
            **{f"P{p}": x.quantile(p / 100) for p in [5, 25, 50, 75, 95]},
            "IQR flags": unusual(x).sum(),
        }
    )
