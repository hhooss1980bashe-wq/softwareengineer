# Run with python -m streamlit run app.py
from pathlib import Path
import json
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
import streamlit as st

# 1. Read and check the two rental tables.
ROOT = Path(__file__).resolve().parent
SEASONS = {1: "Winter", 2: "Spring", 3: "Summer", 4: "Fall"}
WEATHER = {1: "Clear/clouds", 2: "Mist/clouds", 3: "Light rain/snow", 4: "Severe"}
METRICS = ["cnt", "casual", "registered", "temp", "atemp", "hum", "windspeed"]
GROUPS = ["Season", "Weather", "Day type", "yr", "mnth", "weekday", "holiday"]


@st.cache_data
def load():
    day = pd.read_csv(ROOT / "dataset/day.csv")
    hour = pd.read_csv(ROOT / "dataset/hour.csv")
    for table, shape, key in [
        (day, (731, 16), ["dteday"]),
        (hour, (17379, 17), ["dteday", "hr"]),
    ]:
        if table.shape != shape or table.isna().any().any() or table.duplicated(key).any():
            raise ValueError("Check the source file dimensions, missing cells and time keys.")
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


# 2. Draw the selected chart.


KINDS = [
    "Histogram",
    "Box plot",
    "Bar chart",
    "Scatter plot",
    "Heatmap",
    "Hourly profile",
    "Monthly trend",
]


def chart(df, kind, y="cnt", group="Season", x="temp", bins=18):
    fig, ax = plt.subplots(figsize=(9, 4.25), layout="constrained")
    teal, navy = "#007E78", "#123350"
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#E1E9EB")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylabel(y)
    groups = df.groupby(group, sort=group not in ["Season", "Weather"], observed=True)[y]
    if kind == "Histogram":
        ax.hist(df[y], bins=bins, color=teal, edgecolor="white")
        ax.set(xlabel=y, ylabel="Observations")
    elif kind == "Box plot":
        pairs = list(groups)
        ax.boxplot(
            [v for k, v in pairs],
            tick_labels=[str(k) for k, v in pairs],
            patch_artist=True,
            boxprops=dict(facecolor="#9FDCD5"),
            medianprops=dict(color=navy, lw=2),
        )
        ax.tick_params(axis="x", labelrotation=18)
    elif kind == "Bar chart":
        m = groups.mean()
        bars = ax.bar(m.index.astype(str), m, color=teal, width=0.64)
        ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
        ax.set_ylabel("Mean " + y)
        ax.margins(y=0.17)
        ax.tick_params(axis="x", labelrotation=15)
    elif kind == "Scatter plot":
        ax.scatter(df[x], df[y], color=teal, s=11, alpha=0.45)
        ax.set_xlabel(x)
    elif kind == "Heatmap":
        cols = list(dict.fromkeys([y, x, "temp", "hum", "windspeed", "cnt"]))
        c = df[cols].corr()
        ax.grid(False)
        im = ax.imshow(c, cmap="BrBG", vmin=-1, vmax=1, aspect="auto")
        ax.set(
            xticks=range(len(c)),
            yticks=range(len(c)),
            xticklabels=cols,
            yticklabels=cols,
            ylabel="",
        )
        for (i, j), v in np.ndenumerate(c.values):
            ax.text(
                j,
                i,
                f"{v:.2f}",
                ha="center",
                va="center",
                color="white" if abs(v) > 0.55 else navy,
            )
        fig.colorbar(im, ax=ax)
    elif kind == "Hourly profile":
        for label, part in df.groupby("Day type"):
            m = part.groupby("hr")[y].mean()
            ax.plot(
                m.index,
                m,
                marker="o",
                ms=4,
                label=label,
                color=teal if label == "Working" else "#C2651D",
            )
        ax.set(xticks=range(0, 24, 2), xlabel="Hour of day", ylabel="Mean " + y)
        ax.legend(frameon=False)
    else:
        m = df.set_index("dteday")[y].resample("MS").mean()
        ax.plot(m.index, m, color=teal, marker="o")
        ax.set_ylabel("Mean " + y)
        ax.tick_params(axis="x", labelrotation=20)
    return fig


