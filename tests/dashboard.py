from streamlit.testing.v1 import AppTest
from pathlib import Path
import sys, tempfile, shutil, json

root = Path(
    sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
).resolve()


def start(path):
    t = AppTest.from_file(str(path / "app.py"), default_timeout=60).run()
    assert not t.exception
    return t


t = start(root)


def find(kind, label):
    return next(x for x in getattr(t, kind) if x.label == label)


def check(text=""):
    assert not t.exception, t.exception
    contents = " ".join(
        str(x.value)
        for typ in ["markdown", "info", "caption", "warning", "metric"]
        for x in getattr(t, typ)
    )
    assert text in contents, (text, contents[:1400])
    print("PASS", text, flush=True)


def setv(label, value, kind="selectbox", expected=""):
    find(kind, label).set_value(value).run()
    print(label, value, end=" ")
    check(expected)


assert len(t.tabs) == 4
notebook = json.loads((root / "analysis.ipynb").read_text(encoding="utf8"))
lessons = ["".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code"]
titles = [code.splitlines()[0].lstrip("# ") for code in lessons]
assert len(titles) == len(set(titles)) == 39
assert find("selectbox", "Notebook example").options == titles
setv("Notebook example", "Sampling and confidence interval")
assert any(code.value == lessons[23] for code in t.code)
setv("Notebook example", "Correlations within groups")
assert any(code.value == lessons[-1] for code in t.code)
check("3,292,679")
check("4,504.35")
check("39.124%")
check("28.7862%")
check("39.913%")
setv("Category value", "Light rain/snow", expected="0 / 21")
check("P(B) = 21 / 731 = 2.873%")
check("P(not B) = 97.127%")
setv("Event A • minimum rentals", 4000, "number_input", "2 / 21")
check("P(B) = 21 / 731 = 2.873%")
check("P(not B) = 97.127%")
check("61.833%")
check("17.5581%")
setv("Event A • minimum rentals", 5000, "number_input", "0 / 21")
setv("Event A", "Category", "radio", "131 / 731")
check("P(not B) = 31.601%")
setv("Event A", "Rental threshold", "radio")
setv("Event A • minimum rentals", 0, "number_input", "100.000%")
setv("Event A • minimum rentals", 999999, "number_input", "0.000%")
setv("Show rows", "Missing", "radio")
assert len(t.dataframe[1].value) == 0
setv("Observation", "Hour", "radio", "17,379")
setv("Show rows", "IQR outliers", "radio")
assert len(t.dataframe[1].value) == 505
for name in [
    "Histogram",
    "Box plot",
    "Bar chart",
    "Scatter plot",
    "Heatmap",
    "Monthly trend",
    "Hourly profile",
]:
    setv("Chart", name)
check("17:00")
check("13:00")
setv("Period", "2012", "radio")
setv("Period", "2011", "radio")
setv("Use the report sample (240 days)", True, "checkbox", "4,316.2")
check("4,525.8")
for test, val in [
    ("One-sample t", "3.2984"),
    ("Welch independent t", "442.80"),
    ("ANOVA", "40.8070"),
    ("Chi-square", "2.2951"),
]:
    setv("Test", test, expected=val)
    if test in ("Welch independent t", "ANOVA"):
        group = "Day type" if test == "Welch independent t" else "Season"
        summary = next(
            item.value for item in t.dataframe
            if item.value.index.name == group
            and list(item.value.columns) == ["mean", "median", "std", "size"]
        )
        assert summary["size"].sum() == 240
        assert (summary["std"] > 0).all()
        if group == "Day type":
            assert summary.loc["Working", "median"] == 4543.5
            assert summary.loc["Other", "median"] == 4212
        print("PASS", group, "summary")
setv("Test", "Welch independent t", expected="254.65")
setv("Significance level", 0.10, "select_slider", "Reject H₀")
setv("Significance level", 0.01, "select_slider", "Fail to reject")
setv("Use the report sample (240 days)", False, "checkbox")
setv("Binary factor", "holiday")
setv("Test", "Chi-square")
setv("Second category", "Weather", expected="Decision withheld")
setv("Observation", "Day", "radio")
setv("Period", "Both years", "radio")
for test, values in [
    ("Pearson", ["0.6275", "-0.1007", "-0.2345"]),
    ("Spearman", ["0.6220", "-0.0981", "-0.2172"]),
]:
    setv("Test", test)
    for v, w in zip(["temp", "hum", "windspeed"], values):
        setv("Second measurement", v, expected=w)
with tempfile.TemporaryDirectory() as tmp:
    q = Path(tmp)
    shutil.copy(root / "app.py", q)
    shutil.copytree(root / "dataset", q / "dataset")
    f = q / "dataset/day.csv"
    f.write_text(f.read_text().replace("0.344167,", ",", 1))
    t = start(q)
    check("1 record(s) with missing")
    assert len(t.dataframe[0].value) == 1
print("ALL PASSED")
