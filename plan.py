#!/usr/bin/env python3
"""Rank a company's workflows and draft a 90-day AI plan.

    python3 plan.py workflows.csv --out my-plan.md

Nothing to install. Nothing leaves your computer. It never changes your
spreadsheet, and it won't write over a file that already exists.
It reports the hours you spend today. It can't know how many you'd save.
"""
import argparse
import csv
import io
import re
import sys
from collections import namedtuple
from decimal import Decimal

# ---- The rules. Change them here if you disagree. --------------------------

# Points from 0 to 3 for each answer. More points = a better place to start.
DATA = {"one_place": (3, "the information is in one place"),
        "scattered": (1, "the information is scattered"),
        "not_written_down": (0, "the information isn't written down")}
HARM = {"low": (3, "a mistake is a small annoyance"),
        "medium": (2, "a mistake would cost some money or goodwill"),
        "high": (1, "a mistake would be expensive"),
        "severe": (0, "a mistake could hurt someone or can't be undone")}
CHECK = {"quick": (3, "a person can check it quickly"),
         "some_work": (2, "checking it takes some work"),
         "hard": (0, "checking it is as hard as doing it")}
SENSITIVITY = ("public", "internal", "personal", "restricted")

# Hours a month: below 4 is too small for a pilot.
TOO_SMALL, SOME_TIME, MUCH_TIME = 4, 15, 40
FIX_FIRST = 20          # goes wrong this many times in 100, or more

WEIGHTS = {"time": 3, "data": 2, "harm": 3, "check": 2}

# Word beginnings that make us ask again, even when the answers look fine.
LOOK_AGAIN = ("hire", "hiring", "applicant", "candidate", "fire", "firing", "dismiss",
              "disciplin", "salar", "payroll", "refund", "payment", "diagnos", "medical",
              "patient", "legal", "contract", "lawsuit", "credit", "loan", "insurance claim",
              "injur", "password", "safety")

COLUMNS = ("workflow", "team", "owner", "times_per_month", "minutes_each",
           "goes_wrong_per_100", "data_sensitivity", "data_ready", "harm_if_wrong",
           "who_checks", "how_easy_to_check", "decides_about_people",
           "exact_rules", "systems")
NOBODY = {"", "-", "?", "none", "nobody", "no one", "noone", "n/a", "na", "tbd", "unknown"}

Workflow = namedtuple("Workflow", COLUMNS + ("hours",))

# ---- Reading the spreadsheet -----------------------------------------------


class BadInput(Exception):
    """Something the person can fix in their spreadsheet."""


def clean(text):
    """One line, with no hidden characters."""
    return " ".join("".join(c if c.isprintable() else " " for c in text or "").split())


def number(text, biggest):
    if not re.fullmatch(r"[0-9]{1,9}(\.[0-9]{1,6})?", text):
        return None
    value = Decimal(text)
    return value if value <= biggest else None


def read_workflows(path):
    with open(path, "rb") as f:
        raw = f.read()
    try:
        text = raw.decode("utf-8-sig")
        if "\0" in text:
            raise ValueError
    except ValueError:
        raise BadInput("This file isn't in a format we can read. In your spreadsheet, "
                       "choose Save as, then 'CSV UTF-8'.") from None
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    problems, rows, seen = [], [], {}
    try:
        header = [clean(c).lower() for c in next(reader, [])]
        missing = [c for c in COLUMNS if c not in header]
        if missing:
            hint = " Use commas between columns, not semicolons." if ";" in text[:300] else ""
            raise BadInput(f"Missing columns: {', '.join(missing)}.{hint} "
                           "Start from workflows.csv.")
        doubled = sorted({c for c in header if c and header.count(c) > 1})
        if doubled:
            raise BadInput(f"These columns appear twice: {', '.join(doubled)}.")
        for cells in reader:
            if not any(clean(c) for c in cells):
                continue
            line = reader.line_num
            if len(cells) != len(header):
                problems.append(f"Line {line}: {len(cells)} cells, but there are "
                                f"{len(header)} columns. Look for a stray comma.")
                continue
            row = {k: clean(v) for k, v in zip(header, cells)}
            found = check_row(row)
            name = row["workflow"].lower()
            if name and name in seen:
                found.append(f"same name as line {seen[name]}")
            seen.setdefault(name, line)
            problems += [f"Line {line}: {p}" for p in found]
            if not found:
                hours = Decimal(row["times_per_month"]) * Decimal(row["minutes_each"]) / 60
                wrong = row["goes_wrong_per_100"]
                row["goes_wrong_per_100"] = Decimal(wrong) if wrong else None
                rows.append(Workflow(*(row[c] for c in COLUMNS), hours))
    except csv.Error as e:
        raise BadInput(f"Line {reader.line_num}: can't read this line ({e}).") from None
    if problems:
        raise BadInput("Please fix these first. Nothing was written.\n  "
                       + "\n  ".join(problems))
    if not rows:
        raise BadInput("There are no workflows in this file yet. Add one per line, "
                       "or try examples/demo-company.csv.")
    return rows


