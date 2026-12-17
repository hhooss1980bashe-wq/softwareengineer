# What does one row mean?
from readable import daily_rentals

# 1. Read the daily table. Each row describes one date.
day = daily_rentals()

# 2. Show the first five dates and their rental counts.
print(day[["Date", "Casual", "Registered", "Total rentals"]].head())

# 3. Check the first day by hand.
casual = day["Casual"][0]
registered = day["Registered"][0]
total = casual + registered
print("First day:", casual, "+", registered, "=", total)

# 4. Count the days and add up the rentals.
print("Number of days:", len(day))
print("Total rentals:", sum(day["Total rentals"]))

# Try changing head() to head(10). Does the number of days change?
