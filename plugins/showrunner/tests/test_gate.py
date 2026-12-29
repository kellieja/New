"""Run: python3 -m unittest discover -s plugins/showrunner/tests"""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/showrunner"
BRIEF = json.loads((SKILL / "assets/brief.example.json").read_text())
PAGE = """<!doctype html><html lang="en-GB"><head><title>Armchair re-covering in Whitby</title>
<meta name="viewport" content="width=device-width"><meta name="description" content="Send a photo and Marta replies the same working day.">
<style>a{transition:opacity .2s;display:inline-block;min-height:48px}body{font-size:18px}@media (prefers-reduced-motion:reduce){a{transition:none}}</style></head><body>
<h1>Your grandmother\u2019s chair, <em>good for another forty years</em></h1>
<p>The Saturday Chair, from \u00a3340 plus fabric. Marta has 22 years in the trade.</p>
<a data-cta href="#photo">Send a photo of your chair</a>
<h2>The last place had it for four months</h2><p>Collection and return dates agreed before it leaves the house, so you always know when your chair is coming home to you.</p>
<form id="photo"><label>Email <input type="email" name="email"></label><button data-cta>Send a photo of your chair</button></form>
<p>Call [phone number]. Read our privacy notice. We never offer a fake deadline, and there are 3 steps.</p>
</body></html>"""
ADS = "### Problem 1 / Idea A\nBudget: 50 a day\nText: The Saturday Chair. A straight yes or no from a photo.\nHeadline: Worth saving?\n"
FOLLOW = "SMS: Hi [name], it's Marta at Harbour Lane. Got your photo. Reply STOP to opt out.\nEMAIL SUBJECT: Your chair\n\nUnsubscribe here\n"


class Gate(unittest.TestCase):
    def run_gate(self, page=PAGE, ads=ADS, follow=FOLLOW, brief=None):
        with tempfile.TemporaryDirectory() as d:
            k = Path(d)
            (k / "site").mkdir()
            (k / "brief.json").write_text(json.dumps(brief or BRIEF))
            (k / "site/index.html").write_text(page)
            (k / "ads.md").write_text(ads)
            (k / "followup.md").write_text(follow)
            (k / "LAUNCH.md").write_text("ok")
            r = subprocess.run([sys.executable, str(SKILL / "scripts/gate.py"), d, "--json"], capture_output=True, text=True)
            self.assertIn(r.returncode, (0, 1), r.stderr)
            rows = json.loads(r.stdout)["rows"]
            return [x["message"] for x in rows if x["level"] == "FAIL"], [x["message"] for x in rows if x["level"] == "BLANK"]

    def fails(self, needle, **kw):
        f, _ = self.run_gate(**kw)
        self.assertTrue(any(needle in m for m in f), f)

    def test_good_kit_passes_and_lists_blanks(self):
        f, b = self.run_gate()
        self.assertEqual(f, [])
        self.assertTrue(any("phone number" in m for m in b))

    def test_invented_number(self): self.fails("500", page=PAGE.replace("<h2>", "<p>500+ chairs saved</p><h2>"))
    def test_unpublishable_fact(self): self.fails("600", page=PAGE.replace("<h2>", "<p>Others charge \u00a3600</p><h2>"))
    def test_invented_claim(self): self.fails("Award", page=PAGE.replace("<h2>", "<p>Award-winning work</p><h2>"))
    def test_fake_scarcity(self): self.fails("Only 3 spots", ads=ADS + "Text: The Saturday Chair. Only 3 spots left\n")
    def test_invented_quote(self): self.fails("Quote", page=PAGE.replace("<h2>", "<blockquote>Best chair ever! \u2014 Sue</blockquote><h2>"))
    def test_button_drift(self): self.fails("Main button", page=PAGE.replace(">Send a photo of your chair</button>", ">Get started</button>"))
    def test_headline_drift(self): self.fails("Headline", page=PAGE.replace("forty years</em>", "ten years</em>"))
    def test_ad_forgets_offer(self): self.fails("never names the offer", ads=ADS.replace("The Saturday Chair.", "Our service."))
    def test_reduced_motion(self): self.fails("prefers-reduced-motion", page=PAGE.replace("prefers-reduced-motion", "x"))
    def test_ticked_consent(self): self.fails("already ticked", page=PAGE.replace("<button", "<label>Texts <input type=checkbox checked></label><button"))
    def test_no_opt_out(self): self.fails("opt out", follow=FOLLOW.replace("Reply STOP to opt out.", ""))
    def test_door_number_in_drawing_only_warns(self):
        f, _ = self.run_gate(page=PAGE.replace("<h2>", "<svg><text>27</text></svg><h2>"))
        self.assertEqual(f, [])
    def test_bad_schema(self): self.fails("doesn't parse", page=PAGE.replace("</head>", '<script type="application/ld+json">{oops}</script></head>'))
    def test_fake_rating_schema(self): self.fails("ratings or reviews", page=PAGE.replace("</head>", '<script type="application/ld+json">{"aggregateRating":{"ratingValue":5}}</script></head>'))
    def test_guess_marked_publishable(self):
        b = json.loads(json.dumps(BRIEF)); b["facts"][2]["publish"] = True
        self.fails("source is a guess", brief=b)
    def test_number_in_words(self): self.fails("30", page=PAGE.replace("<h2>", "<p>Thirty years of happy chairs</p><h2>"))
    def test_words_and_figures_match(self):
        f, _ = self.run_gate(page=PAGE.replace("22 years", "twenty-two years"))
        self.assertEqual(f, [])
    def test_guess_as_quote(self): self.fails("Quote", page=PAGE.replace("<h2>", "<blockquote>I'll pick the wrong fabric</blockquote><h2>"))
    def test_real_quote_is_fine(self):
        f, _ = self.run_gate(page=PAGE.replace("<h2>", "<blockquote>The last place had it for four months</blockquote><h2>"))
        self.assertEqual(f, [])
    def test_promise_cannot_prove_itself(self): self.fails("90", brief={**BRIEF, "promise": "Good for ninety years"})
    def test_words_in_ad_picture(self): self.fails("4.9", ads=ADS + "On image: Rated 4.9 by everyone\n")
    def test_blank_listed_once(self):
        _, b = self.run_gate()
        self.assertEqual(sum("phone number" in m for m in b), 1)
    def test_example_brief_is_clean(self):
        f, _ = self.run_gate()
        self.assertEqual(f, [])
    def test_pitch_needs_label(self): self.fails("Unofficial", brief={**BRIEF, "job": "pitch"})


if __name__ == "__main__":
    unittest.main()
