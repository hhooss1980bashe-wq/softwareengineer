import numpy as np
from data import load

# Load the two tables. Use only the daily table in this example.
day, hour = load()

# cnt contains the total number of rentals for each day.
data = np.array(day["cnt"])

# Week 2
arithmetic_mean = np.mean(data)
median = np.median(data)

print("Number of days:", len(data))
print("Arithmetic mean:", round(arithmetic_mean, 2))
print("Median:", median)

# Week 3
data_range = np.ptp(data)
sample_variance = np.var(data, ddof=1)
sample_sd = np.std(data, ddof=1)

print("Range:", data_range)
print("Sample variance:", round(sample_variance, 2))
print("Sample standard deviation:", round(sample_sd, 2))
