# What does the distribution look like? Can we see the correlation?
import matplotlib.pyplot as plt
from readable import daily_rentals

day = daily_rentals()
rentals = day["Total rentals"]
temperature = day["Temperature index"]

# 1. Count days in each rental interval.
plt.figure()
plt.hist(rentals, bins=18, edgecolor="white")
plt.title("Daily bicycle rentals in Washington, DC")
plt.xlabel("Rentals per day")
plt.ylabel("Number of days")
plt.tight_layout()

# 2. The line inside the box marks the median.
plt.figure()
plt.boxplot(rentals)
plt.title("Spread of daily rentals")
plt.ylabel("Rentals per day")
plt.xticks([1], ["2011 and 2012"])
plt.tight_layout()

# 3. Each dot represents one day.
plt.figure()
plt.scatter(temperature, rentals, alpha=0.5)
plt.title("Temperature and daily bicycle rentals")
plt.xlabel("Temperature index (0 to 1)")
plt.ylabel("Rentals per day")
plt.tight_layout()
plt.show()
