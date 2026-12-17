"""Build the report and talk from the original UCI records."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from data import ROOT, describe

SOURCE = "Fanaee-T, H. (2013). Bike Sharing. UCI Machine Learning Repository. CC BY 4.0."
DOI = "https://doi.org/10.24432/C5W894"
FIGURES = ROOT / "figures"
SUBMISSION = ROOT.parent / "Submission"
if ROOT.parent.name == "work" and (ROOT.parent.parent / "outputs").is_dir():
    SUBMISSION = ROOT.parent.parent / "outputs" / "Submission"
NAVY = "#132B3F"
TEAL = "#087E79"


def run_analysis():
    """Use the same calculations and plots as the classroom notebook."""
    FIGURES.mkdir(exist_ok=True)
    charts = iter(["season", "weather", "hours", "normal", "temperature", "heatmap"])
    original_show = plt.show

    def save_chart():
        plt.savefig(FIGURES / (next(charts) + ".png"), dpi=160, bbox_inches="tight")
        plt.close("all")

    notebook = json.loads((ROOT / "analysis.ipynb").read_text(encoding="utf-8"))
    namespace = {}
    try:
        plt.show = save_chart
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                exec("".join(cell["source"]), namespace)
    finally:
        plt.show = original_show
    # The analysis source stays in the notebook so all figures can be reproduced there.
    return namespace


def findings(a):
    day, hour, sample = (a[key] for key in ("day", "hour", "sample"))
    summary = describe(day.cnt)
    seasons = day.groupby("Season").cnt.agg(["size", "mean"])
    weather = day.groupby("Weather").cnt.agg(["size", "mean"])
    day_types = day.groupby("Day type").cnt.agg(["size", "mean"])
    profiles = hour.groupby(["Day type", "hr"]).cnt.mean()
    work, other = (day_types.loc[name, "mean"] for name in ("Working", "Other"))
    best = seasons["mean"].idxmax()
    high, wet = a["high"], a["wet"]
    tests = [
        ("Benchmark t test", stats.ttest_1samp(sample.cnt, 4000)),
        ("Working vs other Welch t", stats.ttest_ind(a["work"], a["other"], equal_var=False)),
        ("Seasonal ANOVA", stats.f_oneway(a["winter"], a["spring"], a["summer"], a["fall"])),
    ]
    results = [
        [label, f"{result.statistic:.3f}", f"{result.pvalue:.3g}",
         "Reject" if result.pvalue < .05 else "Fail to reject",
         "Reject" if result.pvalue < .05 / 3 else "Fail to reject"]
        for label, result in tests
    ]
    correlations = []
    for label, column in [("Temperature", "temp"), ("Humidity", "hum"), ("Wind speed", "windspeed")]:
        linear = stats.pearsonr(day[column], day.cnt)
        ranked = stats.spearmanr(day[column], day.cnt)
        correlations.append([label, f"{linear.statistic:.3f}", f"{linear.pvalue:.3g}",
                             f"{ranked.statistic:.3f}", f"{ranked.pvalue:.3g}"])
    return {
        "tables": {
            "season": [["Season", "Days", "Mean rentals"]] + [
                [name, str(int(row["size"])), f'{row["mean"]:,.1f}']
                for name, row in seasons.sort_values("mean", ascending=False).iterrows()
            ],
            "weather": [["Weather", "Days", "Mean rentals"]] + [
                [name, str(int(row["size"])), f'{row["mean"]:,.1f}']
                for name, row in weather.iterrows()
            ],
            "tests": [["Test", "Statistic", "p-value", "5% decision", "Adjusted decision"]] + results,
            "correlations": [["Measure", "Pearson r", "p-value", "Spearman rho", "p-value"]] + correlations,
        },
        "data": [
            f"Capital Bikeshare records cover Washington, DC, in 2011 and 2012. There are {len(day):,} daily rows (16 raw fields) and {len(hour):,} hourly rows (17 raw fields). Both files have zero missing cells and duplicate time keys. Hourly counts reconcile with daily totals. The {len(day)*24-len(hour):,} unrecorded hourly slots are excluded from hourly averages.",
            "Date and hour identify time. Season, weather, holidays and working days are categories. Temperature, humidity and wind speed are normalized numeric measurements. Casual and registered counts add to total rentals. Rental counts represent trips.",
        ],
        "spread": [
            f"The daily mean was {summary['mean']:,.1f}, the median was {summary['median']:,.0f}, and all tied modes are {', '.join(map(str, summary['modes']))} ({summary['frequency']} days each). Daily counts ranged from {summary['min']:,.0f} to {summary['max']:,.0f}, a spread of {summary['range']:,.0f}. Daily sample variance was {summary['sample variance']:,.0f} rentals squared and standard deviation was {summary['sample SD']:,.1f} rentals.",
            f"The middle half of daily totals ran from {summary['P25']:,.0f} to {summary['P75']:,.0f}. The 5th and 95th percentiles were {summary['P5']:,.0f} and {summary['P95']:,.0f}. The 1.5 × IQR rule flagged {summary['IQR flags']:,} days and {describe(hour.cnt)['IQR flags']:,} recorded hours. Flagged hours remain in the analysis because large counts can represent real peaks.",
        ],
        "season": f"{best} led at {seasons.loc[best, 'mean']:,.0f} rentals per day under UCI's calendar mapping, where code 3 is summer. The seasonal box plot shows both the shift in medians and the spread within each season.",
        "weather": f"Clear or partly cloudy days averaged {weather.loc['Clear/clouds', 'mean']:,.0f} rentals. Light rain or snow days averaged {weather.loc['Light rain/snow', 'mean']:,.0f}. The wet group contains just {weather.loc['Light rain/snow', 'size']:.0f} days, groups rain with snow, and cannot isolate the effect of either.",
        "hour": f"Working days averaged {work:,.0f} rentals versus {other:,.0f} on other days, a descriptive gap of {work-other:,.0f}. The working-day peak was at {profiles['Working'].idxmax():02d}:00, and the other-day peak was at {profiles['Other'].idxmax():02d}:00. The morning and evening working-day peaks align with commuting hours.",
        "probability": [
            f"Using 5,000 rentals as the high-demand cutoff, {np.sum(high)}/{len(day)} days met it ({a['p']:.1%}). The complement was {a['p_complement']:.1%}. Summer working days made up {a['p_joint']:.1%} of all dates. Among {sum(wet)} light rain or snow days, {np.sum(high & wet)} met the cutoff ({a['p_conditional']:.1%}). The conditional denominator contains wet days only.",
            f"Seven independent draws with replacement give a {a['probability']:.1%} chance of exactly three high days. The binomial mean is {7*a['p']:.2f} high days and variance is {7*a['p']*(1-a['p']):.2f} days squared. A uniform draw from the observed dates has an expected count of {a['expected_value']:,.1f} rentals and variance of {a['population_variance']:,.0f} rentals squared.",
            f"The fitted normal curve estimates {stats.norm.sf(4999.5, day.cnt.mean(), day.cnt.std()):.1%} for at least 5,000 rentals using a half-unit correction. Shapiro-Wilk gave p = {a['pw']:.3g}. The plot and test favor using historical proportions to describe these observed dates.",
        ],
        "sample": f"Sampling 10 days without replacement from each of 24 year-months yielded {len(sample)} days. Weighting monthly means by their historical day counts gave {a['estimate']:,.0f} rentals per day, with a design-based 95% interval of {a['lo']:,.0f} to {a['hi']:,.0f}. The standard error includes the finite population correction. The target is the 731 observed dates.",
        "tests": "The one-sample test uses an illustrative 4,000-trip benchmark and equal month weight. Welch's test allows unequal variances. ANOVA tests whether any season mean differs and assumes comparable within-group variance. The adjusted cutoff is 0.05/3. Time dependence can affect nominal p-values.",
        "correlations": "Temperature showed the strongest relationship of the three weather measures. Humidity and wind speed had weaker negative coefficients. Pearson measures linear association. Spearman measures how ranks move together. Calendar patterns, ridership growth, weather and service availability can overlap.",
        "limits": "Use calendar and hourly patterns to describe the 2011–2012 system. Adjacent observations may be dependent. Pooled comparisons combine years with differing average demand, and the severe weather category is absent in the daily file. These historical associations do not identify causal effects or forecast future demand.",
        "short": [
            f"{best} averaged {seasons.loc[best, 'mean']:,.0f} daily rentals.",
            f"Working-day peak at {profiles['Working'].idxmax():02d}:00. Other-day peak at {profiles['Other'].idxmax():02d}:00.",
            f"At least 5,000 rentals on {a['p']:.1%} of dates, and {a['p_conditional']:.1%} of light rain or snow dates.",
            f"95% interval for the historical daily mean: {a['lo']:,.0f}–{a['hi']:,.0f} rentals.",
        ]
    }


def report(f):
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor(NAVY)
    styles["Heading2"].textColor = colors.HexColor(TEAL)
    styles["BodyText"].leading = 14
    content = []

    def paragraph(text):
        content.extend([Paragraph(text.replace("&", "&amp;"), styles["BodyText"]), Spacer(1, 9)])

    def section(title):
        content.append(Paragraph(title, styles["Heading2"]))

    def figure(name, height):
        img = Image(str(FIGURES / (name + ".png")))
        scale = min(470 / img.imageWidth, height / img.imageHeight)
        img.drawWidth = img.imageWidth * scale
        img.drawHeight = img.imageHeight * scale
        content.extend([img, Spacer(1, 7)])

    def table(name):
        t = Table(f["tables"][name], hAlign="LEFT")
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(TEAL)),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#EDF5F5"), colors.white]),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        content.extend([t, Spacer(1, 10)])

    content.append(Paragraph("Bike sharing demand in Washington, DC", styles["Title"]))
    paragraph("Probability and Statistics | Capital Bikeshare, 2011–2012")
    section("Principal findings")
    for item in f["short"][:2] + [f["correlations"]]:
        paragraph(item)
    section("Dataset and quality checks")
    for item in f["data"]:
        paragraph(item)
    section("Distribution of daily and hourly counts")
    for item in f["spread"]:
        paragraph(item)
    paragraph(SOURCE + " " + DOI)
    content.append(PageBreak())
    section("Demand by season and weather")
    paragraph(f["season"])
    table("season")
    figure("season", 165)
    paragraph(f["weather"])
    table("weather")
    figure("weather", 165)
    content.append(PageBreak())
    section("Hour of day and probability")
    paragraph(f["hour"])
    figure("hours", 190)
    for item in f["probability"]:
        paragraph(item)
    figure("normal", 160)
    content.append(PageBreak())
    section("Sampling and statistical tests")
    paragraph(f["sample"])
    paragraph(f["tests"])
    table("tests")
    section("Environmental associations")
    paragraph(f["correlations"])
    table("correlations")
    figure("temperature", 145)
    content.append(PageBreak())
    section("Interpretation and limitations")
    figure("heatmap", 250)
    paragraph(f["limits"])
    paragraph("See analysis.ipynb for the code, printed intermediate results and charts. The interactive app lets readers select observation units, compare distributions, change probability inputs and rerun tests.")
    paragraph(SOURCE + " " + DOI)

    def footer(canvas, doc):
        canvas.setFillColor(colors.HexColor(TEAL))
        canvas.setFont("Helvetica", 9)
        canvas.drawString(72, 34, "CAPITAL BIKESHARE  /  2011–2012")
        canvas.drawRightString(doc.pagesize[0] - 72, 34, str(doc.page))

    SUBMISSION.mkdir(exist_ok=True)
    doc = SimpleDocTemplate(str(SUBMISSION / "Bike_Sharing_Report.pdf"), title="Bike Sharing Demand", topMargin=45, bottomMargin=55)
    doc.build(content, onFirstPage=footer, onLaterPages=footer)


def slides(f):
    deck = Presentation()
    deck.slide_width = Inches(13.333)
    deck.slide_height = Inches(7.5)
    blank = deck.slide_layouts[6]

    def rgb(value):
        return RGBColor.from_string(value.lstrip("#"))

    def text(slide, value, x, y, w, h, size, color=NAVY, bold=False):
        box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        frame = box.text_frame
        frame.word_wrap = True
        p = frame.paragraphs[0]
        p.text = value
        p.font.name, p.font.size, p.font.bold = "Aptos", Pt(size), bold
        p.font.color.rgb = rgb(color)

    def page(title, notes, body=(), chart=None, table=None, cover=False):
        slide = deck.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = rgb(NAVY if cover else "#F7FBFA")
        text(slide, title, .62, 2.05 if cover else .47, 12, 1.6 if cover else 1, 53 if cover else 35,
             "#FFFFFF" if cover else NAVY, True)
        if cover:
            text(slide, body[0], .65, 3.85, 11.5, 1.4, 25, "#ACE4DD")
        elif chart:
            from PIL import Image as RasterImage
            image_path = FIGURES / (chart + ".png")
            with RasterImage.open(image_path) as img:
                w, h = img.size
            factor = min(7.7/w, 5.4/h)
            slide.shapes.add_picture(str(image_path), Inches(.65), Inches(1.55), Inches(w*factor), Inches(h*factor))
            text(slide, "\n\n".join(body), 8.7, 1.71, 3.95, 4.95, 21)
        elif table:
            rows = f["tables"][table]
            grid = slide.shapes.add_table(len(rows), len(rows[0]), Inches(.75), Inches(1.6), Inches(11.8), Inches(2.15)).table
            grid.columns[0].width = Inches(2.95)
            for col in list(grid.columns)[1:]:
                col.width = Inches(8.85/(len(grid.columns)-1))
            for i, row in enumerate(rows):
                for j, value in enumerate(row):
                    cell = grid.cell(i, j)
                    cell.text = value
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = rgb(TEAL if i == 0 else "#E7F3F0")
                    p = cell.text_frame.paragraphs[0]
                    p.font.name, p.font.size = "Aptos", Pt(17)
                    p.font.color.rgb = rgb("#FFFFFF" if i == 0 else NAVY)
            text(slide, " ".join(body), .8, 4.3, 11.65, 2.45, 22)
        else:
            text(slide, "\n\n".join(body), .8, 1.6, 11.55, 5.35, 23)
        slide.notes_slide.notes_text_frame.text = notes + "\n\n" + SOURCE + " " + DOI

    page("Bike sharing demand", "Introduce the three research questions and the scope.",
         ["Capital Bikeshare in Washington, DC\n2011–2012  |  Probability and Statistics"], cover=True)
    page("Two views of the same trips", "Explain each time unit and why we keep the tables separate.",
         [f["data"][0], f["short"][0], f["short"][1]])
    page("Summer had the highest daily mean", f["spread"][0] + " " + f["spread"][1],
         [f["short"][0], "The boxes show the middle half of each season's days."], chart="season")
    page("Daily rentals were lower in wet weather", f["weather"],
         [f["weather"]], chart="weather")
    page("Working days peak at commute hours", f["hour"],
         [f["short"][1], "The hourly profile uses recorded hours."], chart="hours")
    page("High demand depends on the denominator", "Describe the binomial draw as sampling dates with replacement. Explain the normal diagnostic.",
         [*f["probability"][:2]])
    page("Estimating the historical daily mean", f["sample"],
         [f["short"][3], "The random sample includes 10 dates from each year-month. Month sizes determine the weights."])
    page("Hypothesis tests for the 240 sampled days", f["tests"], [f["tests"]], table="tests")
    page("Temperature had the strongest association", f["correlations"],
         ["Each coefficient describes the historical daily records. Pearson uses values and Spearman uses ranks."], table="correlations")
    page("What the records can tell us", "Demonstrate the app by switching the observation unit and rerunning a test. Invite each group member to explain a result.",
         [f["short"][0] + " " + f["short"][1], f["limits"], DOI])
    SUBMISSION.mkdir(exist_ok=True)
    deck.save(SUBMISSION / "Bike_Sharing_Presentation.pptx")


if __name__ == "__main__":
    results = findings(run_analysis())
    report(results)
    slides(results)
