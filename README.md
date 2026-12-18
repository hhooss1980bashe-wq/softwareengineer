# Bike sharing demand in Washington, DC

**[Open the live dashboard](https://dc-bike-sharing-demand.streamlit.app/)**

[Statistical notebook](analysis.ipynb) · [PDF report](https://github.com/hhooss1980bashe-wq/softwareengineer/blob/main/Bike_Sharing_Report.pdf) · [PowerPoint slides](https://github.com/hhooss1980bashe-wq/softwareengineer/blob/main/Bike_Sharing_Presentation.pptx)

## Where to start

Open **analysis.ipynb** to read the calculations and explanations in order. The notebook covers data quality, descriptive statistics, probability, sampling, hypothesis tests and correlations. It includes the results and graphs.

Open **app.py** for the interactive version. At the bottom of the dashboard, expand **Python examples from the notebook** to see the code for a selected calculation.

## Run locally

Extract the project first. In the project folder, use Python 3.12 or later and run these commands in the PyCharm terminal.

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

1. **Data explorer** — Choose Day and Both years. The mean is 4,504.3 rentals per day. Expand the filters to inspect missing values or unusual observations.
2. **Descriptive statistics & visuals** — Choose Bar chart, Total rentals and Season. Summer has the highest average, about 5,644 rentals per day.
3. **Probability calculator** — Set the threshold to 5,000. Of 731 days, 286 reached it. For seven independent draws with replacement, the probability of exactly three successes is about 28.8%.
4. **Hypothesis testing lab** — Enable the report sample of 240 dates for the one-sample t-test, Welch test and ANOVA. Select Total rentals and 5%. Use Day type for Welch and Season for ANOVA. Expand the confidence interval to see the weighted estimate. For Pearson and Spearman use both years of daily data.

The confidence interval estimates the mean across historical dates. Time dependence limits the interpretation of the tests, and correlations cannot establish causation.

## Dashboard preview

![Daily rental histogram from the GUI release](https://raw.githubusercontent.com/hhooss1980bashe-wq/softwareengineer/56293bc25d43a8fea836d4ef6f27679e78aff0f3/docs/gui-preview.jpg)

[Notebook milestone](https://github.com/hhooss1980bashe-wq/softwareengineer/tree/v1.0-notebook) · [GUI milestone](https://github.com/hhooss1980bashe-wq/softwareengineer/tree/v2.0-gui) · [Project history](https://github.com/hhooss1980bashe-wq/softwareengineer/commits/main/)
