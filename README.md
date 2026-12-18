# Bike sharing demand in Washington, DC

**[Open the live Bike Sharing Demand GUI](https://dc-bike-sharing-demand.streamlit.app/)**

[Start with the eight Python lessons](START_HERE.md) · [Download the Excel dataset](https://github.com/hhooss1980bashe-wq/softwareengineer/raw/refs/heads/main/dataset/Bike_Rentals.xlsx)

Explore daily or hourly rentals, view charts, calculate probabilities and run statistical tests. The Python lessons tab shows the source code for each lesson.

This Probability and Statistics project analyzes Capital Bikeshare trips in 2011 and 2012. The notebook covers data quality, descriptive statistics, probability, sampling, hypothesis tests and environmental associations.

| File | Purpose |
| --- | --- |
| analysis.ipynb | Executed statistical analysis and charts |
| [Report](https://github.com/hhooss1980bashe-wq/softwareengineer/blob/main/Bike_Sharing_Report.pdf) | Report on the original daily and hourly data |
| [Slides](https://github.com/hhooss1980bashe-wq/softwareengineer/blob/main/Bike_Sharing_Presentation.pptx) | Presentation with speaker notes |
| app.py | Five-tab Streamlit app |
| GUIDE.md | Presentation practice and discussion questions |

## Run on Windows

Extract the complete package. With Python 3.12 or later and the Windows Python launcher installed, double-click Start.cmd. It creates a virtual environment, installs packages, checks the data and launches the app. If your browser does not open automatically, use the local URL printed in the terminal. Press Ctrl+C there to stop the server.

Alternatively, in an activated virtual environment run:

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Run jupyter lab analysis.ipynb to open the notebook. Run python build_deliverables.py to rebuild the report and PowerPoint in the separate Submission folder.

## Data

The original UCI ZIP is included in dataset/. The Excel workbook presents the same rentals by day and by recorded hour. Each sheet covers the same 3,292,679 trips. Use one sheet at a time.

Fanaee-T, H. (2013). [Bike Sharing](https://doi.org/10.24432/C5W894). UCI Machine Learning Repository. CC BY 4.0. The project uses the UCI source page's calendar mapping (code 3 is summer). The archive readme uses different names.

## App

Select a year and choose day or hour. The explorer flags unusual observations. The visuals tab builds charts for selected variables. The probability tab changes the demand cutoff and event conditions. The testing lab supports one-sample and Welch t tests, ANOVA, chi-square, Pearson and Spearman methods at 1%, 5% and 10%.

### Reproduce the report

In the hypothesis testing lab, enable **Use the report sample (240 days)** for the benchmark, Welch and ANOVA tests. Use total rentals, a 5% level, a benchmark of 4,000, Day type for Welch and Season for ANOVA. The sample covers ten dates per month for both years. Expand the confidence interval to see how weighting by month length estimates the historical daily mean. The report sample overrides sidebar filters for this test only. For correlations, use Day and Both years to include all 731 dates.

## Project history

[View commits on GitHub](https://github.com/hhooss1980bashe-wq/softwareengineer/commits/main/). Each team member should document their own contribution through a pull request.
