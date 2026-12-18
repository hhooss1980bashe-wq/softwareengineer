# Learn the bike project in PyCharm

Start with 01_dataset.py. Right-click the file and choose Run. Read the numbers in the Run window.
Run one file at a time. Each lesson starts from the same daily records. You can change a practice value and run again without editing the source dataset.

## Read these three lines first

    day = daily_rentals()
    data = np.array(day["Total rentals"])
    arithmetic_mean = np.mean(data)

1. Read the daily table. The helper in readable.py opens the original dataset through data.py and gives its columns readable names.
2. Take the Total rentals column and put its 731 numbers in a NumPy array.
3. Add the numbers and divide by 731. The variable arithmetic_mean holds the answer. Use print(arithmetic_mean) to see it.

## Lessons and checks

| File | What to explain after running it | Check |
|---|---|---|
| 01_dataset.py | What does one row mean? | On January 1, 331 casual plus 654 registered rentals gives 985. |
| 02_mean_median_mode.py | Why does the mean change when you include more days? | The first five days average 1,259.4. All 731 average 4,504.35. The median is 4,548. |
| 03_variance_standard_deviation.py | Why use ddof=1? | Sample variance divides by 730. Sample SD is 1,937.21 rentals. |
| 04_probability.py | What changes when we condition on wet weather? | The denominator falls from 731 to 21 days. None of those 21 reached 5,000 rentals. |
| 05_distributions.py | What counts as a success? | The chance of exactly three high-demand days in seven independent draws with replacement is about 28.8%. |
| 06_hypothesis_testing.py | What does the test compare? | Test a mean of 4,000 at 5%. The t statistic is 3.298 using 240 sampled dates. Nearby days can be related, so interpret cautiously. |
| 07_correlation.py | What does a positive r mean? | Warmer days tend to have more rentals. The correlation of 0.627 does not establish cause. |
| 08_graphs.py | What does each dot represent? | Each dot is a single date. Close the figures after viewing them. |

## Compare with the GUI

Run Start.cmd and open the local address shown in the terminal. Select Day and Both years.
The Python lessons tab displays the same eight scripts. The other tabs use the filters you select.
For lesson 05, compare the observed fraction of at least 5,000 rentals with the probability calculator.
Set seven draws and three successes. Each success means at least 5,000 rentals.
For lesson 06, select One-sample t, enable the report sample, and choose Total rentals and 4000. With the sample off, the test uses all selected records.
For lesson 07, select Pearson, Total rentals and Temperature index.

The notebook contains the full analysis including sampling and additional tests.
The optional summary.py checks rounded published results. The lessons use the original records.
