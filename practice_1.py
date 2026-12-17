import numpy as np

# Week 2, example 1. Each number is the total rentals for one day.
# January 1 to January 5, 2011
data = np.array([985, 801, 1349, 1562, 1600])

# 1. Arithmetic mean
arithmetic_mean = np.mean(data)

# 2. Median
median = np.median(data)

# Print results
print("Daily rentals:", data)
print("Arithmetic mean:", arithmetic_mean)
print("Median:", median)

# Practice: change 1600 to 1700. Predict which result will change.
