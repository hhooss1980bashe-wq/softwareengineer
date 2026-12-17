# Bike sharing demand in Washington, DC

**[Open the live Bike Sharing Demand GUI](https://dc-bike-sharing-demand.streamlit.app/)**

Explore the data, view charts, calculate probabilities, and run hypothesis tests directly in your browser. No installation is required.

This Probability and Statistics project analyzes Capital Bikeshare trips in 2011 and 2012. The notebook covers data quality, descriptive statistics, probability, sampling, hypothesis tests and environmental associations.

| File | Purpose |
| --- | --- |
| analysis.ipynb | Executed statistical analysis and charts |
| Bike_Sharing_Report.pdf | Report on the original daily and hourly data |
| Bike_Sharing_Presentation.pptx | Presentation with speaker notes |
| app.py | Four-tab Streamlit app |
| GUIDE.md | Presentation practice and discussion questions |

## Run on Windows

Extract the complete package. With Python 3.12 or later and the Windows Python launcher installed, double-click Start.cmd. It creates a virtual environment, installs packages, checks the data and launches the app. Open the local URL printed in the terminal in Chrome. Press Ctrl+C there to stop the server.

Alternatively, in an activated virtual environment run:

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Run jupyter lab analysis.ipynb to open the notebook. Run python build_deliverables.py to rebuild the report and PowerPoint.

## Data

The package contains the unchanged UCI archive. For a Git checkout, get the [original ZIP](https://archive.ics.uci.edu/static/public/275/bike%2Bsharing%2Bdataset.zip) and place it in dataset/.

Fanaee-T, H. (2013). [Bike Sharing](https://doi.org/10.24432/C5W894). UCI Machine Learning Repository. CC BY 4.0. The project uses the UCI source page's calendar mapping (code 3 is summer). The archive readme uses different names.

## App

Select a year and choose day or hour. The explorer flags unusual observations. The visuals tab builds charts for selected variables. The probability tab changes the demand cutoff and event conditions. The testing lab supports one-sample and Welch t tests, ANOVA, chi-square, Pearson and Spearman methods at 1%, 5% and 10%.

![Streamlit dashboard showing the daily rental histogram](docs/gui-preview.jpg)

## Git

The package includes history.bundle with the local history, branches and existing tags. From the extracted package, run git clone history.bundle bike-history, then git -C bike-history log --oneline --all --graph. Use the packaged source directory for immediate access to the UCI archive.

For course submission, each member should document their own contribution through a GitHub pull request. The bundle records local work.