# 3. Display the four analysis tabs.
st.set_page_config(page_title="Capital Bikeshare | Statistics", layout="wide")
st.title("Bike sharing demand")
st.caption("Washington, DC  /  2011–2012  /  UCI Bike Sharing Dataset")
try:
    day, hour = load()
except (OSError, ValueError) as exc:
    st.error(str(exc))
    st.info("Check dataset/day.csv and dataset/hour.csv, then reload.")
    st.stop()
# Choose a table and period for the four analysis tabs.
unit = st.sidebar.radio("Observation", ["Day", "Hour"])
if unit == "Day":
    df = day
else:
    df = hour
year = st.sidebar.radio("Period", ["Both years", "2011", "2012"])
if year != "Both years":
    df = df[df.yr == int(year) - 2011]
st.sidebar.caption(
    "The explorer shows humidity as a percentage. Tests use the original normalized weather values. Other days include holidays and weekends."
)
a, b, c = st.columns(3)
a.metric("Observations", f"{len(df):,}")
b.metric("Total rentals", f"{df.cnt.sum():,}")
c.metric("Mean per " + unit.lower(), f"{df.cnt.mean():,.1f}")
explore, visual, prob, lab = st.tabs(
    [
        "Data explorer",
        "Descriptive statistics & visuals",
        "Probability calculator",
        "Hypothesis testing lab",
    ]
)
labels = {
    "cnt": "Total rentals",
    "casual": "Casual rentals",
    "registered": "Registered rentals",
    "temp": "Temperature index",
    "atemp": "Feels-like index",
    "hum": "Humidity",
    "windspeed": "Wind speed index",
}

# Data explorer. Keep the original columns for calculations.
with explore:
    view = readable(df)
    st.caption(
        f"Each row covers one {unit.lower()}. Total rentals = casual + registered rentals."
    )
    with st.expander("Choose columns or filter records"):
        cols = st.multiselect(
            "Columns", list(view), default=list(view)[: 10 if unit == "Hour" else 9]
        )
        field = st.selectbox("Inspect variable", METRICS, format_func=labels.get)
        mode = st.radio("Show rows", ["All", "Missing", "IQR outliers"], horizontal=True)
        st.caption(
            "Filters affect this table and its CSV only. IQR flags use 1.5 times the middle half’s width."
        )
    mask = {
        "Missing": df[field].isna(),
        "IQR outliers": unusual(df[field]),
        "All": df.index == df.index,
    }[mode]
    preview = view.loc[mask, cols or list(view)]
    formats = {"Humidity (%)": st.column_config.NumberColumn(format="%.1f%%")}
    for name in ["Temperature index", "Feels-like index", "Wind speed index"]:
        formats[name] = st.column_config.NumberColumn(format="%.3f")
    st.dataframe(preview, hide_index=True, column_config=formats)
    st.download_button(
        "Download table as CSV", preview.to_csv(index=False), f"bike_{unit}.csv", "text/csv"
    )
    st.link_button(
        "Download Excel workbook (both years, daily and hourly)",
        "https://raw.githubusercontent.com/hhooss1980bashe-wq/softwareengineer/56293bc25d43a8fea836d4ef6f27679e78aff0f3/dataset/Bike_Rentals.xlsx",
    )
    with st.expander("Summary for selected period"):
        st.caption("Temperature and wind use normalized values. Humidity is a percentage.")
        stats_view = view.select_dtypes(include="number")
        st.dataframe(stats_view.describe().T.assign(missing=stats_view.isna().sum()).round(3))
# Descriptive statistics. Describe and plot the selected measurements.
with visual:
    kind = st.selectbox("Chart", [k for k in KINDS if unit == "Hour" or k != "Hourly profile"])
    y = st.selectbox("Measure", METRICS, format_func=labels.get)
    group = st.selectbox("Group by", GROUPS) if kind in ["Bar chart", "Box plot"] else "Season"
    x = (
        st.selectbox(
            "Horizontal variable",
            [v for v in METRICS if v != y],
            index=2,
            format_func=labels.get,
        )
        if kind in ["Scatter plot", "Heatmap"]
        else "temp"
    )
    bins = st.slider("Bins", 5, 60, 18) if kind == "Histogram" else 18
    fig = chart(df, kind, y, group, x, bins)
    st.pyplot(fig)
    plt.close(fig)
    st.caption(
        f"Mean {df[y].mean():.3f} • Median {df[y].median():.3f} • Sample SD {df[y].std():.3f} • IQR flags {unusual(df[y]).sum()}"
    )
    if kind in ["Box plot", "Bar chart"]:
        st.dataframe(df.groupby(group)[y].agg(["size", "mean", "median", "std"]))

