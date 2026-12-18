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


def load(root):
    # Read both files on each run so edits appear immediately.
    day = pd.read_csv(root / "dataset/day.csv")
    hour = pd.read_csv(root / "dataset/hour.csv")
    return day, hour


def validate(day, hour):
    for table, shape, key in [
        (day, (731, 16), ["dteday"]),
        (hour, (17379, 17), ["dteday", "hr"]),
    ]:
        if table.shape != shape or table.isna().any().any() or table.duplicated(key).any():
            raise ValueError("Check the source file dimensions, missing cells and time keys.")
        if not (table.casual + table.registered == table.cnt).all():
            raise ValueError("Rental components do not match total.")
        table["dteday"] = pd.to_datetime(table.dteday, format="mixed", errors="coerce")
        if not (table.dteday.dt.year - 2011 == table.yr).all():
            raise ValueError("Year codes disagree with the dates.")
        if "hr" in table and not table.hr.isin(range(24)).all():
            raise ValueError("Hour outside 0 to 23.")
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


def chart(df, kind, unit, year, labels, y="cnt", group="Season", x="temp", bins=18):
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
    if kind != "Heatmap":
        suffix = " per " + unit.lower() if y in ["cnt", "registered", "casual"] else " (index)"
        if kind == "Histogram":
            ax.set_xlabel(labels[y] + suffix)
        else:
            ax.set_ylabel(
                ("Mean " if kind in ["Monthly trend", "Hourly profile", "Bar chart"] else "")
                + labels[y]
                + suffix
            )
        if kind == "Scatter plot":
            ax.set_xlabel(
                labels[x]
                + (
                    " per " + unit.lower()
                    if x in ["cnt", "registered", "casual"]
                    else " (index)"
                )
            )
        if kind in ["Bar chart", "Box plot"]:
            ax.set_xlabel(group)
        if kind == "Monthly trend":
            ax.set_xlabel("Calendar month")
    ax.set_title(f"Figure {KINDS.index(kind)+1}. {kind} · {unit} · {year}", loc="left")
    return fig


def show_interval(t_result, target):
    """Only t-tests use this interval and degrees of freedom."""
    ci = t_result.confidence_interval()
    st.write(
        f"Conventional 95% interval for {target} = "
        f"[{float(ci.low):,.3f}, {float(ci.high):,.3f}] • df = {float(t_result.df):.2f}"
    )


