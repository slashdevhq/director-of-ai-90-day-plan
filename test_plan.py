"""Run with: python3 -m unittest"""
import contextlib
import io
import os
import re
import tempfile
import unittest
from pathlib import Path

import plan

HERE = Path(__file__).parent
GOOD = dict(workflow="Sort emails", team="Service", owner="Sam", times_per_month="600",
            minutes_each="3", goes_wrong_per_100="5", data_sensitivity="internal",
            data_ready="one_place", harm_if_wrong="low", who_checks="Kim",
            how_easy_to_check="quick", decides_about_people="no", exact_rules="no",
            systems="Email")


def csv_text(*changes):
    lines = [",".join(plan.COLUMNS)]
    for change in changes:
        row = {**GOOD, **change}
        lines.append(",".join('"' + row[c].replace('"', '""') + '"' for c in plan.COLUMNS))
    return "\n".join(lines) + "\n"


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.source, self.out = self.folder / "in.csv", self.folder / "plan.md"

    def run_plan(self, content, *extra):
        self.source.write_bytes(content if isinstance(content, bytes) else content.encode())
        if self.out.exists():
            self.out.unlink()
        self.errors = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(self.errors):
            code = plan.main([str(self.source), "--out", str(self.out), *extra])
        return code, self.out.read_text("utf-8") if self.out.exists() else None

    def read(self, *changes):
        self.source.write_text(csv_text(*changes), "utf-8")
        return plan.read_workflows(self.source)

    def group(self, **change):
        return plan.sort_workflow(self.read(change)[0])[0]

    def refused(self, content, message):
        code, text = self.run_plan(content)
        self.assertEqual((code, text), (1, None))
        self.assertIn(message, self.errors.getvalue())


class Groups(Case):
    def test_good_workflow_is_ranked(self):
        self.assertEqual(self.group(), plan.RANKED)

    def test_each_reason_to_hold_back(self):
        for change, group in (
                (dict(harm_if_wrong="severe"), plan.PERSON),
                (dict(decides_about_people="yes"), plan.PERSON),
                (dict(who_checks="Nobody"), plan.NOT_YET),
                (dict(who_checks=""), plan.NOT_YET),
                (dict(owner="TBD"), plan.NOT_YET),
                (dict(how_easy_to_check="hard"), plan.NOT_YET),
                (dict(data_ready="not_written_down"), plan.NOT_YET),
                (dict(data_sensitivity="restricted"), plan.NOT_YET),
                (dict(goes_wrong_per_100="20"), plan.NOT_YET),
                (dict(goes_wrong_per_100="19.9"), plan.RANKED),
                (dict(exact_rules="yes"), plan.SOFTWARE),
                (dict(times_per_month="79"), plan.SMALL),
                (dict(times_per_month="80"), plan.RANKED)):
            with self.subTest(change):
                self.assertEqual(self.group(**change), group)

    def test_the_strictest_reason_wins(self):
        self.assertEqual(self.group(decides_about_people="yes", who_checks="nobody",
                                    exact_rules="yes", times_per_month="1"), plan.PERSON)

    def test_no_weights_can_unlock_a_held_back_workflow(self):
        rows = csv_text(dict(workflow="Huge but severe", harm_if_wrong="severe",
                             times_per_month="90000"), {})
        for weights in ("time=10,data=0,harm=0,check=0", "time=1,data=1,harm=0,check=1"):
            _, text = self.run_plan(rows, "--weights", weights)
            ranked = text.split("## Where to start")[1].split("## Keep with a person")[0]
            self.assertNotIn("Huge but severe", ranked)
            self.assertIn("| Workflow | Sort emails |", text)


class Scores(Case):
    def test_score_by_hand(self):
        # 30 hours = 2 points, scattered = 1, medium harm = 2, some work = 2
        w = self.read(dict(data_ready="scattered", harm_if_wrong="medium",
                           how_easy_to_check="some_work"))[0]
        self.assertEqual(w.hours, 30)
        self.assertEqual(plan.score(w, plan.WEIGHTS), 2 * 3 + 1 * 2 + 2 * 3 + 2 * 2)

    def test_time_steps(self):
        for times, expected in (("299", 1), ("300", 2), ("799", 2), ("800", 3)):
            w = self.read(dict(times_per_month=times))[0]
            self.assertEqual(plan.points(w)["time"][0], expected)

    def test_weights_change_the_winner(self):
        rows = self.read(dict(workflow="Long", times_per_month="2000", harm_if_wrong="high"),
                         dict(workflow="Safe", times_per_month="100"))
        first = lambda **w: plan.rank(rows, {**plan.WEIGHTS, **w})[0][1].workflow
        self.assertEqual(first(time=10), "Long")
        self.assertEqual(first(harm=10), "Safe")

    def test_equal_scores_share_a_place(self):
        rows = self.read(dict(workflow="B"), dict(workflow="A"), dict(workflow="C",
                         harm_if_wrong="medium"))
        self.assertEqual([p for p, _ in plan.rank(rows, plan.WEIGHTS)], [1, 1, 3])

    def test_nine_different_sets_of_weights(self):
        options = plan.other_weights(plan.WEIGHTS)
        self.assertEqual(len(options), 9)
        self.assertEqual(len({tuple(o.values()) for o in options.values()}), 9)
        only_time = dict(time=1, data=0, harm=0, check=0)
        self.assertTrue(all(any(o.values()) for o in plan.other_weights(only_time).values()))


