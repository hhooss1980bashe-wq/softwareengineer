# Pick a day at random. How likely is clear or partly cloudy weather?
from readable import daily_rentals

day = daily_rentals()
n = len(day)

# 1. A means clear/clouds. B means summer.
# Each comparison gives True or False for each day. True counts as 1.
A = day["Weather"] == "Clear/clouds"
B = day["Season"] == "Summer"
both = A & B

print("All days:", n)
print("Clear/cloudy days:", sum(A))
print("Summer days:", sum(B))
print("Clear/cloudy summer days:", sum(both))

# 2. For the joint probability, divide by all days.
p_A = sum(A) / n
p_both = sum(both) / n
print("P(A):", round(p_A, 4))
print("P(not A):", round(1 - p_A, 4))
print("P(A and B):", round(p_both, 4))

# 3. Given summer, only summer days belong in the denominator.
p_given = sum(both) / sum(B)
print("P(A given B):", round(p_given, 4))

# Try replacing Summer with Winter. Which denominator changes?
