# Week 3. How much do daily rentals vary?
import numpy as np
from readable import daily_rentals

day = daily_rentals()
data = np.array(day["Total rentals"])

# 1. Range = maximum minus minimum.
data_range = np.ptp(data)
print("Minimum:", np.min(data))
print("Maximum:", np.max(data))
print("Range:", data_range)

# 2. Use n for the full period and n - 1 for a sample.
var_population = np.var(data)
var_sample = np.var(data, ddof=1)
print("Population variance:", round(var_population, 2))
print("Sample variance:", round(var_sample, 2))

# 3. Standard deviation is the square root of variance.
sd_sample = np.std(data, ddof=1)
print("Sample standard deviation in rentals:", round(sd_sample, 2))

# 4. The middle 50 percent of the data lies between Q1 and Q3.
Q1 = np.percentile(data, 25)
Q3 = np.percentile(data, 75)
IQR = Q3 - Q1
print("Q1, Q3 and IQR:", Q1, Q3, IQR)
