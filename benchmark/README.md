# Does the tree help?

Three rounds, scored by scripts. In round 1 the same eight writing tasks were done with four setups:

- **none:** no rules
- **branch:** only the rules on the topic's path, like Nexus does it
- **long100:** about 100 rules in one file
- **long300:** about 300 rules in one file

Every task has 11 rules a script can check, such as the date format, a required sentence or the last line. Topics have different values for the same rule, so using the wrong branch shows.

## Round 1: one branch or one long file?

### Decided before running

The tree works if **branch** follows at least as many rules as both long files and reads fewer words. If it doesn't, that is what this page will say.

### Results

22 December 2026, Claude Haiku. 32 separate agents wrote one text each without knowing the setup, and [score.py](score.py) checked them.

| Setup | Rules followed | Perfect texts | Words of rules read | Extra tokens per task* |
|---|---|---|---|---|
| none | 27/88 (31%) | 0/8 | 0 | 0 |
| **branch** | **87/88 (99%)** | **7/8** | **99** | **1,100** |
| long100 | 86/88 (98%) | 7/8 | 716 | 2,400 |
| long300 | 88/88 (100%) | 8/8 | 2,101 | 5,900 |

*Average compared with no rules, rounded.

### What it means

- **Rules work.** Without them the texts followed 31% of the rules, with them 98–100%.
- **The tree didn't make the texts better.** All three ways of giving rules did equally well. The one miss in *branch* was a text of 61 words when the limit was 60.
- **The tree is cheaper.** It read 95% fewer words of rules than the 300-rule file for about the same result.
- **By the criterion above, the tree beat long100 but not long300**, which followed one rule more. With eight texts per setup, that difference is too small to mean anything.

### Limits

- Eight short writing tasks, one model, made-up rules.
- Each agent also loaded about 100,000 tokens of its own instructions and tools, so the total saving was only about 4%.
- The right branch was given to the agent. Round 2 tests finding it.

## Round 2: where the tree could fail

Decided before running:

- **Finding the branch.** 20 everyday requests and an index of 50 topics, four of the requests need two topics. The index is good enough if at least 90% of the requests get exactly the right topics. Two versions: topic names only, or names with a short description.
- **Two branches at once.** Six tasks with two notices from different branches. It works if two branches follow at least as many rules as the 300-rule file, give or take 2 percentage points, and read fewer words.

`resolve.py` could only print one topic before this round. It now takes several: `resolve.py bread, orders`.

**Finding the branch: passed.** Two agents answered all 20 requests with each index.

| Index | Right topics | Words read |
|---|---|---|
| names only | 39/40 (98%) | 100 |
| names and descriptions | 40/40 (100%) | 645 |

The one miss: teaching the night shift to lock up went to `service/evenings` instead of `training/evenings`. The descriptions cost over six times more words for one more right answer, so clear topic names matter more.

**Two branches at once: passed.** Both setups got everything right.

| Setup | Rules followed | Perfect notices | Words of rules read |
|---|---|---|---|
| two branches | 132/132 (100%) | 12/12 | 162 |
| long300 | 132/132 (100%) | 12/12 | 2,101 |

**Index and branch together:** about 200 words with the names-only index and 750 with descriptions, compared with 2,101 in one file. That is 91% or 65% less.

Not tested: finding the branch and writing the text in the same task, other models, and rules that are hard to check with a script. The requests and the index were written by the same author, which makes finding the branch easier than in real life.

## Round 3: does it save tokens in the end?

In rounds 1 and 2 the agent was handed the right rules. In real use it runs `resolve.py` itself, which is an extra step, and every step makes the model read the whole session again.

Decided before running:

- **Setups:** no rules, Nexus (the agent runs the command itself), 100 rules at the start and 300 rules at the start.
- **Sessions:** one notice (three runs), or five notices from five different topics (two runs).
- **Context:** Nexus saves context if the session ends with fewer extra tokens than with the long file.
- **Cost:** counted separately from the steps and Claude's cache prices, because the token count at the end hides the extra steps. If Nexus costs more, that is what this page will say.

22 December 2026, Claude Haiku, 20 agents.

| Session | Setup | Rules followed | Extra tokens in context | Tool calls |
|---|---|---|---|---|
| one notice | no rules | 9/33 (27%) | 0 | 2 |
| one notice | **Nexus** | **33/33 (100%)** | **1,150** | **3** |
| one notice | 100 rules | 33/33 (100%) | 2,689 | 2 |
| one notice | 300 rules | 33/33 (100%) | 5,927 | 2 |
| five topics | no rules | 25/110 (23%) | 0 | 6 |
| five topics | **Nexus** | **110/110 (100%)** | **2,754** | **11** |
| five topics | 100 rules | 110/110 (100%) | 5,445 | 6 |
| five topics | 300 rules | 109/110 (99%) | 8,783 | 6 |

