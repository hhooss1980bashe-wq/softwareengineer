# Bike sharing demand in Washington, DC
Probability and Statistics • 2011–2012

Which season has the highest mean? Do working days differ in volume or timing? How do weather and demand move together?

Source: Hadi Fanaee-T, [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository (2013), CC BY 4.0. Use the original day.csv and hour.csv. Counts are rentals, not distinct riders.
## Status

This package contains a classroom-style notebook, a four-tab Streamlit application, tests and preliminary slides and report. The drafts use published daily summaries. They do not claim that the notebook ran on the original files. See GUIDE.md for discussion questions and outstanding checks.

## Run on Windows

1. Extract this whole project and put the original [UCI dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) ZIP in dataset/ or place both CSVs there.
2. With Python 3.12 and the Python launcher installed, double-click Start.cmd. The first run needs internet for packages. It creates a local virtual environment, runs the tests, validates data, executes analysis.ipynb in place and starts Streamlit. Open the displayed local URL in Chrome.
3. To inspect the notebook in a separate window use .venv\Scripts\jupyter.exe lab analysis.ipynb from this folder. Stop the server with Ctrl+C.

Manual commands in an active Python environment:

    python -m pip install -r requirements.txt
    python -m unittest -v
    jupyter lab analysis.ipynb
    python -m streamlit run app.py

## App tour

The sidebar selects year and observation unit. Data explorer filters the preview only. Visuals includes histogram, box, bar, scatter, heatmap, monthly and hourly plots. In Probability choose an event cutoff and a condition. The lab runs one-sample t, Welch t, ANOVA, chi-square, Pearson and Spearman tests at 1%, 5% or 10%. Screenshots are pending a real-data run.

## Reproducibility

Run python summary.py for independent aggregate checks and python report.py to rebuild the preliminary PDF. Group means are rounded in the [published analysis](https://rstudio-pubs-static.s3.amazonaws.com/1482501_63467e11062345a78dc069fa1df0f20b.html). Daily dispersion comes from this [summary table](https://www.coursesidekick.com/arts-humanities/29426762). The main notebook uses original observations only. Calendar season labels follow the published analysis, unlike the archive readme.

## Git

The delivery ZIP includes history.bundle alongside the source directory. Run git clone history.bundle bike-history from the extracted parent to restore commits, branch references and tags. Run git branch -a and git log --oneline --graph --all to inspect. The v1.0-notebook tag marks the initial notebook before classroom refactoring. Use main for the updated version. The v2.0-gui tag identifies the GUI source snapshot pending integration testing.

Local merges are not GitHub pull requests. No teammate contributions are attributed here. For submission each member should make a real change on a separate branch and open a pull request. Suggested changes include validating the final charts, reviewing statistical conclusions and adding verified GUI screenshots.
