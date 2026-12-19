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


# One per spelling. Written out here, so a word lost from plan.py is noticed.
NOBODY = ("", "-", "--", "\u2013", "\u2014", "?", "0", "#N/A", "N/A", "n.a.", "na", "none",
          "None yet",
          "nobody", "Nobody.", "nobody yet", "Currently nobody", "no one", "No-one", "no\u2010one",
          "noone", "At night noone", "no", "no owner", "not assigned", "nil", "null", "unknown",
          "unclear", "pending", "someone", "somebody", "anyone",
          "n/a for now", "N/A - see Kim", "There is no one", "there is no checker",
          "There's no owner", "At night no one", "don't know", "We don\u2019t know", "dont know",
          "I do not know", "everyone", "TBD", "Manager (TBD)", "TBC",
          "T.B.A.: tba", "to be decided", "to be confirmed", "vacant", "Role vacant", "unassigned")
TOOLS = ("AI", "A.I. tool", "ChatGPT", "the tool", "GPT-5", "gpt4o", "Open AI assistant", "OpenAI",
         "Claude", "Anthropic Claude", "Anthropic", "Gemini", "Microsoft Copilot", "Grok",
         "Perplexity", "an LLM", "Bot", "chatbot", "Robot", "software", "The system", "the app",
         "computer", "machine", "The model itself", "algorithm", "automation", "Automated check",
         "automatic", "Checked automatically", "auto", "script", "Zapier")

# One risky name per word in LOOK_AGAIN. Each one only contains its own word.
RISKY = {
    "cv": "Screen CVs", "resume": "Read r\u00e9sum\u00e9s", "recruit": "Recruit drivers",
    "interview": "Score interviews", "hire": "Choose who to hire", "hiring": "Plan hiring",
    "applicant": "Rank applicants", "candidate": "Reject candidates", "fire": "Fire people",
    "firing": "Plan firings", "dismiss": "Dismiss workers", "terminat": "Terminate staff",
    "layoff": "Plan layoffs", "redundan": "Choose redundancies",
    "disciplin": "Start disciplinary steps", "wage": "Set wages", "salar": "Change salaries",
    "bonus": "Decide bonuses", "pay": "Pay suppliers", "invoice": "Approve invoices",
    "refund": "Give refunds", "wire": "Send wire transfers", "credit": "Set credit limits",
    "loan": "Approve loans", "mortgage": "Approve mortgages", "tax": "File tax returns",
    "fraud": "Flag fraud", "claim": "Deny claims", "insur": "Set insurance cover",
    "underwrit": "Underwrite policies", "tenant": "Choose tenants", "evict": "Evict families",
    "diagnos": "Diagnose illness", "medical": "Give medical answers",
    "medicat": "Adjust medication", "patient": "Call patients", "prescri": "Write prescriptions",
    "dose": "Adjust doses", "dosage": "Set dosages", "dosing": "Plan dosing",
    "symptom": "Assess symptoms", "therap": "Plan therapy", "triage": "Triage callers",
    "injur": "Report injuries", "safety": "Approve safety checks", "gas": "Check gas lines",
    "crane": "Plan crane lifts", "legal": "Give legal answers", "lawsuit": "Answer lawsuits",
    "court": "File court papers", "contract": "Change contracts", "nda": "Sign NDAs",
    "agreement": "Change agreements", "password": "Reset passwords"}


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

    def test_every_way_to_say_nobody(self):
        for text in NOBODY:
            for column in ("who_checks", "owner"):
                with self.subTest(text=text, column=column):
                    w = self.read({column: text})[0]
                    group, reasons = plan.sort_workflow(w)
                    self.assertEqual(group, plan.NOT_YET)
                    self.assertIn("nobody", " ".join(reasons))

    def test_a_tool_is_not_a_person(self):
        for text in TOOLS:
            for column in ("who_checks", "owner"):
                with self.subTest(text=text, column=column):
                    w = self.read({column: text})[0]
                    group, reasons = plan.sort_workflow(w)
                    self.assertEqual(group, plan.NOT_YET)
                    self.assertIn("a tool can't be", " ".join(reasons))

    def test_real_people_are_accepted(self):
        for text in ("Kim", "Na Li", "N. A. Smith", "Noah", "Nora Nott", "Director of AI",
                     "Head of Software", "IT manager", "Claude Dupont", "Aida", "Systems lead",
                     "Sam, with ChatGPT", "O'Neil", "李娜", "Tobias"):
            with self.subTest(text):
                self.assertEqual(self.group(who_checks=text, owner=text), plan.RANKED)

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
            self.assertIn("suggests **Sort emails** as the pilot", text)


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


    def test_hours_are_rounded_down_before_the_rules(self):
        for minutes, shown, group in (("0.3999", "3.9", plan.SMALL), ("0.4", "4", plan.RANKED)):
            w = self.read(dict(minutes_each=minutes))[0]
            self.assertEqual((plan.num(w.hours), plan.sort_workflow(w)[0]), (shown, group))
        w = self.read(dict(minutes_each="3.9999"))[0]
        self.assertEqual(plan.points(w)["time"], (2, "a fair amount of time (39.9 hours a month)"))

    def test_each_answer_is_explained_in_words(self):
        for harm, words in (("low", "a mistake is a small annoyance"),
                            ("medium", "a mistake would cost some money or goodwill"),
                            ("high", "a mistake would be expensive")):
            _, text = self.run_plan(csv_text(dict(harm_if_wrong=harm)))
            self.assertIn(f"the information is in one place; {words}; a person can check it "
                          "quickly |", text)


