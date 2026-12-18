# Week 9/10. Is the mean daily rental count different from 4000?
from scipy.stats import ttest_1samp
from data import load

# 1. State the hypotheses before looking at the result.
# H0: The population mean is 4000.
# H1: The population mean differs from 4000.
day, hour = load(verbose=False)
# Take 10 days from each of 24 months. The seed repeats the notebook sample.
months = day.groupby(["yr", "mnth"])
sample = months.sample(n=10, random_state=42)
sample_rentals = sample["cnt"]
print("Sample size:", len(sample_rentals))
# This test gives each month equal weight. The confidence interval weights by month length.
pop_mean = 4000
alpha = 0.05

# 2. Perform the two-sided one-sample t-test.
t_stat, p_value = ttest_1samp(sample_rentals, pop_mean)
print("Sample mean:", round(sample_rentals.mean(), 2))
print("t-statistic:", round(t_stat, 4))
print("p-value:", p_value)

# 3. Compare the p-value with the significance level.
if p_value < alpha:
    print("Reject H0. The sample supports a different mean.")
else:
    print("Fail to reject H0. There is insufficient evidence of a difference.")

# Nearby dates may be related, so treat this independence-based test as exploratory.
