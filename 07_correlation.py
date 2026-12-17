# Week 9/10. Do warmer days tend to have more rentals?
import numpy as np
from readable import daily_rentals

day = daily_rentals()
X = np.array(day["Temperature index"])
Y = np.array(day["Total rentals"])

# 1. Select the covariance of X and Y from the covariance matrix.
cov_xy = np.cov(X, Y, ddof=1)[0, 1]

# 2. Calculate both sample standard deviations.
s_x = np.std(X, ddof=1)
s_y = np.std(Y, ddof=1)

# 3. Pearson correlation = covariance divided by the product of the SDs.
r = cov_xy / (s_x * s_y)
print("Covariance:", round(cov_xy, 3))
print("Temperature index SD:", round(s_x, 3))
print("Daily rentals SD:", round(s_y, 3))
print("Pearson correlation:", round(r, 3))

# Positive r means the two measurements tend to rise together.
# Correlation alone cannot establish causation.
