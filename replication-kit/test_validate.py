import unittest, tempfile, csv
from pathlib import Path
from validate import validate, FIELDS

class TestValidation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for name, header in FIELDS.items():
            if name != "questions.csv": (self.root/name).write_text(header+"\n",encoding="utf-8")
        self.o=["r1","S05","Which online invoicing software providers serve UK freelancers?","Example","unknown","search","fresh","UK","2026-12-27T20:00:00Z","1","partial","partial","unassessed","partial","synthetic"]
    def tearDown(self): self.tmp.cleanup()
    def row(self,name,values):
        with (self.root/name).open("a",newline="",encoding="utf-8") as f: csv.writer(f).writerow(values)
    def test_blank(self): validate(self.root)
    def test_partial(self):
        self.row("observations.csv",self.o); self.row("entities.csv",["r1","candidate",1,"Example",""]); self.row("links.csv",["r1","source_card",1,"","example.test"]); validate(self.root)
    def test_wrong_prompt(self):
        self.o[2]="changed"; self.row("observations.csv",self.o)
        with self.assertRaises(ValueError): validate(self.root)
    def test_blank_run_id(self):
        for value in ("", "   ", "\t"):
            with self.subTest(value=value):
                self.o[0] = value
                self.row("observations.csv", self.o)
                with self.assertRaises(ValueError):
                    validate(self.root)
                (self.root / "observations.csv").write_text(FIELDS["observations.csv"] + "\n", encoding="utf-8")

    def test_status_diagnostic(self):
        self.o[10] = "complete"
        self.row("observations.csv", self.o)
        with self.assertRaisesRegex(ValueError, "observations.csv:2 .*r1.*status.*complete.*expected completed"):
            validate(self.root)

    def test_duplicate(self):
        self.row("observations.csv",self.o); self.row("observations.csv",self.o)
        with self.assertRaises(ValueError): validate(self.root)
    def test_unassessed(self):
        self.row("observations.csv",self.o); self.row("links.csv",["r1","inline",1,"https://example.test",""])
        with self.assertRaises(ValueError): validate(self.root)
    def test_failed(self):
        self.o[10]="quota"; self.o[11:14]=["unassessed"]*3; self.row("observations.csv",self.o); self.row("entities.csv",["r1","candidate",1,"Example",""])
        with self.assertRaises(ValueError): validate(self.root)
    def test_bad_href(self):
        self.row("observations.csv",self.o); self.row("links.csv",["r1","source_card",1,"javascript:example",""])
        with self.assertRaises(ValueError): validate(self.root)
    def test_display_not_href(self):
        self.row("observations.csv",self.o); self.row("links.csv",["r1","source_card",1,"","example.test"]); validate(self.root)

    def invalid_observation(self, **changes):
        fields = FIELDS["observations.csv"].split(",")
        for field, value in changes.items():
            self.o[fields.index(field)] = value
        self.row("observations.csv", self.o)
        with self.assertRaisesRegex(ValueError, "observations.csv:2 .*" + next(iter(changes))):
            validate(self.root)

    def test_unknown_question(self):
        self.invalid_observation(question_id="X99")

    def test_blank_surface(self):
        self.invalid_observation(surface=" ")

    def test_non_numeric_wave(self):
        self.invalid_observation(wave="two")

    def test_zero_wave(self):
        self.invalid_observation(wave="0")

    def test_invalid_date(self):
        self.invalid_observation(observed_utc="2026-02-31T12:00:00Z")

    def test_non_utc(self):
        self.invalid_observation(observed_utc="2026-12-27T12:00:00+01:00")

    def test_missing_timezone(self):
        self.invalid_observation(observed_utc="2026-12-27T12:00:00")

    def test_unknown_time_without_notes(self):
        self.invalid_observation(observed_utc="", notes="")

    def test_failure_without_reason(self):
        self.invalid_observation(notes="", status="error", entity_coverage="unassessed",
                                 source_coverage="unassessed")

    def test_invalid_coverage(self):
        self.invalid_observation(source_coverage="unknown")

    def test_header(self):
        (self.root / "links.csv").write_text("run_id,kind\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "links.csv:1: invalid header"):
            validate(self.root)

    def test_extra_column(self):
        self.row("observations.csv", self.o + ["extra"])
        with self.assertRaisesRegex(ValueError, "observations.csv:2: malformed"):
            validate(self.root)

    def test_missing_column(self):
        self.row("observations.csv", self.o[:-1])
        with self.assertRaisesRegex(ValueError, "observations.csv:2: malformed"):
            validate(self.root)

    def test_orphan(self):
        self.row("entities.csv", ["missing", "candidate", 1, "Example", ""])
        with self.assertRaisesRegex(ValueError, "entities.csv:2 .*missing.*run_id"):
            validate(self.root)

    def test_negative_ordinal(self):
        self.row("observations.csv", self.o)
        self.row("entities.csv", ["r1", "other", -1, "Example", ""])
        with self.assertRaisesRegex(ValueError, "entities.csv:2 .*ordinal"):
            validate(self.root)

    def test_duplicate_ordinal(self):
        self.row("observations.csv", self.o)
        for name in ("One", "Two"):
            self.row("entities.csv", ["r1", "other", 1, name, ""])
        with self.assertRaisesRegex(ValueError, "entities.csv:3 .*duplicate ordinal"):
            validate(self.root)

    def test_unicode_and_role_order(self):
        self.row("observations.csv", self.o)
        for role in ("candidate", "recommended"):
            self.row("entities.csv", ["r1", role, 1, "Café 東京", ""])
        validate(self.root)

    def test_malformed_url(self):
        self.row("observations.csv", self.o)
        self.row("links.csv", ["r1", "source_card", 1, "https://[bad", ""])
        with self.assertRaisesRegex(ValueError, "links.csv:2 .*exact_href"):
            validate(self.root)

    def test_control_with_destination(self):
        self.row("observations.csv", self.o)
        self.row("links.csv", ["r1", "unlinked_control", 1, "https://example.test", ""])
        with self.assertRaisesRegex(ValueError, "links.csv:2 .*exact_href"):
            validate(self.root)


    def test_synthetic_example(self):
        validate(Path(__file__).resolve().parent / "examples" / "synthetic")


if __name__ == "__main__":
    unittest.main()
