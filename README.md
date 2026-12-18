# Bike Sharing Demand Analysis

Probability and Statistics

Ahmed Hoshyar, Ronya Idris and Payam Kayfi

We study completed Capital Bikeshare trips in Washington, DC, during 2011 and 2012. When did rentals peak, how did weather and the calendar relate to trips, and how accurately could 240 sampled dates estimate average demand?

**[Open the live dashboard](https://dc-bike-sharing-demand.streamlit.app/)**

[Statistical notebook](analysis.ipynb) · [Dashboard code](app.py)

The PDF report and PowerPoint slides are submitted separately by email.

## Where to start

Open **analysis.ipynb** to read the calculations and explanations in order. The notebook covers data quality, descriptive statistics, probability, sampling, hypothesis tests and correlations. It includes the results and graphs.

Open **app.py** for the interactive version. At the bottom of the dashboard, expand **Python examples from the notebook** to see the code for a selected calculation.

### Reading the Python examples

Run the 39 code cells in order. Each starts with the same title you will see in the dashboard’s example menu. The notebook uses fixed data for the report. The dashboard repeats the calculations for the filters you choose.

| Topic | Notebook cells | Where to look in app.py |
| --- | --- | --- |
| Read and check the two tables | 1–5 | `load`, `validate`, `data_explorer` |
| Describe and plot rentals | 6–15 | `unusual`, `descriptive_statistics`, `chart` |
| Count events and calculate probabilities | 16–23 | `probability_calculator` |
| Sample dates and compare groups | 24–34 | `hypothesis_tests` |
| Explore correlations | 35–39 | `chart`, `hypothesis_tests` |

For example, cell 16 counts all days with light rain or snow, then counts how many of those days reached 5,000 rentals. Dividing the second count by the first gives the conditional probability. In the app, the same calculation uses the selected category and cutoff.

## Run locally

Extract the project first. In the project folder, use Python 3.12–3.14 (tested with 3.14.8) and run these commands in the PyCharm terminal.

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

To rerun the notebook, start JupyterLab in the same folder with the command below. Select the notebook and run all cells in order.

    python -m jupyter lab analysis.ipynb

## Data

[H. Fanaee-T, Bike Sharing (2013), UCI Machine Learning Repository](https://doi.org/10.24432/C5W894), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The two original CSV files describe the same 3,292,679 rentals. Use one table at a time to avoid double counting.

| File | One row represents | Rows | Original columns |
| --- | --- | ---: | ---: |
| [day.csv](dataset/day.csv) | One date | 731 | 16 |
| [hour.csv](dataset/hour.csv) | One recorded hour | 17,379 | 17 |

Season codes 1 through 4 correspond to winter, spring, summer and fall using the calendar labels on the UCI page. Weather code 3 includes light rain or snow. Temperature, apparent temperature, humidity and wind speed use the original normalized scales.

[Download the labeled Excel workbook](https://raw.githubusercontent.com/hhooss1980bashe-wq/softwareengineer/56293bc25d43a8fea836d4ef6f27679e78aff0f3/dataset/Bike_Rentals.xlsx)

## Reproduce the findings

1. **Data explorer** — Choose Day and Both years. The mean is 4,504.35 rentals per day. Expand the filters to inspect missing values or unusual observations.
2. **Descriptive statistics & visuals** — Choose Bar chart, Total rentals and Season. Summer has the highest average, about 5,644 rentals per day.
3. **Probability calculator** — Set the threshold to 5,000. Of 731 days, 286 reached it. For seven independent draws with replacement, the probability of exactly three successes is about 28.8%.
4. **Hypothesis testing lab** — Enable the report sample of 240 dates for the one-sample t-test, Welch test and ANOVA. Select Total rentals and 5%. Use Day type for Welch and Season for ANOVA. Expand the confidence interval to see the weighted estimate. For Pearson and Spearman use both years of daily data.

The confidence interval estimates the mean across historical dates. Time dependence limits the interpretation of the tests, and correlations cannot establish causation.

## What the results mean

### How much did daily rentals vary?

Across 731 dates, the mean was **4,504.35 rentals per day** and the median was **4,548**. Those two numbers are close, but daily totals varied widely. The sample standard deviation was **1,937.21 rentals**, and the middle half of dates ranged from 3,152 to 5,956 rentals.

The 1.5 × IQR rule flagged 505 hourly counts and no daily totals. A busy hour can occur on an otherwise ordinary day. We kept the flagged hours because a high count alone does not establish a recording error.

### When were bikes busiest?

In [Figure 7 of the notebook](analysis.ipynb), each point averages rentals recorded at the same hour across days of one type. Read down a column to compare the two lines at the same time.

| Day type | 08:00 | 13:00 | 17:00 |
| --- | ---: | ---: | ---: |
| Working days | 477.0 | 198.4 | **525.3** |
| Weekends and holidays | 105.7 | **372.7** | 323.5 |

On working days, average rentals dipped at midday between two peaks. On weekends and holidays, demand peaked at 13:00, four hours earlier than the working-day maximum. The pattern is consistent with commuting, but the records do not tell us why people traveled.

### Other findings

- **Season and weather.** The daily summer mean was 5,644.3. Daily averages for clear or partly cloudy weather and light rain or snow were 4,876.8 and 1,803.3.
- **Probability.** The high-demand fraction was 286/731 (39.12%), with 60.88% below the cutoff. In the probability calculator choose Category, Summer and Working to get 131/731 (17.92%). Switch to the 5,000 threshold and light rain or snow to get 0/21. This small group cannot rule out high demand in future wet weather. Independent draws gave 28.79% for exactly three successes in seven draws. The normal estimate of 39.91% concerns a single high day. The Q-Q plot shows tail departures.
- **Sampling.** In the testing lab select the report sample. Ten dates per year-month with seed 42 give a weighted mean of 4,421.0 and an approximate 95% interval of 4,316.2 to 4,525.8 rentals per day. The equally weighted months give 4,413.7.
- **Inference.** The one-sample comparison with 4,000 gives p = 0.00112. The sampled working-day gap is 442.8 trips (Welch p = 0.0841). Across all 731 dates the observed gap is 254.65. Seasonal ANOVA gives p = 2.79e-21. Only the benchmark and seasonal tests pass 0.05/3. The separate exploratory chi-square check of season and day type gives p = 0.5135 in the sample.
- **Association.** Full-day Pearson coefficients for temperature, humidity and wind are 0.627, −0.101 and −0.235. Spearman coefficients are 0.622, −0.098 and −0.217. Within summer the linear temperature association is near zero. Shared timing, related dates and changes between years limit generalization.

The nominal 24-hour grid has 165 absent slots. Recorded hours reconcile to all daily totals. Both original files match the [UCI archive](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip). The archive's season names conflict with its dates. We use the [UCI webpage](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) and calendar transitions. We do not reverse the conflicting temperature scales. See report pages 3–4 for the dictionary.

### How does the rental threshold affect wet days?

In the probability calculator, choose **Day**, **Both years** and **Light rain/snow** under Weather. Compare the same 21 wet dates at two rental thresholds.

| Minimum rentals | All dates | Dates with light rain or snow |
| --- | ---: | ---: |
| 4,000 | 452 / 731 (61.83%) | 2 / 21 (9.52%) |
| 5,000 | 286 / 731 (39.12%) | 0 / 21 (0%) |

Changing the rental threshold leaves the share of wet dates unchanged at 21 / 731 (2.87%). The two wet dates that reached 4,000 rentals both fell below 5,000. With only 21 wet dates, we cannot rule out higher demand on a future wet day.

<!-- Codex-assisted example for issue #12. -->

## Dashboard screenshots

![Data explorer with daily trips and the four tabs](https://raw.githubusercontent.com/hhooss1980bashe-wq/softwareengineer/main/docs/explorer.jpg)

![Daily rental histogram and dynamic interpretation](https://raw.githubusercontent.com/hhooss1980bashe-wq/softwareengineer/main/docs/histogram.jpg)

## Files and verification

The six-file project contains analysis.ipynb, app.py, requirements.txt, this README and the two original CSVs in dataset/. Extract it before opening the folder in PyCharm. The repository also includes screenshots, project links and [dashboard tests](https://github.com/hhooss1980bashe-wq/softwareengineer/blob/main/tests/dashboard.py). In a full clone, run the following command after installing the requirements.

    python tests/dashboard.py

## Team review and history

| Team member | Selected work on GitHub |
| --- | --- |
| Ahmed Hoshyar | [Compare two demand thresholds](https://github.com/hhooss1980bashe-wq/softwareengineer/commit/52128ad) and [test the dashboard](https://github.com/hhooss1980bashe-wq/softwareengineer/pull/13) |
| Ronya Idris | [Calculate the complement of event B](https://github.com/hhooss1980bashe-wq/softwareengineer/commit/7b769a9) and [explain wet-day probabilities](https://github.com/hhooss1980bashe-wq/softwareengineer/commit/f7e6c20) |
| Payam Kayfi | [Add the median to the ANOVA group summary](https://github.com/hhooss1980bashe-wq/softwareengineer/pull/17) |

The project history includes Codex-assisted work. The final integration also adds the median and sample standard deviation to the Welch table. Welch’s test compares means. The median and standard deviation help describe each group.

[Notebook milestone](https://github.com/hhooss1980bashe-wq/softwareengineer/tree/v1.0-notebook) · [GUI milestone](https://github.com/hhooss1980bashe-wq/softwareengineer/tree/v2.0-gui) · [Project history](https://github.com/hhooss1980bashe-wq/softwareengineer/commits/main/) · [Releases](https://github.com/hhooss1980bashe-wq/softwareengineer/releases)

The current analysis includes checks for time dependence and sparse cells. The calculator supports categorical events.
