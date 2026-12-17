from scipy.stats import ttest_1samp
from data import load

# Week 9/10. Use the daily rental counts as the sample.
day, hour = load()
sample_rentals = day["cnt"]

# H0: Mean daily rentals = 4000
# H1: Mean daily rentals differ from 4000
pop_mean = 4000

t_stat, p_value = ttest_1samp(sample_rentals, pop_mean)

print("t-statistic:", round(t_stat, 4))
print("p-value:", p_value)

if p_value < 0.05:
    print("Reject H0 at the 5% significance level.")
else:
    print("Fail to reject H0 at the 5% significance level.")

# Classroom example. The test assumes independent observations.
# Real rental counts on nearby days may be related.
