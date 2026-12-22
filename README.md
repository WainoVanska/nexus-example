# Nexus

A way to give AI agents more rules without filling up their context.

One long `AGENTS.md` grows with every rule, and the agent reads all of it every time. Nexus splits the rules into a tree, so an agent gets only the branch it needs.

## Does it work?

**With 1,000 rules, Nexus used 96% fewer extra tokens than one long file. The agents followed the rules just as well.**

![Extra tokens for one task: one file grows from 2,400 to 18,900 tokens, Nexus stays at 850](docs/scaling.svg)

| Setup | Rules followed | Extra tokens | Saved with Nexus |
|---|---|---|---|
| No rules | 23 of 88 | 0 | |
| **Nexus** | **88 of 88** | **848** | |
| One file, 100 rules | 88 of 88 | 2,393 | 65% |
| One file, 300 rules | 88 of 88 | 5,879 | 86% |
| One file, 1,000 rules | 88 of 88 | 18,864 | 96% |

Measured with 40 separate Claude Haiku agents and scored by a script. The pass criteria were set before the run.

**[How it was measured and its limits](benchmark/README.md) · [Full results](benchmark/results.md) · [Raw data](benchmark/run5)**

## How it works

Claude Code reads a project's `CLAUDE.md` when a session starts. That file points to the project's Nexus branch, so the right rules are there from the first message. Nothing runs in the background.

![Rules in three levels: global, areas and topics](docs/tree.svg)

- **Each level adds to the one above.** If two rules disagree, the more specific one wins.
- **[INDEX.md](INDEX.md) finds the branch.** It knows that "bread" means `kitchen/baking`.
- **Ideas are free, rules need approval.** Anyone can add a note to the [inbox](inbox/README.md), but rules change only through an approved pull request.

## Trade-offs

- It saves tokens on rules, not on the conversation. In long sessions that is about 3% of everything with 300 rules and 10% with 1,000 (estimate).
- For a few dozen rules, one file is simpler.
- A rule in the wrong branch is never read, so someone has to keep the tree tidy.

## How I use the real one

This is a public example with made-up café rules. My private version has the same structure. I revised for a data structures exam with Claude, and rules started to form along the way: draw a picture when it helps, give hints instead of answers. When I started revising for linear algebra, they were already there.

Unlike an app's own memory, I decide what is saved, Git shows every change, and any tool can read the files.

## Try it

Python 3, nothing to install.

```
python scripts/resolve.py bread            # global, kitchen and baking rules
python scripts/resolve.py bread, orders    # two branches at once
python scripts/check.py                    # checks the links and the index
```

To use it with Claude Code, put the branch in the project's `CLAUDE.md`. This prints the lines to paste:

```
python scripts/resolve.py --imports bread
```

<details>
<summary>Folder structure</summary>

```
nexus-example/
├── INDEX.md                  every topic and its other names
├── global/                   rules for everything, in CONVENTIONS.md like in every folder
├── kitchen/                  food safety
│   ├── baking/               bread and pastries
│   └── coffee/               coffee and other drinks
├── service/                  serving customers
├── website/                  texts and updates
│   └── online-orders/        orders made online
├── inbox/                    ideas that are not rules yet
├── benchmark/                the test, its data and results
└── scripts/
    ├── resolve.py            prints the rules for a topic
    └── check.py              finds broken links, missing topics and too long branches
```

</details>

Built with Claude Code. I designed the structure and approve every rule.
