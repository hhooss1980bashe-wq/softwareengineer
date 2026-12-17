# Week 2. What is a typical daily rental count?
import numpy as np
from scipy import stats
from readable import daily_rentals

# 1. Start with the first five days, as in the classroom example.
data = np.array([985, 801, 1349, 1562, 1600])
print("First five days:", data)
print("Five-day mean:", np.mean(data))

# 2. Now use all 731 days.
day = daily_rentals()
data = np.array(day["Total rentals"])

# 3. Arithmetic mean = total rentals divided by number of days.
arithmetic_mean = np.mean(data)
print("Arithmetic mean:", round(arithmetic_mean, 2))

# 4. Median = middle value after sorting.
median = np.median(data)
print("Median:", median)

# 5. A mode occurs most often. SciPy returns one value if several tie.
mode_result = stats.mode(data)
print("One mode:", mode_result.mode)
print("Number of days with this count:", mode_result.count)
all_modes = day["Total rentals"].mode()
print("How many values tie for the mode?", len(all_modes))

# Check the mean yourself with sum(data) / len(data).