def check_row(row):
    """Return what's wrong with one row. Also lower-cases the fixed choices."""
    found = []
    if not row["workflow"]:
        found.append("workflow has no name")
    if any(len(v) > 200 for v in row.values()):
        found.append("keep every cell under 200 characters")
    for column, biggest in (("times_per_month", 1_000_000), ("minutes_each", 10_000)):
        if not number(row[column], biggest):
            found.append(f"{column} must be a plain number above 0 and up to {biggest}, "
                         "with no commas or words")
    if row["goes_wrong_per_100"] and number(row["goes_wrong_per_100"], 100) is None:
        found.append("goes_wrong_per_100 must be 0 to 100, or empty if you don't know")
    for column, choices in (("data_sensitivity", SENSITIVITY), ("data_ready", DATA),
                            ("harm_if_wrong", HARM), ("how_easy_to_check", CHECK),
                            ("decides_about_people", ("yes", "no")),
                            ("exact_rules", ("yes", "no"))):
        row[column] = row[column].lower()
        if row[column] not in choices:
            found.append(f"{column} must be one of: {', '.join(choices)}")
    return found


# ---- Deciding ---------------------------------------------------------------

PERSON, NOT_YET, SOFTWARE, SMALL, RANKED = range(5)


def sort_workflow(w):
    """Return (group, reasons). No score can move a workflow out of its group."""
    person, not_yet = [], []
    if w.harm_if_wrong == "severe":
        person.append("a mistake could hurt someone or can't be undone")
    if w.decides_about_people == "yes":
        person.append("it decides something important about a person")
    not_yet += missing_people(w)
    if w.how_easy_to_check == "hard":
        not_yet.append("checking the result is as hard as doing the work")
    if w.data_ready == "not_written_down":
        not_yet.append("the information isn't written down anywhere")
    if w.data_sensitivity == "restricted":
        not_yet.append("it uses restricted data, so settle contracts and access first")
    if w.goes_wrong_per_100 is not None and w.goes_wrong_per_100 >= FIX_FIRST:
        not_yet.append(f"it already goes wrong {num(w.goes_wrong_per_100)} times in 100, "
                       "so fix the process first")
    if person:
        return PERSON, person + missing_people(w)
    if not_yet:
        return NOT_YET, not_yet
    if w.exact_rules == "yes":
        return SOFTWARE, ["the steps follow exact rules"]
    if w.hours < TOO_SMALL:
        return SMALL, [f"it takes under {TOO_SMALL} hours a month"]
    return RANKED, []


def missing_people(w):
    return (["nobody checks the result"] if w.who_checks.lower() in NOBODY else []) + (
        ["nobody owns it"] if w.owner.lower() in NOBODY else [])


def points(w):
    """Return {part: (points, reason in words)}."""
    if w.hours >= MUCH_TIME:
        time = 3, f"a lot of time ({num(w.hours)} hours a month)"
    elif w.hours >= SOME_TIME:
        time = 2, f"a fair amount of time ({num(w.hours)} hours a month)"
    else:
        time = 1, f"not much time ({num(w.hours)} hours a month)"
    return {"time": time, "data": DATA[w.data_ready], "harm": HARM[w.harm_if_wrong],
            "check": CHECK[w.how_easy_to_check]}


