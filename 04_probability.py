# Lesson 04. Choose one of the 731 dates at random.
from readable import daily_rentals

day = daily_rentals()
n = len(day)

# 1. True counts as 1. Divide the number of high-demand days by all days.
high = day["Total rentals"] >= 5000
p = sum(high) / n
print("Days with at least 5000 rentals:", sum(high), "out of", n)
print("P(high demand):", round(p, 4))
print("P(below 5000):", round(1 - p, 4))

# 2. Joint probability. Both conditions must hold on the same date.
summer = day["Season"] == "Summer"
working = day["Day type"] == "Workday"
joint = sum(summer & working) / n
print("P(summer and workday):", round(joint, 4))

# 3. Conditional probability. Only the 21 wet days belong in the denominator.
wet = day["Weather"] == "Light rain/snow"
conditional = sum(high & wet) / sum(wet)
print("High-demand wet days:", sum(high & wet), "out of", sum(wet))
print("P(high demand given light rain or snow):", conditional)
# Zero observed cases do not make high demand impossible in future wet weather.
