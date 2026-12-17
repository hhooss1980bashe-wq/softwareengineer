# Weeks 5 and 6. How often will an event happen?
import numpy as np
from scipy import stats
from readable import daily_rentals

day = daily_rentals()
data = np.array(day["Total rentals"])

# 1. Select seven dates independently, replacing each date after drawing it.
# What is the chance of exactly five clear/cloudy days?
n = 7
k = 5
p = sum(day["Weather"] == "Clear/clouds") / len(day)
binom_dist = stats.binom(n=n, p=p)
probability = binom_dist.pmf(k)
print("P(X = 5):", round(probability, 5))
print("Expected clear/cloudy days:", round(binom_dist.mean(), 2))
print("Variance:", round(binom_dist.var(), 2))

# 2. Compare actual high demand with a normal approximation.
mean = np.mean(data)
sd = np.std(data, ddof=1)
actual = sum(data >= 5000) / len(data)

# The boundary between 4999 and 5000 is 4999.5.
normal_dist = stats.norm(loc=mean, scale=sd)
estimate = 1 - normal_dist.cdf(4999.5)
print("Observed fraction with at least 5000 rentals:", round(actual, 4))
print("Normal approximation:", round(estimate, 4))