# 3. Display the four analysis tabs.
def main():
    st.set_page_config(page_title="Capital Bikeshare | Statistics", layout="wide")
    st.title("Bike sharing demand")
    st.caption("Washington, DC  /  2011–2012  /  UCI Bike Sharing Dataset")
    try:
        raw_day, raw_hour = load(ROOT)
    except (OSError, ValueError) as exc:
        st.error(f"Could not read the source files. {exc}")
        return

    try:
        day, hour = validate(raw_day.copy(), raw_hour.copy())
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        st.error(str(exc))
        st.info("Analysis is paused. Inspect the original records below and restore the UCI files before calculating results.")
        with st.container():
            source = st.radio("Inspect source", ["Day", "Hour"])
            raw = raw_day if source == "Day" else raw_hour
            field = st.selectbox("Check missing cells", ["Any column"] + list(raw.columns))
            mask = raw.isna().any(axis=1) if field == "Any column" else raw[field].isna()
            st.write(f"{mask.sum()} record(s) with missing values")
            subset = raw[mask] if st.checkbox("Missing rows only", True) else raw
            st.dataframe(subset)
            st.download_button(
                "Download inspected rows", subset.to_csv(index=False), "inspection.csv"
            )

        return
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
    c.metric("Mean per " + unit.lower(), f"{df.cnt.mean():,.2f}")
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
        st.caption(
            f"{len(df):,} rows × {16 if unit=='Day' else 17} original columns. The two tables cover the same trips."
        )
        with st.expander("Data dictionary and units"):
            entries = [
                ["instant", "Integer ID", "Row number", "Trace a record"],
                ["dteday", "Date from text", "Calendar date", "Match tables"],
                ["season", "Integer category", "1 to 4, below", "Compare seasons"],
                ["yr", "Binary time", "0 = 2011, 1 = 2012", "Separate years"],
                ["mnth", "Cyclic category", "1 to 12", "Sample by month"],
                ["hr", "Cyclic category", "0 to 23, hourly only", "Find peak times"],
                ["holiday", "Binary flag", "1 = holiday, 0 = other", "Check holidays"],
                ["weekday", "Cyclic category", "0 Sun to 6 Sat", "Compare weekdays"],
                ["workingday", "Binary flag", "1 = work, 0 = other", "Compare schedules"],
                ["weathersit", "Integer category", "Codes 1 to 4", "Group conditions"],
                ["temp", "Real, continuous", "Temperature index", "Measure association"],
                ["atemp", "Real, continuous", "Feels-like index", "Compare comfort"],
                ["hum", "Real, continuous", "Humidity / 100", "Measure moisture"],
                ["windspeed", "Real, continuous", "Wind speed / 67", "Measure wind"],
                ["casual", "Integer count", "Casual trips", "Check total"],
                ["registered", "Integer count", "Member trips", "Check total"],
                ["cnt", "Integer count", "All trips in row", "Measure demand"],
            ]
            st.dataframe(
                pd.DataFrame(entries, columns=["Variable", "Type", "Unit or code", "Purpose"]),
                hide_index=True,
            )
            st.write(
                "Season 1–4 means winter, spring, summer and fall. Weather 1–4 means clear or partly cloudy, mist, light rain or snow, and severe. Tests use normalized indices. Only the preview converts humidity to percent."
            )
        view = readable(df)
        st.caption(
            f"Each row covers one {unit.lower()}. Total rentals = casual + registered rentals."
        )
        with st.expander("Choose columns or filter records"):
            cols = st.multiselect(
                "Columns", list(view), default=list(view)[: 10 if unit == "Hour" else 9]
            )
            field = st.selectbox("Inspect variable", METRICS, format_func=lambda key: labels[key])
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
        y = st.selectbox("Measure", METRICS, format_func=lambda key: labels[key])
        group = st.selectbox("Group by", GROUPS) if kind in ["Bar chart", "Box plot"] else "Season"
        x = (
            st.selectbox(
                "Horizontal variable",
                [v for v in METRICS if v != y],
                index=2,
                format_func=lambda key: labels[key],
            )
            if kind in ["Scatter plot", "Heatmap"]
            else "temp"
        )
        bins = st.slider("Bins", 5, 60, 18) if kind == "Histogram" else 18
        fig = chart(df, kind, unit, year, labels, y, group, x, bins)
        st.pyplot(fig)
        if kind in ["Bar chart", "Box plot"]:
            center = "median" if kind == "Box plot" else "mean"
            summary = df.groupby(group)[y].agg(center)
            st.write(
                f"{summary.idxmax()} has the highest {center} ({summary.max():,.3f}) and {summary.idxmin()} the lowest ({summary.min():,.3f}) for {labels[y]}."
            )
        elif kind == "Histogram":
            counts, edges = np.histogram(df[y], bins=bins)
            j = counts.argmax()
            st.write(
                f"A most frequent band runs from {edges[j]:.3f} to {edges[j+1]:.3f}, with {counts[j]:,} observations. Changing bin width can change the peak."
            )
        elif kind == "Hourly profile":
            for label, part in df.groupby("Day type"):
                series = part.groupby("hr")[y].mean()
                st.write(
                    f"{label} peaks at {series.idxmax():02d}:00 with a mean of {series.max():,.3f} per recorded hour."
                )
        elif kind == "Monthly trend":
            means = df.groupby(df.dteday.dt.to_period("M"))[y].mean()
            st.write(f"The highest monthly average was {means.max():,.3f} in {means.idxmax()}.")
        else:
            r = df[y].corr(df[x])
            st.write(
                f"{labels[x]} and {labels[y]} have a {'positive' if r>0 else 'negative' if r<0 else 'zero'} linear correlation (r = {r:.3f}). This association cannot establish cause."
            )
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
        if cutoff is None:
            st.warning("Enter a rental threshold.")
            return
        cutoff = int(cutoff)
        event = st.radio("Event A", ["Rental threshold", "Category"], horizontal=True)
        if event == "Category":
            factor = st.selectbox("Event A category", GROUPS)
            choices = df[factor].unique().tolist()
            chosen = st.selectbox(
                "Event A value",
                choices,
                index=choices.index("Summer") if "Summer" in choices else 0,
            )
        group = st.selectbox(
            "Event B • category", GROUPS, index=2 if event == "Category" else 1, key=event
        )
        choices = df[group].unique().tolist()
        category = st.selectbox(
            "Category value",
            choices,
            index=choices.index("Working") if "Working" in choices else 0,
        )
        rentals = np.array(df["cnt"])
        event_a = rentals >= cutoff if event == "Rental threshold" else df[factor].eq(chosen).to_numpy()
        description = (
            f"at least {cutoff:,} rentals"
            if event == "Rental threshold"
            else f"{factor} = {chosen}"
        )
        event_b = np.array(df[group] == category)
        both = event_a & event_b

        total = len(rentals)
        p = sum(event_a) / total
        joint = sum(both) / total
        probability_b = sum(event_b) / total
        probability_not_b = 1 - probability_b
        st.write(f"P(A) = {sum(event_a):,} / {total:,} = {p:.3%} • P(not A) = 1 − P(A) = {1-p:.3%}")
        st.write(f"P(A and B) = {sum(both)} / {total} = {joint:.3%}")
        st.write(f"P(B) = {sum(event_b):,} / {total:,} = {probability_b:.3%}")
        st.write(f"P(not B) = {probability_not_b:.3%}")
        if sum(event_b):
            st.write(f"P(A given B) = {sum(both)} / {sum(event_b)} = {sum(both)/sum(event_b):.3%}")
            st.caption(
                f"Among {sum(event_b):,} observations with {group} = {category}, {sum(both):,} met the condition {description}. A zero count cannot rule out a future event."
            )
        else:
            st.warning("No observations satisfy B. Conditional probability is undefined.")
        st.subheader("Independent draws")
        n = st.slider("Independent draws with replacement", 1, 100, 7)
        k = st.slider("Exact successes", 0, n, min(3, n))
        binom_dist = stats.binom(n=n, p=p)
        probability = float(binom_dist.pmf(k))
        st.latex(r"P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}")
        st.write(f"C({n},{k}) × {p:.6f}^{k} × {1-p:.6f}^{n-k} = {probability:.4%}")
        st.caption(f"This is the chance of exactly {k} draws satisfying {description} out of {n}.")
        st.write(
            f"Expected successes np = {binom_dist.mean():.2f}, variance np(1−p) = {binom_dist.var():.2f}"
        )

        mean = np.mean(rentals)
        sd = np.std(rentals, ddof=1)
        st.subheader("Rental counts at the threshold")
        st.write(
            f"Uniform draw • E(Y) = ΣyP(y) = {mean:,.2f} trips • Var(Y) = Σ(y−μ)²P(y) = {np.var(rentals):,.2f} trips²"
        )
        st.write(f"z = ({cutoff} − 0.5 − {mean:.2f}) / {sd:.2f} = {(cutoff-.5-mean)/sd:.3f}")
        normal_dist = stats.norm(loc=mean, scale=sd)
        estimate = normal_dist.sf(cutoff - 0.5)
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
        if test in [
            "One-sample t",
            "Welch independent t",
            "ANOVA",
            "Chi-square",
            "Pearson",
            "Spearman",
        ]:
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
        scope = (
            "Report sample • 240 dates" if report_sample else f"Full selection • {unit} • {year}"
        )
        st.caption(f"{scope} • Observations in this test: {len(test_data):,}")
        alpha = st.select_slider("Significance level", options=[0.01, 0.05, 0.10], value=0.05)
        if test != "Chi-square":
            metric = st.selectbox("Outcome", METRICS, format_func=lambda key: labels[key])
            values = test_data[metric]
        sparse_counts = False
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
            if mu is None:
                st.warning("Enter a benchmark mean.")
                return
            mu = float(mu)
            null = f"mean {labels[metric]} equals {mu}"
            result = stats.ttest_1samp(values, mu)
            show_interval(result, "the mean")
            st.write(
                f"Mean {float(values.mean()):,.3f} • Difference from benchmark {float(values.mean()) - mu:,.3f} • SE {float(values.sem()):,.3f}"
            )
            if len(values) <= 5000:
                st.caption(
                    f"Shapiro–Wilk p = {stats.shapiro(values).pvalue:.4g}. A small p suggests non-normality."
                )
        elif test == "Welch independent t":
            group = st.selectbox("Binary factor", ["Day type", "holiday"])
            parts = []
            for name, part in test_data.groupby(group):
                parts.append(part[metric])
            st.dataframe(test_data.groupby(group)[metric].agg(["mean", "median", "std", "size"]))
            null = "both group means are equal"
            if group == "Day type":
                # Subtract the other-day mean from the working-day mean.
                parts = [
                    test_data.loc[test_data[group] == name, metric]
                    for name in ["Working", "Other"]
                ]
            result = stats.ttest_ind(*parts, equal_var=False)
            show_interval(result, "the difference")
            order = "Working minus other" if group == "Day type" else "Non-holiday minus holiday"
            st.write(f"{order} = {parts[0].mean()-parts[1].mean():,.2f} for this selection.")
            if report_sample and metric == "cnt" and group == "Day type":
                st.caption(
                    f"Across all dates the gap is {day.groupby('workingday').cnt.mean().diff().iloc[1]:.2f}. The p-value below applies only to the sample."
                )
        elif test == "ANOVA":
            group = st.selectbox("Factor", ["Season", "Weather", "mnth", "weekday"])
            st.dataframe(test_data.groupby(group)[metric].agg(["mean", "median", "std", "size"]))
            null = "all group means are equal"
            parts = []
            for name, part in test_data.groupby(group):
                parts.append(part[metric])
            result = stats.f_oneway(*parts)
            if min(map(len, parts)) < 5:
                st.warning(
                    "At least one group has fewer than five observations. Interpret cautiously."
                )
            else:
                st.caption(
                    f"Unequal-variance ANOVA p = {stats.f_oneway(*parts,equal_var=False).pvalue:.4g}"
                )
        elif test == "Chi-square":
            a = st.selectbox("First category", ["Season", "Weather", "Day type"])
            b = st.selectbox(
                "Second category", [j for j in ["Season", "Day type", "Weather"] if j != a]
            )
            table = pd.crosstab(test_data[a], test_data[b])
            st.dataframe(table)
            null = f"{a} and {b} are independent"
            result = stats.chi2_contingency(table, correction=False)
            st.write(
                f"Smallest expected count = {result.expected_freq.min():.3f} • df = {result.dof}"
            )
            st.dataframe(
                pd.DataFrame(result.expected_freq, index=table.index, columns=table.columns)
            )
            sparse_counts = result.expected_freq.min() < 5
            if sparse_counts:
                st.warning(
                    "Some expected counts are below five. The chi-square approximation may be unreliable."
                )
        else:
            second = st.selectbox(
                "Second measurement",
                [j for j in METRICS if j != metric],
                index=2,
                format_func=lambda key: labels[key],
            )
            null = f"{test} correlation is zero"
            if test == "Pearson":
                result = stats.pearsonr(values, test_data[second])
            else:
                result = stats.spearmanr(values, test_data[second])
        if test in ["ANOVA", "Welch independent t"]:
            st.caption(
                f"Median Levene p = {stats.levene(*parts).pvalue:.4g}. A small value suggests unequal spread."
            )
        alternatives = {
            "One-sample t": "the mean differs from the benchmark",
            "Welch independent t": "the two means differ",
            "ANOVA": "at least one mean differs",
            "Chi-square": "the categories are associated",
            "Pearson": "the linear correlation differs from zero",
            "Spearman": "the rank correlation differs from zero",
        }
        st.write("H₀ • " + null)
        st.write("H₁ • " + alternatives[test])
        statistic = float(result.statistic)
        p_value = float(result.pvalue)
        st.write(f"Statistic = {statistic:.4f} • p = {p_value:.4g}")
        if not np.isfinite(p_value) or sparse_counts:
            st.warning("Decision withheld. Choose groups with adequate counts and variation.")
        elif p_value < alpha:
            st.info(
                f"Reject H₀ at {alpha:.0%}. This selection supports the alternative that {alternatives[test]}."
            )
        else:
            st.info(
                f"Fail to reject H₀ at {alpha:.0%}. Insufficient evidence that {alternatives[test]}. This does not establish equality or independence."
            )
        if test in ["Pearson", "Spearman"]:
            st.write(
                f"{labels[metric]} and {labels[second]} show a {'positive' if statistic>0 else 'negative' if statistic<0 else 'zero'} {test} association. Inspect the scatter plot for unusual values and curves."
            )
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
            "Calendar comparisons",
            "Season and weather plots",
            "Hourly patterns",
            "Probability",
            "Binomial distribution",
            "Normal distribution",
            "Sampling and confidence interval",
            "One-sample t-test",
            "Welch test",
            "ANOVA",
            "Chi-square",
            "Correlations and heatmap",
        ]
        st.caption(
            "Run the notebook in order. The examples use the original data, independent of the dashboard filters."
        )
        selected = st.selectbox("Notebook example", titles)
        st.code("".join(examples[titles.index(selected)]["source"]), language="python")


if __name__ == "__main__":
    main()
