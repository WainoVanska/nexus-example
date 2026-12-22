# Benchmark

**Question:** does an agent that gets only its own branch follow the rules as well as one that gets every rule, and how many tokens does it save?

**Answer:** yes in this test, with 65% fewer extra tokens at 100 rules, 86% at 300 and 96% at 1,000.

![Extra tokens for one task: one file grows from 2,400 to 18,900 tokens, Nexus stays at 850](../docs/scaling.svg)

[Full results with intervals](results.md) · [prompts, answers and token counts](run5) · [scoring code](score.py)

## How it was measured

- **Task:** write a short café notice that follows 11 rules, such as a word limit, a date format and a fixed last line.
- **Setups:** no rules, one Nexus branch (15 rules), or one file with about 100, 300 or 1,000 rules.
- **Runs:** eight topics × five setups = 40 separate Claude Haiku agents, 22 December 2026.
- **Tokens:** the size of the agent's context at the end, reported by Claude Code, minus the same task without rules.

## Why you can trust it

| Practice | Here |
|---|---|
| Pass criteria before the run | [Committed first](https://github.com/WainoVanska/nexus-example/commit/64f860f744ab614b5baec86b09358d2c0bfa44d8), and all three passed |
| New tasks for the final test | None of the eight topics was used in the earlier rounds |
| A baseline | The same tasks without any rules |
| Code as the judge, not an AI | [score.py](score.py), with [tests](test_score.py) that every kind of mistake is caught |
| Same tasks for every setup | Differences are counted task by task, with 95% intervals |
| Clean and blind runs | A new agent for each text, random file names, no mention of a test |
| Results that can be checked | On every pull request, GitHub scores the raw answers again and compares them with the chart and the results |

The list follows Anthropic's guides to [agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) and [error bars](https://anthropic.com/research/statistical-approach-to-model-evals).

**Criteria:** Nexus uses fewer extra tokens than each long file with the whole interval above zero, the saving grows with the number of rules, and Nexus is at most 5 percentage points behind in rules followed.

## Limits

- **Too easy to show quality differences.** Every setup with rules got 88 of 88. So Nexus was as good here, but harder tasks could show a difference.
- **Small and made up.** Eight tasks, one run each, one model, invented rules. The author of the tool also made the test, with Claude.
- **The branch was given to the agent.** In an [earlier test](history.md), agents picked the right one in 39 of 40 tries.
- **The branch has to be loaded at the start.** When the agent ran a command to get it, the extra step cost more than it saved.
- **Rules are a small part of the bill.** [cost.py](cost.py) estimates a total saving of about 3% with 300 rules and 10% with 1,000, for five long sessions a day.
- **Nexus was run once per task**, not again for each number of rules, because its branch is the same every time.

Next step: real projects, harder rules and more than one model.

## Earlier rounds

Four smaller rounds came first. They found the extra-step problem above and a missing feature, using two branches at once. One target was missed narrowly and is reported there: [history.md](history.md).

## Run it again

```
python benchmark/report.py             # score the saved answers and draw the chart
python benchmark/report.py --check     # compare with the published results
python benchmark/round5.py my-run      # make the prompts for new agents
```
