"""Run with python -m unittest. Temporary fixtures never enter the analysis."""
import unittest, json, tempfile
from contextlib import redirect_stdout
from io import StringIO
from data import pd, load, unusual, ROOT
import summary

class Checks(unittest.TestCase):
    def test_notebook(self):
        notebook = json.loads((ROOT/"analysis.ipynb").read_text(encoding="utf8"))
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                compile("".join(cell["source"]), cell["id"], "exec")

    def test_iqr(self):
        self.assertEqual(unusual(pd.Series([1,2,2,3,99])).tolist(), [False]*4+[True])

    def test_probabilities(self):
        self.assertAlmostEqual(summary.conditional*188/731,summary.joint)
        self.assertAlmostEqual(summary.binomial,0.28772142,places=7)
        self.assertAlmostEqual(summary.prob,0.02369033,places=7)

    def test_integrity(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(StringIO()):
            from pathlib import Path
            dates = pd.date_range("2011-01-01",periods=731)
            h = pd.DataFrame({"dteday":dates.repeat(24),"hr":list(range(24))*731})
            h = h.drop(index=range(0,165*24,24))
            for col in "instant season yr mnth holiday weekday workingday weathersit temp atemp hum windspeed casual registered".split():
                h[col]=1
            h["cnt"]=2
            d=h.drop(columns="hr").groupby("dteday",as_index=False).first()
            d[["cnt","casual","registered"]]=h.groupby("dteday")[["cnt","casual","registered"]].sum().values
            d.to_csv(Path(folder)/"day.csv",index=False)
            h.to_csv(Path(folder)/"hour.csv",index=False)
            daily,hourly=load(folder)
            self.assertEqual(daily.cnt.sum(),hourly.cnt.sum())
            d.loc[0,"cnt"]+=1
            d.to_csv(Path(folder)/"day.csv",index=False)
            with self.assertRaises(ValueError):
                load(folder)

    def test_lesson_data(self):
        from readable import readable
        day, hour = load(verbose=False)
        for raw in (day, hour):
            view = readable(raw)
            self.assertEqual(view["Total rentals"].sum(), 3292679)
            self.assertTrue((view["Casual"] + view["Registered"] == view["Total rentals"]).all())
            self.assertTrue(view["Humidity (%)"].between(0, 100).all())
        self.assertEqual(readable(day)["Weekday"].iloc[0], "Saturday")
        self.assertEqual(readable(hour)["Hour"].iloc[0], "00:00")
        self.assertEqual(len(list(ROOT.glob("0[1-8]_*.py"))), 8)

    def test_report_after_hour_filter(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()
        app.sidebar.radio[0].set_value("Hour")
        app.sidebar.radio[1].set_value("2012")
        app.run()
        app.checkbox[0].check().run()
        self.assertFalse(app.exception)
        output = " ".join(item.value for item in app.markdown)
        self.assertIn("4,000 rentals per day", output)
        self.assertIn("3.2984", output)
        self.assertIn("4,316.2", output)
        self.assertIn("4,525.8", output)