# Probability. Here event A uses the rental cutoff selected by the user.
with prob:
    cutoff = st.number_input(
        "Event A • minimum rentals", 0, value=5000 if unit == "Day" else 200
    )
    group = st.selectbox("Event B • category", GROUPS, index=1)
    category = st.selectbox("Category value", df[group].unique().tolist())
    rentals = np.array(df["cnt"])
    A = rentals >= cutoff
    B = np.array(df[group] == category)
    both = A & B

    total = len(rentals)
    p = sum(A) / total
    joint = sum(both) / total
    conditional = sum(both) / sum(B)
    st.write(f"P(A) = {p:.3%}    P(not A) = {1-p:.3%}")
    st.write(f"P(A and B) = {sum(both)} / {total} = {joint:.3%}")
    st.write(f"P(A given B) = {sum(both)} / {sum(B)} = {conditional:.3%}")

    n = st.slider("Independent draws with replacement", 1, 100, 7)
    k = st.slider("Exact successes", 0, n, min(3, n))
    binom_dist = stats.binom(n=n, p=p)
    probability = binom_dist.pmf(k)
    st.write(f"P(X = {k}) = {probability:.4%}")
    st.write(
        f"Expected successes = {binom_dist.mean():.2f}, variance = {binom_dist.var():.2f}"
    )

    mean = np.mean(rentals)
    sd = np.std(rentals, ddof=1)
    normal_dist = stats.norm(loc=mean, scale=sd)
    estimate = 1 - normal_dist.cdf(cutoff - 0.5)
    st.write(f"Normal approximation for at least {cutoff} rentals = {estimate:.3%}")
    st.caption(
        "The half-unit correction approximates an integer count. Independent draws do not represent consecutive dates."
    )