def score(w, weights):
    return sum(weights[part] * p for part, (p, _) in points(w).items())


def rank(workflows, weights):
    """Return [(place, workflow)], best first. Equal scores share a place."""
    ordered = sorted(workflows, key=lambda w: (-score(w, weights), -w.hours, w.workflow))
    scores = [score(w, weights) for w in ordered]
    return [(scores.index(s) + 1, w) for s, w in zip(scores, ordered)]


def other_weights(weights):
    """The same weights with each part counted double, then left out."""
    options = {"Your weights": weights}
    for word, factor in (("counts double", 2), ("is left out", 0)):
        for part in weights:
            changed = {**weights, part: weights[part] * factor}
            if any(changed.values()) and changed not in options.values():
                options[f"{part.capitalize()} {word}"] = changed
    return options


def look_again(w):
    """Words in the name that suggest the answers may be too relaxed."""
    return [x for x in LOOK_AGAIN if re.search(r"\b" + x, w.workflow.lower())]


# ---- Writing the plan -------------------------------------------------------


def num(value):
    text = f"{value:,.1f}"
    return text[:-2] if text.endswith(".0") else text


def md(text):
    """Make spreadsheet text safe inside Markdown."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_\[\]|~])", r"\\\1", text)


def sentence(reasons):
    text = "; ".join(reasons)
    return md(text[0].upper() + text[1:])


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(lines + ["| " + " | ".join(r) + " |" for r in rows])


def checklist(items):
    return "\n".join(f"- [ ] {i}" for i in items)


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def place(p, places):
    return f"{p}=" if places.count(p) > 1 else str(p)


def make_plan(workflows, weights):
    groups = {g: [] for g in range(5)}
    for w in sorted(workflows, key=lambda w: (-w.hours, w.workflow)):
        group, reasons = sort_workflow(w)
        groups[group].append((w, reasons))
    ranked = rank([w for w, _ in groups[RANKED]], weights)
    out = ["# 90-day AI plan (draft)",
           "A first draft to discuss with the people who do the work. It's only as good as "
           "the answers in your spreadsheet. **The hours are what you spend today, not what "
           "AI would save.**",
           "## What the work takes today", hours_table(groups),
           "Figures are rounded, so they may not add up exactly.",
           "## Where to start", ranking_text(ranked, weights)]
    if ranked:
        out += ["### Would other weights change the order?", weights_text(ranked, weights)]
    for group, title, intro in (
            (PERSON, "Keep with a person", "A person stays in charge of these. Don't hand them to AI."),
            (NOT_YET, "Not yet", "Fix the reason first, then run this again."),
            (SOFTWARE, "Use ordinary software", "It gives the same answer every time, which is "
             "what these need."),
            (SMALL, "Too small for now", "Fine to do by hand.")):
        if groups[group]:
            out += [f"## {title}", intro,
                    table(("Workflow", "Hours a month", "Why"),
                          [(md(w.workflow), num(w.hours), sentence(r))
                           for w, r in groups[group]])]
    out += days([(p, w) for p, w in ranked if not look_again(w)], groups)
    out += ["## What this plan can't tell you",
            "- Whether an AI tool is good enough at this work. Only the pilot shows that.\n"
            "- Whether the answers in the spreadsheet are right. A wrong answer about harm or "
            "who checks gives a wrong plan.\n"
            "- How many hours you'd save, or what it would cost.\n"
            "- Which laws and contracts apply to you. Ask a lawyer about those."]
    return "\n\n".join(out) + "\n"


def hours_table(groups):
    names = {RANKED: "Could be a first project", PERSON: "Keep with a person",
             NOT_YET: "Not yet", SOFTWARE: "Use ordinary software", SMALL: "Too small for now"}
    rows = [(name, str(len(groups[g])), num(sum(w.hours for w, _ in groups[g])))
            for g, name in names.items()]
    everything = [w for g in groups.values() for w, _ in g]
    rows.append(("**All workflows**", f"**{len(everything)}**",
                 f"**{num(sum(w.hours for w in everything))}**"))
    return table(("Group", "Workflows", "Hours spent a month"), rows)


def ranking_text(ranked, weights):
    if not ranked:
        return ("**Nothing is ready for AI yet.** That's a useful answer. The lists below "
                "say why.")
    formula = " + ".join(f"{part} x {n}" for part, n in weights.items())
    places = [p for p, _ in ranked]
    rows = []
    for p, w in ranked:
        got = points(w)
        sums = " + ".join(f"{got[part][0]}x{n}" for part, n in weights.items())
        rows.append((place(p, places), md(w.workflow), f"{score(w, weights)} = {sums}",
                     sentence([reason for _, reason in got.values()])))
    text = (f"Each part gets 0 to 3 points. Score = {formula}. The most possible is "
            f"{3 * sum(weights.values())}.\n\n"
            + table(("Place", "Workflow", "Score", "Why"), rows))
    notes = [f"- **{md(w.workflow)}:** the name contains \"{', '.join(look_again(w))}\". "
             "Check your answers about harm and decisions about people. We didn't pick it as "
             "the pilot." for _, w in ranked if look_again(w)]
    if notes:
        text += "\n\n**Look again before you start these:**\n\n" + "\n".join(notes)
    return text


def weights_text(ranked, weights):
    options = other_weights(weights)
    results = {name: {w.workflow: p for p, w in rank([w for _, w in ranked], ws)}
               for name, ws in options.items()}
    places = [p for p, _ in ranked]
    rows = []
    for p, w in ranked:
        got = [r[w.workflow] for r in results.values()]
        rows.append((md(w.workflow), place(p, places), str(min(got)), str(max(got)),
                     f"{got.count(1)} of {len(got)}"))
    firsts = [(name, "; ".join(md(n) for n, p in r.items() if p == 1))
              for name, r in results.items()]
    return (f"We ranked the list {plural(len(options), 'way')}: your weights, then each part "
            "counted double, then each part left out.\n\n"
            + table(("Workflow", "Your weights", "Best place", "Worst place",
                     "First or joint first"), rows)
            + "\n\n**Who comes first each time:**\n\n"
            + table(("Weights", "First place"), firsts)
            + "\n\nIf a workflow only wins with some weights, the score alone isn't a reason to "
            "pick it. Changing weights never moves a workflow out of the lists below.")


def days(choices, groups):
    """The three months. `choices` is the ranking without the look-again ones."""
    pilot = choices[0][1] if choices else None
    ties = [w for p, w in choices if p == choices[0][0]]
    todo = ["Name one person who owns AI and can stop any project.",
            "Sit with the people who do this work. Correct the spreadsheet and run this again.",
            "List every AI tool in use, including free ones, in the vendor and tool register.",
            "Agree the AI use policy, and tell everyone about it."]
    if len(ties) > 1:
        todo.append("These share the top score: " + "; ".join(md(w.workflow) for w in ties)
                    + ". Let their owners choose. Below, we use the one that takes the most "
                    "hours.")
    missing = [w for g in (PERSON, NOT_YET) for w, _ in groups[g] if missing_people(w)]
    if missing:
        todo.append("Name the missing owner or checker for: "
                    + "; ".join(md(w.workflow) for w in missing) + ".")
    if pilot:
        wrong = pilot.goes_wrong_per_100
        todo.append(f"Measure \"{md(pilot.workflow)}\" for a week: time and mistakes. The "
                    f"spreadsheet says {num(Decimal(pilot.minutes_each))} minutes each and "
                    + ("doesn't say how often it goes wrong." if wrong is None
                       else f"{num(wrong)} in 100 go wrong."))
        if pilot.data_sensitivity == "personal":
            todo.append("The pilot uses personal data. Before any of it goes into a tool, check "
                        "the vendor's contract, where the data goes and who can see it.")
    out = ["## Days 1 to 30: find out and set the rules",
           "**Result: one page the leadership team has agreed on, with "
           + ("one workflow chosen.**" if pilot else "a list of what to fix.**"),
           checklist(todo)]
    if not pilot:
        return out + [
            "## Days 31 to 60: fix what's in the way",
            "**Result: at least one workflow that's ready, or a clear decision to wait.**",
            checklist(["Work through the reasons above, starting with the \"not yet\" and "
                       "\"look again\" ones.", "Run this again with the new answers.",
                       "Don't start a pilot just to keep to a calendar."]),
            "## Days 61 to 90: decide again",
            "**Result: a pilot with an owner and a stop rule, or a written reason not to "
            "start.**"]
    later = [w for _, w in choices if w is not pilot]
    return out + [
        "## Days 31 to 60: run one pilot",
        f"**Result: \"{md(pilot.workflow)}\" running on real work, with a person checking every "
        "result, or stopped for a written reason.**",
        table(("", "Your pilot"),
              [("Workflow", md(pilot.workflow)), ("Team", md(pilot.team) or "Not given"),
               ("Owner", md(pilot.owner)), ("Who checks", md(pilot.who_checks)),
               ("Systems", md(pilot.systems) or "Not given"),
               ("Hours spent today", f"{num(pilot.hours)} a month"),
               ("Goes wrong today", "Not known. Measure it first"
                if pilot.goes_wrong_per_100 is None
                else f"{num(pilot.goes_wrong_per_100)} in 100")]),
        checklist(["Fill in the pilot scorecard, including the stop rule, before you start.",
                   "Give the tool only the access this one workflow needs.",
                   "Check every result before it's used.",
                   "Count mistakes, and the time spent checking and correcting.",
                   "Look at the scorecard every week. Stop when the rule says stop."]),
        "## Days 61 to 90: decide, then repeat",
        "**Result: a written decision to keep, change or stop, and a plan for the next 90 "
        "days.**",
        checklist(["Compare the pilot with how it was before. Include the checking time.",
                   "Keep it, change it or stop it. Stopping is a fine result.",
                   "If you keep it, write down who owns it, who checks it and how to switch it "
                   "off.",
                   "Train the people who use it, on their own work.",
                   "Send the one-page board update, with what didn't work.",
                   f"Only if the first one is steady: prepare \"{md(later[0].workflow)}\"."
                   if later else "Nothing else is ready yet. Work on the \"not yet\" list."])]


# ---- Command line -----------------------------------------------------------


def parse_weights(text):
    weights = dict(WEIGHTS)
    for part in text.split(","):
        name, _, value = part.strip().partition("=")
        if name not in WEIGHTS or not re.fullmatch(r"[0-9]|10", value):
            raise argparse.ArgumentTypeError(
                "write it like time=3,data=2,harm=3,check=2 with whole numbers from 0 to 10")
        weights[name] = int(value)
    if not any(weights.values()):
        raise argparse.ArgumentTypeError("at least one weight must be above 0")
    return weights


def main(argv=None):
    parser = argparse.ArgumentParser(description="Rank workflows and draft a 90-day AI plan.")
    parser.add_argument("csv", help="your workflow list, such as workflows.csv")
    parser.add_argument("--out", required=True, help="a new file for the plan")
    parser.add_argument("--weights", type=parse_weights, default=WEIGHTS,
                        help="such as time=3,data=2,harm=3,check=2 (the default)")
    args = parser.parse_args(argv)
    try:
        workflows = read_workflows(args.csv)
        plan = make_plan(workflows, args.weights)
        with open(args.out, "x", encoding="utf-8") as f:
            f.write(plan)
    except BadInput as e:
        print(e, file=sys.stderr)
        return 1
    except FileExistsError:
        print(f"{args.out} already exists. Choose a new name, so nothing is lost.",
              file=sys.stderr)
        return 1
    except OSError as e:
        print(f"Can't open {e.filename}: {e.strerror}", file=sys.stderr)
        return 1
    ready = sum(sort_workflow(w)[0] == RANKED for w in workflows)
    print(f"Read {plural(len(workflows), 'workflow')}: {num(sum(w.hours for w in workflows))} "
          f"hours a month today.\n{ready} could be a first project. {len(workflows) - ready} "
          f"should wait, stay with a person, use ordinary software or stay by hand.\n"
          f"Plan saved to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