class Plans(Case):
    def test_each_risky_word_stops_the_pilot(self):
        self.assertEqual(set(RISKY), set(plan.LOOK_AGAIN) | set(plan.LOOK_AGAIN_FORMS))
        for word, name in RISKY.items():
            with self.subTest(name):
                w = self.read(dict(workflow=name))[0]
                self.assertIn(f'contain "{word}"', plan.look_again(w)[0])
                _, text = self.run_plan(csv_text(dict(workflow=name, times_per_month="5000",
                                                      minutes_each="1"), {}))
                self.assertIn("suggests **Sort emails** as the pilot", text)

    def test_short_words_need_the_right_form(self):
        for name in ("Draw wireframes", "Book taxis", "Send courtesy emails", "Update Firefox",
                     "Order gaskets", "Fix wireless", "Sort paypoint leaflets", "Plan campfires"):
            with self.subTest(name):
                self.assertEqual(plan.look_again(self.read(dict(workflow=name))[0]), [])
        for name in ("Wire transfer", "wiring plans", "Payroll", "Payment runs", "PayPal",
                     "Accounts payable", "Taxes", "Court-room dates", "Gas", "Who gets fired",
                     "Paying bills", "send_payments"):
            with self.subTest(name):
                self.assertTrue(plan.look_again(self.read(dict(workflow=name))[0]))

    def test_a_false_alarm_has_a_way_out(self):
        rule = "Confirm this doesn't affect who gets hired"
        _, text = self.run_plan(csv_text(dict(workflow="Pay bills")))
        self.assertIn("you can still choose it yourself. Go through the first checkbox below and "
                      "write down why.", text)
        self.assertIn(rule, next(x for x in text.splitlines() if x.startswith("- [ ]")))
        self.assertNotIn("run this again", text.lower())
        self.assertIn('Decide whether each name under "look again" is a false alarm', text)
        for fixable in (dict(who_checks=""), dict(harm_if_wrong="high")):
            _, text = self.run_plan(csv_text(fixable))
            self.assertIn("run this again with the new answers", text)
            self.assertNotIn("false alarm", text)
            self.assertIn(rule, next(x for x in text.splitlines() if x.startswith("- [ ]")))
        _, text = self.run_plan(csv_text(dict(exact_rules="yes")))
        self.assertIn("Nothing on this list is a job for AI", text)

    def test_risky_names_in_ordinary_software_get_a_warning(self):
        _, text = self.run_plan(csv_text(dict(exact_rules="yes", workflow="Send payments"),
                                         dict(exact_rules="yes", workflow="Send reminders")))
        warning = text.split("**Careful with these.**")[1].split("\n## ")[0]
        self.assertIn('**Send payments:** its name, team or systems contain "pay".', warning)
        self.assertNotIn("Send reminders", warning)
        _, text = self.run_plan(csv_text(dict(exact_rules="yes")))
        self.assertNotIn("Careful with these", text)

    def test_number_of_people_in_words(self):
        for times, words in (("80", "less than one person,"), ("3199", "less than one person,"),
                             ("3200", "about 1 person,"), ("6400", "about 2 people,")):
            _, text = self.run_plan(csv_text(dict(times_per_month=times)))
            self.assertIn(f"The total is the work of {words}", text)

    def test_bad_number_of_people(self):
        for people in ("-5", "2.5", "sixty"):
            with self.subTest(people), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    self.run_plan(csv_text({}), f"--people={people}")

    def test_team_and_systems_are_checked_too(self):
        for change in (dict(team="Payroll"), dict(systems="Email; Claims portal")):
            _, text = self.run_plan(csv_text(change))
            self.assertIn("Look again before you start these", text)
            self.assertNotIn("run one pilot", text)

    def test_words_inside_other_words_are_left_alone(self):
        self.assertEqual(plan.look_again(self.read(dict(workflow="Standard agenda repayload"))[0]),
                         [])

    def test_every_pilot_shows_its_answers_and_starts_with_the_warning(self):
        for name in ("Sort emails", "Decide who gets extra shifts"):
            _, text = self.run_plan(csv_text(dict(workflow=name, data_sensitivity="personal")))
            month = text.split("## Days 1 to 30")[1].split("## Days 31")[0]
            for line in ("| Harm if it goes wrong | A mistake is a small annoyance |",
                         "| Decides something important about a person | No |",
                         "| Most sensitive data | Personal |", "| Who checks every result | Kim |"):
                self.assertIn(line, month)
            boxes = [x for x in month.splitlines() if x.startswith("- [ ]")]
            self.assertEqual(boxes[0], "- [ ] Confirm this doesn't affect who gets hired, paid, "
                             "treated, insured or turned down, anyone's safety, a payment or a "
                             "legal right. The program can't tell. If it does, stop.")
            self.assertEqual(boxes[1], "- [ ] Confirm Kim has agreed to check every result.")
            self.assertIn("**No flag doesn't mean safe.**", text)

    def test_high_harm_is_never_the_pilot(self):
        rows = csv_text(dict(workflow="Costly", harm_if_wrong="high", times_per_month="9000"), {})
        for weights in ("time=10,data=0,harm=0,check=0", "time=3,data=2,harm=3,check=2"):
            _, text = self.run_plan(rows, "--weights", weights)
            self.assertIn("suggests **Sort emails** as the pilot", text)
        _, text = self.run_plan(csv_text(dict(harm_if_wrong="high")))
        self.assertNotIn("run one pilot", text)

    def test_hours_that_look_impossible(self):
        _, text = self.run_plan(csv_text(dict(times_per_month="50000")))
        self.assertIn("2,500 hours a month is the work of more than 10 people", text)
        self.assertIn("the work of about 15.6 people", text)
        self.assertNotIn("run one pilot", text)
        for people, warned in (("1", False), ("0", False)):
            self.assertEqual(self.warned("1000", people), warned)
        self.assertTrue(self.warned("3300", "1"))
        self.assertFalse(self.warned("3300", "2"))

    def warned(self, times, people):
        self.source.write_text(csv_text(dict(times_per_month=times)))
        self.out.unlink(missing_ok=True)
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            plan.main([str(self.source), "--out", str(self.out), "--people", people])
        return "Check your numbers" in printed.getvalue()

    def test_what_comes_next_is_true(self):
        for other, words in (
                (dict(workflow="Two"), 'prepare "Two"'),
                (dict(workflow="Pay bills"), "The other ranked workflows need a second look"),
                (dict(workflow="Slow", who_checks=""), "No other workflow was ranked")):
            _, text = self.run_plan(csv_text({}, other))
            self.assertIn(words, text)

    def test_ties_below_a_flagged_workflow_are_not_called_first(self):
        _, text = self.run_plan(csv_text(
            dict(workflow="Pay bills", times_per_month="3000"), dict(workflow="A1"),
            dict(workflow="B1")))
        self.assertIn("These have the same score: A1; B1.", text)
        self.assertIn("If they choose another, go through the first two checkboxes", text)
        self.assertNotIn("top score", text)

    def test_weights_text_says_how_many_sets_were_really_compared(self):
        _, text = self.run_plan(csv_text({}), "--weights", "time=1,data=0,harm=0,check=0")
        self.assertIn("You only count one part", text)
        _, text = self.run_plan(csv_text({}), "--weights", "time=1,data=1,harm=0,check=0")
        # 1:1, 2:1, 1:2, 0:1 and 1:0
        self.assertIn("with 5 sets of weights", text)

    def test_risky_name_is_not_picked_as_pilot(self):
        _, text = self.run_plan(csv_text(dict(workflow="Reject job applicants",
                                              times_per_month="5000"), {}))
        self.assertIn("Look again", text)
        self.assertIn("suggests **Sort emails** as the pilot", text)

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
        self.assertIn(r"| Your answers | A \| B # Title &lt;img src=x&gt;", text)


    def test_no_live_links_names_or_maths(self):
        _, text = self.run_plan(csv_text(dict(
            workflow="See https://example.com or WWW.example.com, ask @sam, $x$ a@example.com")))
        for live in ("https://", "WWW.e", "@sam", "$x", "a@e"):
            self.assertNotIn(live, text)
        self.assertIn("https<span>://</span>example.com", text)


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
        self.refused(b"", "This file is empty")
        self.refused(",".join(plan.COLUMNS), "no workflows")
        self.refused(csv_text({}).encode("utf-16"), "CSV UTF-8")
        self.refused(csv_text(dict(team="Café")).encode("cp1252"), "CSV UTF-8")
        self.refused(csv_text({}).replace(",", "\t"), "separated by tabs")
        self.refused("sep=,\n" + csv_text({}), "Delete the first line (sep=,)")
        self.refused('"sep=;"\n' + csv_text({}).replace(",", ";"), "Delete the first line")
        for blank in ("\n", ",,,\n", ";;;\r\n"):
            self.refused(blank + csv_text({}), "The first line is empty")
        self.refused(csv_text({}).replace(",team,", ";team;"), "Missing columns")
        self.refused(csv_text({}).replace("team", "owner", 1), "Missing columns: team")
        self.refused(csv_text({}).replace("systems", "systems,team").replace(
            '"Email"', '"Email","x"'), "appear twice")
        self.refused(csv_text({}) + '"never closed', "can't read this line")
        self.refused(csv_text({}) + "a,b\n", "Line 3: 2 cells")
        self.assertIn("A cell is missing", self.errors.getvalue())
        self.refused(csv_text({}).rstrip() + ",extra\n", "put the cell in quotes")

    def test_semicolons_give_the_same_plan_as_commas(self):
        rows = csv_text({}, dict(workflow="Second, with a comma", systems="Email; CRM"))
        _, commas = self.run_plan(rows)
        code, semicolons = self.run_plan(rows.replace('","', '";"').replace(
            ",".join(plan.COLUMNS), ";".join(plan.COLUMNS)))
        self.assertEqual(code, 0)
        self.assertEqual(semicolons, commas)

    def test_excel_mark_and_blank_lines_are_fine(self):
        code, _ = self.run_plan(b"\xef\xbb\xbf" + csv_text({}).encode() + b"\n,,,,,,,,,,,,,\n")
        self.assertEqual(code, 0)

    def test_wrong_answers_are_named(self):
        for column, value in (("times_per_month", "1,200"), ("times_per_month", "0"),
                              ("times_per_month", "-5"), ("minutes_each", "nan"),
                              ("minutes_each", "inf"), ("minutes_each", "1e9"),
                              ("minutes_each", "10001"), ("minutes_each", "1.2.3"),
                              ("minutes_each", "1x5"), ("times_per_month", "1.200"),
                              ("times_per_month", "12.000"), ("minutes_each", ""),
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
