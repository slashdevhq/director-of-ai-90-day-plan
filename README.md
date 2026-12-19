<a href="https://slashdev.io/director-of-ai"><img src="assets/banner.jpg" alt="The first 90 days of a Director of AI: a ranking tool, a worked example and 6 templates. By Slashdev" width="100%"></a>

# What does a Director of AI do? A 90-day plan with working tools

**A Director of AI decides where a company should and shouldn't use AI, gets it working safely in daily work, and stops what isn't working.** In the first 90 days they should rank your workflows, agree the rules, run one pilot with a person checking every result, and then decide in writing whether to keep it.

That's true whether the person is an employee, a part-time leader or a partner company. This repo has the plan, six templates, and a small program that ranks your own workflows and explains every score. If you'd rather have someone else take it on, see [how the role works with an outside partner](https://slashdev.io/director-of-ai).

**Last checked: December 19, 2026.**

**On this page:** [The job](#what-does-a-director-of-ai-do) · [Where to start](#where-should-our-company-start-with-ai) · [90-day plan](#the-90-day-plan) · [Example](#a-worked-example) · [Try it](#rank-your-own-workflows) · [Employee or partner](#in-house-fractional-or-a-partner-company) · [What not to do](#what-not-to-do) · [Templates](#templates) · [Questions](#common-questions)

---

## What does a Director of AI do?

**They own five things.** If nobody in your company owns them, that's the gap, even if you already pay for AI tools.

| They own | In practice | What you should be able to see |
|---|---|---|
| **Where to start** | Looks at real work, ranks it and says no to most of it | A ranked list with reasons |
| **The rules** | Decides which data may go into which tool, and what stays with people | A one-page policy and a list of tools |
| **Getting it working** | Picks tools, works with the people who build and connect systems, tests first | One workflow in daily use, not ten demos |
| **Proof** | Measures before and after, and includes the time spent checking | A scorecard with a stop rule |
| **People** | Trains each team on its own work, and listens when something is worse | People who use it and know its limits |

They don't need to invent AI models. They do need to question a vendor, an engineer and an excited manager.

---

## Where should our company start with AI?

**Start with one workflow that takes real time, has its information in one place, does little harm if it goes wrong, and is quick for a person to check.** Don't start with a tool, and don't start with the most impressive idea.

Before you rank anything, take out the work that shouldn't go to AI:

| If this is true | Then |
|---|---|
| A mistake could hurt someone or can't be undone | Keep it with a person |
| It decides who gets hired, dismissed, paid or turned down | Keep it with a person |
| Nobody checks the result, or nobody owns it | Not yet. Name someone |
| Checking is as hard as doing the work | Not yet. You'd be trusting it blind |
| The information isn't written down | Not yet. Write it down first |
| It uses bank details or health records | Not yet. Settle contracts and access first |
| It already goes wrong a lot | Not yet. Fix the process first |
| The steps follow exact rules | Use ordinary software. It gives the same answer every time |

The program below uses the same list. It also sets aside anything under 4 hours a month as too small for now.

---

## The 90-day plan

<img src="assets/ninety-days.jpg" alt="Days 1 to 30, find out and set the rules: one workflow chosen. Days 31 to 60, run one pilot: a person checks every result. Days 61 to 90, decide: keep, change or stop, in writing. Then repeat with the next workflow" width="100%">

### Days 1 to 30: find out and set the rules

**Result: one page the leadership team has agreed on, with one workflow chosen.**

- [ ] Name one person who owns AI and can stop any project
- [ ] Sit with the people who do the work. Time ten real pieces, and don't guess
- [ ] List 20 to 30 workflows and [rank them](#rank-your-own-workflows)
- [ ] Find every AI tool already in use, including free ones, and put it in the [tool register](templates/tool-register.md)
- [ ] Agree a one-page [AI use policy](templates/ai-use-policy.md)
- [ ] Choose one pilot. Fill in its [owner sheet](templates/workflow-owner-sheet.md), and measure time and mistakes for a week

**You're behind if** you have a long strategy document and nobody has watched anyone work.

### Days 31 to 60: run one pilot

**Result: one workflow on real work with a person checking every result, or stopped for a written reason.**

- [ ] Fill in the [pilot scorecard](templates/pilot-scorecard.md) and its stop rule before you start
- [ ] Give the tool only the access this workflow needs
- [ ] Test it on old work first, including the awkward cases
- [ ] Start with a small share of the work
- [ ] Count mistakes, and the time spent checking and correcting
- [ ] Look at the scorecard every week

If the pilot is an agent that talks to customers or takes actions, use our [AI agent launch kit](https://github.com/slashdevhq/ai-agent-launch-kit) for its limits and tests.

**You're behind if** there are five pilots and no scorecard.

### Days 61 to 90: decide, then repeat

**Result: a written decision to keep, change or stop, and a plan for the next 90 days.**

- [ ] Compare with how it was before, checking time included
- [ ] Keep it, change it or stop it. Stopping is a fine result
- [ ] If you keep it, write down the owner, the checker and the off switch
- [ ] Train the people who use it, on their own work
- [ ] Send leadership the [one-page update](templates/board-update.md), with what didn't work
- [ ] Run the ranking again. Start the next workflow only if the first is steady

**You're behind if** nobody can say how often the work went wrong before the pilot.

Ninety days is enough to prove one workflow and set good habits. It isn't enough to change a whole company. If your data is a mess, the honest result may be a list of things to fix.

---

## A worked example

This is a **made-up** cleaning and maintenance company with 60 people. We invented its [25 workflows](examples/demo-company.csv) and every number in them, so don't use them as a benchmark.

<img src="assets/sorted.jpg" alt="Where the made-up company's 25 workflows ended up: 10 could be a first project but 2 of those need a second look, 5 stay with a person, 6 are not ready yet, 3 need ordinary software and 1 is too small" width="100%">

### What the work takes today

<!-- from the plan -->
| Group | Workflows | Hours spent a month |
|---|---|---|
| Could be a first project (2 need a second look first) | 10 | 306.6 |
| Keep with a person | 5 | 47.3 |
| Not yet | 6 | 97.1 |
| Use ordinary software | 3 | 38.6 |
| Too small for now | 1 | 3 |
| **All workflows** | **25** | **492.6** |
<!-- end -->

**These are hours spent, not hours saved.** Nobody can know the saving before a pilot, so the program doesn't guess. Each figure is rounded down to a tenth of an hour.

### The top of the list

<!-- from the plan -->
| Place | Workflow | Score | Why |
|---|---|---|---|
| 1= | Sort the shared inbox | 27 = 3x3 + 3x2 + 2x3 + 3x2 | A lot of time (40 hours a month); the information is in one place; a mistake would cost some money or goodwill; a person can check it quickly |
| 1= | Answer emails about the next visit | 27 = 2x3 + 3x2 + 3x3 + 3x2 | A fair amount of time (35 hours a month); the information is in one place; a mistake is a small annoyance; a person can check it quickly |
| 3 | Write inspection reports from site notes | 25 = 3x3 + 3x2 + 2x3 + 2x2 | A lot of time (60 hours a month); the information is in one place; a mistake would cost some money or goodwill; checking it takes some work |
| 4 | Write up meeting notes and actions | 23 = 2x3 + 1x2 + 3x3 + 3x2 | A fair amount of time (25 hours a month); the information is scattered; a mistake is a small annoyance; a person can check it quickly |
<!-- end -->

### What it refused

<!-- from the plan -->
| Workflow | Hours a month | Why |
|---|---|---|
| Shortlist job applicants | 18 | It decides something important about a person |
| Approve supplier payments | 10.3 | A mistake could hurt someone or can't be undone |
| Respond to injury and damage claims | 9 | A mistake could hurt someone or can't be undone; it decides something important about a person |
| Decide yearly pay raises | 5 | It decides something important about a person |
| Translate safety instructions | 5 | A mistake could hurt someone or can't be undone; nobody checks the result |
<!-- end -->

Six more are "not yet". Entering supplier invoices takes 31 hours a month and looks tempting, but it uses bank details. The weekly cleaning schedule already goes wrong 22 times in 100, so the process comes first.

Two of the ten on the ranked list need a second look: "Draft replies to refund requests" and "Draft reminders for late invoices". Their answers looked fine, but the words "refund" and "invoice" made the program ask, so it won't suggest either as the pilot. The second one may well be a false alarm. If it is, you can still choose that workflow yourself. Go through the warning below first.

### The warning that comes with every pilot

The plan suggests a pilot, shows the answers it relied on, and starts its checklist with this, whatever the workflow is called:

> Confirm this doesn't affect who gets hired, paid, treated, insured or turned down, anyone's safety, a payment or a legal right. The program can't tell. If it does, stop.

### Would other weights change the order?

**Yes, and that's the point.** The program ranks the list again with each part counted double, then left out:

<!-- from the plan -->
| Weights | First place |
|---|---|
| Your weights | Sort the shared inbox; Answer emails about the next visit |
| Time counts double | Sort the shared inbox |
| Data counts double | Sort the shared inbox; Answer emails about the next visit |
| Harm counts double | Answer emails about the next visit |
| Check counts double | Sort the shared inbox; Answer emails about the next visit |
| Time is left out | Answer emails about the next visit |
| Data is left out | Sort the shared inbox; Answer emails about the next visit; Write up meeting notes and actions |
| Harm is left out | Sort the shared inbox |
| Check is left out | Write inspection reports from site notes; Sort the shared inbox; Answer emails about the next visit |
<!-- end -->

Two workflows are first or joint first in seven of the nine runs. That's a good shortlist. It isn't proof that either one is best, and the people who do the work should choose. Further down, the order moves a lot: meeting notes land anywhere from first to eighth.

Read the [full 90-day plan it wrote](examples/demo-plan.md).

---

## Rank your own workflows

You need Python 3.10 or newer. There's nothing to install, and nothing leaves your computer.

```bash
git clone https://github.com/slashdevhq/director-of-ai-90-day-plan.git
cd director-of-ai-90-day-plan
python3 plan.py examples/demo-company.csv --out my-plan.md
```

It prints this, and saves the plan as a new file:

```text
Read 25 workflows: 492.6 hours a month today.
Could be a first project (2 need a second look first): 10
Wait, keep with a person, use ordinary software or do by hand: 15
Plan saved to my-plan.md
```

For your own company, make a copy of [`workflows.csv`](workflows.csv) called `my-workflows.csv`. Open it in any spreadsheet program, add one workflow per line, and save it as "CSV UTF-8". Commas and semicolons both work. Files that start with `my-` are kept out of git.

| Column | What to write |
|---|---|
| `workflow`, `team` | What it is, and who does it |
| `owner` | The person responsible for it |
| `times_per_month`, `minutes_each` | Plain numbers, such as 1200 and 1.5 |
| `goes_wrong_per_100` | Mistakes in 100. Leave it empty if you don't know |
| `data_sensitivity` | `public`, `internal`, `personal` (names, emails) or `restricted` (bank, health, ID, passwords) |
| `data_ready` | `one_place`, `scattered` or `not_written_down` |
| `harm_if_wrong` | `low` (a small annoyance), `medium` (some money or goodwill), `high` (expensive) or `severe` (someone gets hurt, or it can't be undone) |
| `who_checks` | The person who looks at the result. Write `nobody` if that's true. An AI or a tool doesn't count |
| `how_easy_to_check` | `quick`, `some_work` or `hard` (as hard as doing it) |
| `decides_about_people` | `yes` if it decides who gets hired, dismissed, paid or turned down |
| `exact_rules` | `yes` if you could write every step as a fixed rule |
| `systems` | The software involved. Separate them with semicolons |

### How the score works

**Four parts get 0 to 3 points each, and each part has a weight.** The most possible is 30.

| Part | 3 points | 2 points | 1 point | Weight |
|---|---|---|---|---|
| **Time** today | 40 hours a month or more | 15 to 40 | 4 to 15 | 3 |
| **Data** | In one place | | Scattered | 2 |
| **Harm** if wrong | Low | Medium | High | 3 |
| **Check** | Quick | Some work | | 2 |

The steps and weights are our judgement, not a standard. Try your own:

```bash
python3 plan.py my-workflows.csv --out my-plan-2.md --weights time=1,data=2,harm=5,check=3 --people 60
```

**No weight can move a workflow off the "keep with a person" or "not yet" list.** Only a different answer in the spreadsheet can. The rules are at the top of [`plan.py`](plan.py).

`--people` is how many people work at your company. It warns you if the hours add up to more than they could work.

The program never suggests a workflow as the pilot if a mistake would be expensive, whatever the weights. It also holds back anything that takes over 1,600 hours a month until you've checked the numbers.

### What it can't do

- **It believes your answers.** Mark a risky job as low harm, and it ranks it. **No flag doesn't mean safe.** It looks for a short list of English words, such as "refund" and "applicant", in the name, team and systems. "Decide who gets extra shifts" has none of them, so it could be suggested.
- **It sounds false alarms too.** "Plan the hire car booking" contains "hire", so it gets a second look. So does anything with "invoice" in it.
- **It can't tell if a checker is real.** It refuses "nobody", "TBC", "ChatGPT" and similar answers. It accepts any other name, so ask that person. If it refuses a real name, write the job title instead.
- **It doesn't know if AI can do the work.** Only a pilot shows that.
- **Cut-offs are blunt.** A workflow that takes 39 hours gets fewer points than one that takes 40.
- **It doesn't count cost, savings or the law.**
- **It holds back some useful work.** AI can be safe with bank details when the contract and access are right. The program can't see that, so it stops and asks.

---

## In-house, fractional or a partner company?

**Hire an employee if AI is central to what you sell. Use a fractional leader if you have people who can build but nobody to lead. Use a partner company if you need both.** We're a partner company, so read our view with that in mind.

| | In-house Director of AI | Fractional Director of AI | Partner company |
|---|---|---|---|
| **What it is** | Your employee | One experienced person, some days a week or month | An outside company that leads and builds |
| **Good at** | Knows your business and people deeply. There every day | Experience without a full-time role. Can be independent of any tool or builder | Leadership and building in one place |
| **Weak at** | Takes time to hire. One person can't build everything | Limited hours. Often needs someone else to build | Knows your business less at first. May suggest work it can sell you |
| **Best when** | AI is part of your product, or there's enough work for years | You have engineers or IT, and need direction | You have no team to build it, and want one group responsible |
| **Wrong when** | You can't yet say what they'd do in 90 days | Daily decisions can't wait for their next day | You want the skill inside your company from the start |
| **Ask them** | What did you stop, and why? | Who builds it, and who answers when you're not here? | What do we own, and what happens if we leave? |

"Fractional" can also mean a partner that brings its own engineers, so ask which one you're getting. You can also mix them. Some companies start with outside help and hire once they know what the job is. Others give the role to a good operations manager, with technical help. Whoever it is, someone inside your company should own the result.

For an employee, start with our [job description](templates/job-description.md).

---

## What not to do

| Don't | Do this instead |
|---|---|
| Buy a tool for everyone and hope | Pick one workflow, then the tool |
| Run many pilots at once | Run one, with an owner |
| Promise savings before you've measured | Report hours spent today. Report a change after the pilot |
| Leave out the time spent checking | Count it. It can wipe out the gain |
| Call it a success because people like it | Use the scorecard, and ask people as well |
| Ban AI and think it's gone | Give people an approved tool and a clear rule |
| Put AI on a broken process | Fix the process first |
| Let the tool's maker judge the pilot | Let the person who checks the work judge it |
| Keep a weak pilot alive because you paid for it | Follow the stop rule you wrote at the start |

---

## Templates

Copy these and change them:

- **[AI use policy](templates/ai-use-policy.md):** plain English, about a page
- **[Vendor and tool register](templates/tool-register.md):** what you use, and what to ask before you approve it
- **[Workflow owner sheet](templates/workflow-owner-sheet.md):** one page per workflow
- **[Pilot scorecard](templates/pilot-scorecard.md):** before, during and the stop rule
- **[Board update](templates/board-update.md):** one honest page
- **[Job description](templates/job-description.md):** with an interview exercise

---

## Common questions

**What would a Director of AI do in 90 days?**
Rank your workflows, agree the rules and run one pilot. By day 90 you should have a written decision on it, based on numbers from before and after.

**What's the difference between a Director of AI and a CTO?**
A CTO is responsible for all your technology. A Director of AI is responsible for where AI is used and whether it works. In a smaller company one person may do both. What matters is that someone has the time and the authority.

**Do we need a Director of AI?**
You need someone to own it. If you're using one or two tools for drafting, a manager with a clear policy is probably enough. The role makes sense when AI touches customer data, several teams or your main systems.

**Should the Director of AI be technical?**
Enough to question a vendor and understand how your systems share data. The harder part is choosing the right work and getting people to trust it.

**How do we measure whether a pilot worked?**
Compare mistakes and minutes per piece of work, before and during. Include the checking and correcting. Decide what would make you stop before you begin.

**Which work should stay with people?**
Anything where a mistake hurts someone or can't be undone, and decisions about people's jobs. The law may have a say as well. The EU's AI Act lists AI for [recruitment, and for decisions on promotion or dismissal](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3) among its high-risk uses.

**Is there an official framework we can follow?**
Yes. The US agency NIST publishes a [free framework for voluntary use](https://www.nist.gov/itl/ai-risk-management-framework). It's built on [four functions: govern, map, measure and manage](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/). This plan is much smaller and wasn't checked against it. Use NIST's when you need something more complete.

**Should we buy an AI tool or have one built?**
Buy when a normal product does the job. Build when the work depends on your own systems or rules, and you've shown it's worth doing.

**What if nothing is ready?**
Then don't start a pilot. Name owners, write things down and settle who may see which data. That work pays off with or without AI.

---

## How we wrote and tested this

- We ran `plan.py` on the made-up company on December 19, 2026, with Python 3.14 on a Mac. We didn't test other versions or systems.
- The plan, the scoring and the templates are our judgement. **We haven't measured whether companies that use this ranking do better.**
- The outside facts here come from the NIST and European Commission pages we link. We opened each one.
- The tests check each reason to hold work back, one risky name for every word on the list, about 50 ways to write "nobody", about 30 tool names, the scoring, damaged spreadsheets, and that the example tables and printed text on this page match the program. They don't check the advice, the templates or the other words on this page, and they can't show that the ranking is right for you.
- The policy and job description are starting points. No lawyer has reviewed them.

```bash
python3 -m unittest
```

**Found a mistake?** [Tell us](CONTRIBUTING.md). **This is general information, not legal advice.**

---

## Who makes this

**[Slashdev](https://slashdev.io) is an AI-first software development company.** We offer this role as an outside partner, and we build the systems too.

| If you need | Start here |
|---|---|
| AI that works across your whole company | [How we approach company AI](https://slashdev.io/enterprise-ai) |
| To decide between buying and building | [Custom AI compared with Microsoft Copilot and Glean](https://slashdev.io/enterprise-ai/enterprise-ai-cost-build-vs-buy-copilot-glean) |
| Your company's knowledge in one place | [How a company brain is designed](https://slashdev.io/enterprise-ai/company-brain-architecture) |

Not sure where to start? **[Book a call](https://slashdev.io/book)**.

---

## License

The guide and templates are under [CC BY 4.0](LICENSE): use them anywhere, with credit and a link to Slashdev. `plan.py`, its tests and the example files are under the [MIT License](LICENSE-CODE).