**Context: Nexus saves.** It added 81% fewer tokens than 300 rules for one notice and 69% fewer for five topics.

**Cost: running the command can cost more than it saves.** Each extra step reads the whole session again. Cached text costs a tenth of the normal price on Haiku, but these sessions were about 100,000 tokens long. This is an estimate in normal-priced input tokens, not a bill:

| Setup | One notice | Five topics |
|---|---|---|
| Nexus, the agent runs the command | 11,500 | 54,100 |
| 100 rules at the start | 3,600 | 9,500 |
| 300 rules at the start | 8,000 | 15,400 |
| **Nexus, branch loaded at the start** | **1,500** | not measured |

The last row uses the 1,100 extra tokens from round 1, where the agent got the branch at the start.

**What changed:** the main README told agents to run the command. Now `resolve.py --imports bread` prints lines for a project's `CLAUDE.md`, so the branch is there from the start without an extra step. Loading it through `CLAUDE.md` itself was not measured.

How the estimate works: extra tokens × 1.25 when they are first saved to the cache, × 0.1 each time they are read again, plus 100,000 × 0.1 for every extra step. In a shorter session the extra step is cheaper: at 20,000 tokens, one notice costs about 3,500 with the command and 8,000 with 300 rules.

## Round 4: does it keep saving when the rules grow?

Round 3 showed that running a command costs too much, so now the branches are in the context from the start. Same tasks as in round 3, plus one long file of about 1,000 rules.

Decided before running:

- **Quality:** Nexus must follow at least as many rules as each long file, give or take 2 percentage points.
- **Savings:** it must add at least 50% fewer extra tokens than the 300-rule file, both for one notice and for five topics.
- **Growth:** the savings must be bigger with 1,000 rules than with 300.

22 December 2026, Claude Haiku, 10 agents. The 100- and 300-rule rows come from round 3. Every setup followed all rules, except one miss in the 300-rule file.

| Rules in total | One topic: one file | One topic: Nexus | Saved | Five topics: one file | Five topics: Nexus | Saved |
|---|---|---|---|---|---|---|
| 100 | 2,689 | 1,820 | 32% | 5,445 | 4,490 | 18% |
| 300 | 5,927 | 1,820 | 69% | 8,783 | 4,490 | 49% |
| 1,000 | 20,056 | 1,820 | 91% | 22,648 | 4,490 | 80% |

The numbers are extra tokens in the context compared with no rules. Nexus has the same number on every row because the branches stay the same size, so it was run once and not again for each total.

- **Quality: passed.** Nexus followed 143 of 143 rules.
- **Savings: passed for one topic (69%), just missed for five (49%, the limit was 50%).**
- **Growth: passed.** One file grows with every rule, a branch doesn't.
- **Loading at the start fixed the cost problem from round 3.** Estimated the same way, one notice costs about 2,500 and five topics 7,900, less than any of the long files. Running the command cost 11,500 and 54,100.

**In daily use** ([cost.py](cost.py), an estimate): five sessions a day for a month, 50 steps each, context growing from 100,000 to 250,000 tokens.

| Rules in total | One file | Nexus | Saved on rules | Saved on everything |
|---|---|---|---|---|
| 100 | 1.8M | 1.3M | 32% | 0.5% |
| 300 | 4.1M | 1.3M | 69% | 2.2% |
| 1,000 | 13.8M | 1.3M | 91% | 9.6% |

So the rules get much cheaper, but they are a small part of a long session. Most of the tokens go to reading the conversation again, and Nexus doesn't change that.

Not tested: 1,000 rules with other models, conflicting rules in the same branch, and real projects over several weeks.

## Round 5: confirmation test

Decided before running. Eight topics that no earlier round used, five setups each, 40 agents, one run per task and setup. The setups are compared task by task.

- **Tokens:** Nexus must add fewer extra tokens than each long file, with the whole 95% confidence interval above zero.
- **Growth:** the saving must grow from 100 to 300 to 1,000 rules.
- **Quality:** Nexus must be at most 5 percentage points behind each long file in rules followed.

Extra tokens means compared with the same task without rules. The intervals are paired t intervals over the eight tasks.

Not run yet.

## Run it again

```
python benchmark/make_prompts.py my-run
python benchmark/score.py my-run
```

Between the two commands, give each file in `my-run/prompts` to a new agent and save its answer with the same name in `my-run/answers`. Rounds 2 and 3 work the same way with `python benchmark/round2.py make my-run` and `python benchmark/round2.py score my-run` (or `round3.py`, which also needs the token counts in `usage.json`). All prompts and answers are in [run](run), [run2](run2) and [run3](run3).