class Plans(Case):
    def test_risky_name_is_not_picked_as_pilot(self):
        _, text = self.run_plan(csv_text(dict(workflow="Reject job applicants",
                                              times_per_month="5000"), {}))
        self.assertIn("Look again", text)
        self.assertIn("| Workflow | Sort emails |", text)

    def test_only_risky_names_means_no_pilot(self):
        _, text = self.run_plan(csv_text(dict(workflow="Reject job applicants")))
        self.assertIn("a list of what to fix", text)
        self.assertNotIn("run one pilot", text)

    def test_nothing_ready(self):
        code, text = self.run_plan(csv_text(dict(who_checks="nobody")))
        self.assertEqual(code, 0)
        self.assertIn("Nothing is ready for AI yet", text)
        self.assertNotIn("run one pilot", text)

    def test_unknown_error_rate_is_not_shown_as_zero(self):
        _, text = self.run_plan(csv_text(dict(goes_wrong_per_100="")))
        self.assertIn("Not known. Measure it first", text)
        _, text = self.run_plan(csv_text(dict(goes_wrong_per_100="0")))
        self.assertIn("| Goes wrong today | 0 in 100 |", text)

    def test_missing_checker_is_named_even_for_severe_work(self):
        _, text = self.run_plan(csv_text({}, dict(workflow="Translate warnings",
                                harm_if_wrong="severe", who_checks="nobody")))
        self.assertIn("Name the missing owner or checker for: Translate warnings.", text)

    def test_cells_cannot_break_the_markdown(self):
        _, text = self.run_plan(csv_text(dict(
            workflow="A | B\n# Title <img src=x> [link](http://example.com) **bold**")))
        self.assertNotIn("\n# Title", text)
        self.assertNotIn("<img", text)
        self.assertNotIn("[link]", text)
        self.assertIn(r"| Workflow | A \| B # Title &lt;img src=x&gt;", text)


class Files(Case):
    def test_never_overwrites(self):
        self.source.write_text(csv_text({}))
        before = self.source.read_bytes()
        link = self.folder / "link.md"
        os.symlink(self.folder / "elsewhere.md", link)
        for target in (self.source, link):
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(plan.main([str(self.source), "--out", str(target)]), 1)
            self.assertIn("already exists", err.getvalue())
        self.assertEqual(self.source.read_bytes(), before)
        self.assertFalse((self.folder / "elsewhere.md").exists())

    def test_files_we_cannot_read(self):
        self.refused(b"", "Missing columns")
        self.refused(",".join(plan.COLUMNS), "no workflows")
        self.refused(csv_text({}).encode("utf-16"), "CSV UTF-8")
        self.refused(csv_text(dict(team="Café")).encode("cp1252"), "CSV UTF-8")
        self.refused(csv_text({}).replace(",", ";"), "not semicolons")
        self.refused(csv_text({}).replace("team", "owner", 1), "Missing columns: team")
        self.refused(csv_text({}).replace("systems", "systems,team").replace(
            '"Email"', '"Email","x"'), "appear twice")
        self.refused(csv_text({}) + '"never closed', "can't read this line")
        self.refused(csv_text({}) + "a,b\n", "Line 3: 2 cells")

    def test_excel_mark_and_blank_lines_are_fine(self):
        code, _ = self.run_plan(b"\xef\xbb\xbf" + csv_text({}).encode() + b"\n,,,,,,,,,,,,,\n")
        self.assertEqual(code, 0)

    def test_wrong_answers_are_named(self):
        for column, value in (("times_per_month", "1,200"), ("times_per_month", "0"),
                              ("times_per_month", "-5"), ("minutes_each", "nan"),
                              ("minutes_each", "inf"), ("minutes_each", "1e9"),
                              ("minutes_each", "10001"), ("minutes_each", ""),
                              ("goes_wrong_per_100", "101"), ("goes_wrong_per_100", "5%"),
                              ("harm_if_wrong", "lowish"), ("decides_about_people", ""),
                              ("data_sensitivity", ""), ("workflow", "")):
            with self.subTest((column, value)):
                self.refused(csv_text({column: value}), column)
        self.refused(csv_text(dict(team="x" * 201)), "under 200")
        self.refused(csv_text({}, dict(workflow="SORT emails")), "same name as line 2")

    def test_bad_weights(self):
        for text in ("time=11", "time=-1", "speed=2", "time=0,data=0,harm=0,check=0", ""):
            with self.subTest(text), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    self.run_plan(csv_text({}), "--weights", text)


class Published(Case):
    """The example and the README must match what the program really prints."""

    def test_example_plan_is_current(self):
        _, text = self.run_plan((HERE / "examples/demo-company.csv").read_bytes())
        self.assertEqual(text, (HERE / "examples/demo-plan.md").read_text("utf-8"))

    def test_template_has_the_right_columns(self):
        self.assertEqual((HERE / "workflows.csv").read_text().strip(), ",".join(plan.COLUMNS))

    def test_readme_tables_come_from_the_plan(self):
        readme = (HERE / "README.md").read_text("utf-8")
        real = (HERE / "examples/demo-plan.md").read_text("utf-8").splitlines()
        blocks = re.findall(r"<!-- from the plan -->\n(.*?)\n<!-- end -->", readme, re.S)
        self.assertEqual(len(blocks), 4)
        for line in "\n".join(blocks).splitlines():
            if line:
                self.assertIn(line, real)

    def test_readme_shows_what_the_program_prints(self):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            plan.main([str(HERE / "examples/demo-company.csv"), "--out", str(self.out)])
        expected = printed.getvalue().replace(str(self.out), "my-plan.md").strip()
        self.assertIn(expected, (HERE / "README.md").read_text("utf-8"))


if __name__ == "__main__":
    unittest.main()
