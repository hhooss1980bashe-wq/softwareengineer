"""Independent calculations from rounded published summaries, not the raw CSVs."""
from math import comb, sqrt, exp, erfc
from statistics import NormalDist

n = 731
mean = 4504.348837
sd = 1937.211452
season = [2604.1,4992.3,5644.3,4728.2]
counts = [181,184,188,178]
weather = [4876.8,4035.9,1803.3]
clear = [111,113,136,103]
other = (210*4389.7 + 21*3735)/231
p = 463/n
joint = 136/n
conditional = 136/188
binomial = comb(7, 5)*p**5*(1-p)**2
normal = 1-NormalDist(mean,sd).cdf(4999.5)
pop_var = sd**2*(n-1)/n
# Pearson chi-square for a four-by-two contingency table
chi = 0
for total, observed in zip(counts,clear):
    expected = total*p
    chi += (observed-expected)**2/expected
    chi += (observed-expected)**2/(total-expected)
# Closed form survival probability for 3 degrees of freedom
prob = erfc(sqrt(chi/2)) + sqrt(2*chi/3.141592653589793)*exp(-chi/2)
# Between-group sum of squares and total squared deviations
ss_between = sum(k*(m-mean)**2 for k,m in zip(counts,season))
ss_total = (n-1)*sd**2
f_ratio = (ss_between/3) / ((ss_total-ss_between)/(n-4))
# Weather ANOVA has numerator df 2, allowing a simple exact upper tail
weather_ss = sum(k*(m-mean)**2 for k,m in zip([463,247,21],weather))
weather_f = (weather_ss/2) / ((ss_total-weather_ss)/(n-3))
weather_p = (1+2*weather_f/(n-3))**(-(n-3)/2)
if __name__ == '__main__':
    print('Other day mean, work gap:',other,4584.8-other)
    print('Clear, joint, conditional, binomial, normal:',p,joint,conditional,binomial,normal)
    print('Variance, population variance:',sd**2,pop_var)
    print('Chi-square, p, seasonal F, weather F and p:',chi,prob,f_ratio,weather_f,weather_p)