# Inference. Choose a test and compare its p-value with alpha.
with lab:
    test = st.selectbox(
        "Test",
        [
            "One-sample t",
            "Welch independent t",
            "ANOVA",
            "Chi-square",
            "Pearson",
            "Spearman",
        ],
    )
    test_data = df
    report_sample = False
    if test in ["One-sample t", "Welch independent t", "ANOVA"]:
        report_sample = st.checkbox("Use the report sample (240 days)", value=False)
        if report_sample:
            test_data = day.groupby(["yr", "mnth"]).sample(n=10, random_state=42)
            st.info(
                "Only this test uses the report sample. It includes 10 days from each month of both years, regardless of sidebar filters."
            )
            st.caption(
                "For the report, select Total rentals and 5%. Use 4000 for the benchmark, Day type for Welch and Season for ANOVA. The adjusted cutoff for three tests is 0.05 / 3."
            )
    if report_sample:
        # Use month lengths for the interval, as in notebook section 5.
        months = ["yr", "mnth"]
        counts = day.groupby(months).size()
        groups = test_data.groupby(months)["cnt"]
        weights = counts / len(day)
        weighted_mean = sum(weights * groups.mean())
        correction = 1 - groups.size() / counts
        variance = sum(weights**2 * correction * groups.var() / groups.size())
        margin = stats.norm.ppf(0.975) * np.sqrt(variance)
        with st.expander("Report | 95% confidence interval for daily rentals"):
            st.write(f"Weighted mean = {weighted_mean:,.1f} rentals per day")
            st.write(
                f"95% interval from {weighted_mean-margin:,.1f} to {weighted_mean+margin:,.1f}"
            )
            st.write(
                "We sampled 10 dates without replacement from each of 24 months. Longer months receive more weight in the interval. The benchmark test gives each month equal weight."
            )
            st.caption(
                "This interval estimates the mean of the 731 historical dates. It does not predict a future day."
            )
    st.caption(f"Observations in this test: {len(test_data):,}")
    alpha = st.select_slider("Significance level", options=[0.01, 0.05, 0.10], value=0.05)
    if test != "Chi-square":
        metric = st.selectbox("Outcome", METRICS, format_func=labels.get)
        values = test_data[metric]
    if test == "One-sample t":
        if report_sample and metric == "cnt":
            mu = 4000.0
            st.write("Report benchmark = 4,000 rentals per day")
        else:
            daily = report_sample or unit == "Day"
            default_mean = (4000.0 if daily else 180.0) if metric == "cnt" else 0.0
            mu = st.number_input(
                "Hypothesized mean", value=default_mean, key=f"mean_{metric}_{daily}"
            )
        null = f"mean {labels[metric]} equals {mu}"
        result = stats.ttest_1samp(values, mu)
    elif test == "Welch independent t":
        group = st.selectbox("Binary factor", ["Day type", "holiday"])
        parts = []
        for name, part in test_data.groupby(group):
            parts.append(part[metric])
        st.dataframe(test_data.groupby(group)[metric].agg(["mean", "size"]))
        null = "both group means are equal"
        if group == "Day type":
            # Match the report's subtraction order, working minus other.
            parts = [
                test_data.loc[test_data[group] == name, metric]
                for name in ["Working", "Other"]
            ]
        result = stats.ttest_ind(*parts, equal_var=False)
    elif test == "ANOVA":
        group = st.selectbox("Factor", ["Season", "Weather", "mnth", "weekday"])
        st.dataframe(test_data.groupby(group)[metric].agg(["mean", "size", "std"]))
        null = "all group means are equal"
        parts = []
        for name, part in test_data.groupby(group):
            parts.append(part[metric])
        result = stats.f_oneway(*parts)
    elif test == "Chi-square":
        a = st.selectbox("First category", ["Season", "Weather", "Day type"])
        b = st.selectbox(
            "Second category", [j for j in ["Season", "Weather", "Day type"] if j != a]
        )
        table = pd.crosstab(test_data[a], test_data[b])
        st.dataframe(table)
        null = f"{a} and {b} are independent"
        result = stats.chi2_contingency(table, correction=False)
        if result.expected_freq.min() < 5:
            st.warning(
                "Some expected counts are below five. The chi-square approximation may be unreliable."
            )
    else:
        second = st.selectbox(
            "Second measurement",
            [j for j in METRICS if j != metric],
            index=2,
            format_func=labels.get,
        )
        null = f"{test} correlation is zero"
        if test == "Pearson":
            result = stats.pearsonr(values, test_data[second])
        else:
            result = stats.spearmanr(values, test_data[second])
    st.write("H₀ • " + null)
    st.write(f"Statistic = {result.statistic:.4f} • p = {result.pvalue:.4g}")
    if result.pvalue < alpha:
        st.info(
            "Reject H₀. The sample provides evidence against this null at the selected level."
        )
    else:
        st.info("Fail to reject H₀. The evidence is insufficient to rule out this null.")
    st.caption(
        "Exploratory only. Related dates and hours weaken independence. Repeated tests increase false positives. Association cannot establish cause."
    )


# Show the actual notebook code without running it inside the web app.
with st.expander("Python examples from the notebook"):
    notebook = json.loads((ROOT / "analysis.ipynb").read_text(encoding="utf8"))
    examples = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
    titles = [
        "Read and check the data",
        "Mean, median, mode and spread",
        "Percentiles and outliers",
        "Group comparisons",
        "Season and weather plots",
        "Hourly patterns",
        "Probability",
        "Binomial distribution",
        "Normal distribution",
        "Sampling and confidence interval",
        "One-sample t-test",
        "Welch test",
        "ANOVA",
        "Scatter plot and heatmap",
        "Correlations",
    ]
    st.caption(
        "Run the notebook in order. The examples use the original data, independent of the dashboard filters."
    )
    selected = st.selectbox("Notebook example", titles)
    st.code("".join(examples[titles.index(selected)]["source"]), language="python")
