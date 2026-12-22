# Does the tree help?

Same eight writing tasks, four setups:

- **none:** no rules
- **branch:** only the rules on the topic's path, like Nexus does it
- **long100:** about 100 rules in one file
- **long300:** about 300 rules in one file

Every task has 11 rules a script can check, such as the date format, a required sentence or the last line. Topics have different values for the same rule, so using the wrong branch shows.

## Decided before running

The tree works if **branch** follows at least as many rules as both long files and reads fewer words. If it doesn't, that is what this page will say.

## Results

22 December 2026, Claude Haiku. 32 separate agents wrote one text each without knowing the setup, and [score.py](score.py) checked them. There was one round.

| Setup | Rules followed | Perfect texts | Words of rules read | Extra tokens per task* |
|---|---|---|---|---|
| none | 27/88 (31%) | 0/8 | 0 | 0 |
| **branch** | **87/88 (99%)** | **7/8** | **99** | **1,100** |
| long100 | 86/88 (98%) | 7/8 | 716 | 2,400 |
| long300 | 88/88 (100%) | 8/8 | 2,101 | 5,900 |

*Average compared with no rules, rounded.

## What it means

- **Rules work.** Without them the texts followed 31% of the rules, with them 98–100%.
- **The tree didn't make the texts better.** All three ways of giving rules did equally well. The one miss in *branch* was a text of 61 words when the limit was 60.
- **The tree is cheaper.** It read 95% fewer words of rules than the 300-rule file for about the same result.
- **By the criterion above, the tree beat long100 but not long300**, which followed one rule more. With eight texts per setup, that difference is too small to mean anything.

## Limits

- Eight short writing tasks, one model, made-up rules.
- Each agent also loaded about 100,000 tokens of its own instructions and tools, so the total saving was only about 4%.
- The right branch was given to the agent. This doesn't test finding it.

## Round 2: where the tree could fail

Decided before running:

- **Finding the branch.** 20 everyday requests and an index of 50 topics, four of the requests need two topics. The index is good enough if at least 90% of the requests get exactly the right topics. Two versions: topic names only, or names with a short description.
- **Two branches at once.** Six tasks with two notices from different branches. It works if two branches follow at least as many rules as the 300-rule file, give or take 2 percentage points, and read fewer words.

`resolve.py` could only print one topic before this round. It now takes several: `resolve.py bread, orders`.

Not run yet.

## Run it again

```
python benchmark/make_prompts.py my-run
python benchmark/score.py my-run
```

Between the two commands, give each file in `my-run/prompts` to a new agent and save its answer with the same name in `my-run/answers`. The texts from this round are in [run](run).
