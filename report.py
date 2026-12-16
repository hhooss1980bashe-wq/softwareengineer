"""Build a provisional report from the separately documented summaries."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from summary import *

pdf = Canvas("Bike_Demand_Draft.pdf", pagesize=(595,842))
pdf.setTitle("Bike sharing demand | Published summary analysis")
navy,teal = "#112F46","#00786E"
def line(x,y,text,size=11,bold=False,color=navy):
    pdf.setFont("Helvetica-Bold" if bold else "Helvetica",size)
    pdf.setFillColor(color)
    pdf.drawString(x,y,text)
def page(i,title):
    global y
    if i>1:
        assert y>47,y
        pdf.showPage()
    line(46,794,"PROBABILITY AND STATISTICS    /    WASHINGTON, DC    /    2011-2012",10,True,teal)
    line(46,744,title,26,True)
    line(46,32,"DRAFT    /    Published summaries only. Original CSV analysis pending.",9,True,teal)
    line(525,32,str(i),10,True)
    y=703
def section(title):
    global y
    line(46,y,title,15,True,teal)
    y-=24
def para(text):
    global y
    for row in simpleSplit(text,'Helvetica',11.5,502):
        line(46,y,row,11.5)
        y-=16
    y-=13
def bars(labels,values):
    global y
    for label,value in zip(labels,values):
        line(46,y,label,11,True)
        pdf.setFillColor(teal)
        pdf.rect(182,y-2,value/6000*288,12,fill=1,stroke=0)
        line(478,y,f'{value:,.1f}',11,True)
        y-=23
    y-=9
page(1,'Bike sharing demand')
section('Which days saw the most rentals?')
para('Summer averaged 5,644 trips per day, about 3,040 more than winter. Clear or partly cloudy days averaged 3,074 more trips than days with light rain or snow. Both contrasts describe historical trips. Weather, season and growth in ridership overlap.')
section('Data and scope')
para('Hadi Fanaee-T published the Capital Bikeshare records through UCI. The daily file has 731 rows and 16 fields. The hourly file has 17,379 rows and 17 fields. A rental is a trip, so one person can appear more than once. Adding both files would double count demand.')
para('The published daily analysis found no missing values in the columns it used and no duplicate dates. Our notebook separately checks both complete tables, verifies that casual plus registered rentals equal total trips and reconciles hourly counts by date. Those checks still require the original files.')
section('Mean daily rentals by calendar season')
bars(['Winter (code 1)','Spring (code 2)','Summer (code 3)','Fall (code 4)'],season)
para('The four groups contain 181, 184, 188 and 178 days respectively. Means account for unequal group sizes. We use the calendar labels in the published analysis. The archive README calls code 3 fall, so the numeric code matters when comparing studies.')
section('Change over time')
para('The average rose from 3,406 trips per day in 2011 to 5,600 in 2012. The difference of 2,194 trips makes year an important comparison variable. The notebook samples every month of both years to avoid concentrating on a single period.')
page(2,'Daily variation and weather')
section('Where does a typical day fall?')
para(f'The mean of {mean:,.1f} trips divides total rentals by 731. The median of 4,548 splits the sorted days in half. The middle 50% ran from 3,152 to 5,956 trips, a width of 2,804. The smallest and largest totals were 22 and 8,714, a range of 8,692 trips.')
para(f'Sample variance was {sd**2:,.0f} trips squared. Its square root, the sample standard deviation, was {sd:,.1f} trips. For a random draw from all 731 dates the expected count is {mean:,.1f}. Dividing squared deviations by 731 instead of 730 gives a population variance of {pop_var:,.0f} trips squared.')
para('The lower and upper outlier fences equal the quartiles minus or plus 1.5 times 2,804. Both extremes lie inside -1,054 and 10,162. No daily totals meet this outlier rule, even though a day with only 22 rentals deserves attention.')
section('Mean rentals per day by weather')
bars(['Clear or fair','Mist or clouds','Light rain or snow'],weather)
para('The three groups contain 463, 247 and 21 days respectively. Only 21 observations support the wet-weather estimate, and rain and snow share a category. Severe weather has no daily observations. Its mean is unknown.')
section('Working days and other days')
bars(['Working','Other'],[4584.8,other])
para(f'Weighting the 210 non-holiday weekend days and 21 holidays by their counts gives {other:,.1f} trips per other day. The 500 working days averaged {4584.8-other:,.1f} more trips, a gap of {(4584.8/other-1):.1%}. Daily totals alone cannot locate commute peaks.')
page(3,'Probability and inference')
section('The denominator changes the question')
para(f'A random day was clear or partly cloudy with probability 463/731 = {p:.1%}. The complement was {1-p:.1%}. Summer and clear weather occurred together on 136/731 = {joint:.1%} of all dates. Restricting attention to summer gives 136/188 = {conditional:.1%} clear days.')
para(f'For seven independent draws with replacement, the chance of exactly five clear days is 21 x p^5 x (1-p)^2 = {binomial:.1%}. There are 21 ways to choose five positions. Real consecutive days can share weather, so the example does not describe a particular week.')
para(f'A normal curve fitted to the reported mean and SD puts {normal:.1%} above 4,999.5 trips. This half-unit cutoff approximates counts of 5,000 or more. The curve also permits negative counts, so the notebook compares it with actual frequencies and a Q-Q plot.')
section('Two checks using published group counts and means')
para(f'Weather ANOVA compares variation between the three means with variation within groups. F(2, 728) = {weather_f:.2f}, p < 0.001. At 5%, reject equal means. This does not identify which pairs differ. The estimate uses rounded group means.')
para(f'Under independence, each season should have about {p:.1%} clear days. Observed and expected counts give chi-square(3) = {chi:.2f}, p = {prob:.4f}. At 5%, reject independence. This supports considering season when comparing weather groups. Serial dependence makes both tests exploratory.')
section('What remains to verify')
para('The original rows are needed for the modes, extreme percentiles, hourly profiles, high-demand events, 240-day stratified sample, 95% interval, sample tests and Pearson and Spearman correlations. The notebook implements these analyses. No sample results are assumed here.')
section('Sources and reproducibility')
for label,url in [('UCI Bike Sharing, H. Fanaee-T (2013), CC BY 4.0','https://doi.org/10.24432/C5W894'),('Published group counts and means, RStudio analysis','https://rstudio-pubs-static.s3.amazonaws.com/1482501_63467e11062345a78dc069fa1df0f20b.html'),('Daily descriptive statistics, Course Sidekick','https://www.coursesidekick.com/arts-humanities/29426762')]:
    line(46,y,label,10,True,teal)
    pdf.linkURL(url,(46,y-2,450,y+11))
    y-=16
assert y>44,y
pdf.save()
