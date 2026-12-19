# Suggest a change

Corrections, clearer wording and better questions are welcome.

## Report a mistake

Open an issue and say what's wrong. If it's about an outside fact, link to the official page.

**Never post your company's real workflow list or plan.** Use made-up names and numbers.

Did the program put something risky forward as a first project? That's the most useful report. Send one made-up line for the spreadsheet that shows it.

## Change the scoring

The rules are at the top of `plan.py`. Explain the problem your change solves. A new score needs a reason a busy owner would understand.

## Before you open a pull request

```bash
python3 -m unittest
```

If the example plan changes, make it again, then update the numbers in the README. The program won't write over a file, so delete the old example first:

```bash
rm examples/demo-plan.md
python3 plan.py examples/demo-company.csv --out examples/demo-plan.md
```
