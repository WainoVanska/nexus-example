# Nexus example

A way to give AI agents more rules without filling up their context.

One long `AGENTS.md` works at first. But every new rule makes it longer, and the agent reads all of it every time. Nexus splits the rules into a tree, so an agent reads only the branch it needs.

This is a public example of my private version. The structure is the same, but the rules here are made up for an imaginary café.

![Rules in three levels: global, areas and topics](docs/tree.svg)

## How it works

- **Each level adds to the one above.** If two rules disagree, the more specific one wins.
- **[INDEX.md](INDEX.md) finds the branch.** It knows that "bread" means `kitchen/baking`.
- **Ideas are free, rules need approval.** Anyone can add a note to the [inbox](inbox/README.md). Rules change only through an approved pull request.

## How I use the real one

It's how I keep my own work with AI under control. I revised for a data structures exam with Claude, and rules started to form along the way: draw a picture when it helps, give hints instead of answers. I saved them under `school`. When I started revising for linear algebra, they were already there.

All my rules are about 950 words. The linear algebra branch is about 500, and it stays that size when I add rules for other projects.

## Does it work?

I tested it with 48 Claude Haiku agents. Scripts scored the answers, and the pass criteria were written down first. The tree met all but one: the 300-rule file followed one rule more (88 against 87 of 88).

| What the agent read | Rules followed | Words of rules |
|---|---|---|
| No rules | 31% | 0 |
| **One branch** | **99%** | **99** |
| One file, 100 rules | 98% | 716 |
| One file, 300 rules | 100% | 2,101 |

Agents also picked the right branch from 50 topics in 39 of 40 tries, using only the topic names.

**Trade-offs**

- **Good:** about the same result with 95% less rule text, and a branch stays the same size when other branches grow.
- **No difference:** the texts didn't get better. Even 300 rules in one file worked fine.
- **Bad:** someone has to keep the tree tidy, and a rule in the wrong branch is never read.
- **Not worth it** for a few dozen rules. One file is simpler.

[Full results and limits](benchmark/README.md)

## Why not the AI's own memory?

An app's memory mostly writes itself and stays in that app. Here I decide what is saved, Git shows what changed and when, and any tool can read the files.

## Structure

```
nexus-example/
├── INDEX.md                  every topic and its other names
├── global/                   rules for everything
├── kitchen/                  food safety
│   ├── baking/               bread and pastries
│   └── coffee/               coffee and other drinks
├── service/                  serving customers
├── website/                  texts and updates
│   └── online-orders/        orders made online
├── inbox/                    ideas that are not rules yet
├── benchmark/                test: one branch or one long file?
└── scripts/
    ├── resolve.py            prints the rules for one topic
    └── check.py              finds broken links and missing topics
```

Every rule folder has one `CONVENTIONS.md`.

## Try it

Python 3, nothing to install.

```
python scripts/resolve.py bread            # global, kitchen and baking rules
python scripts/resolve.py bread, orders    # two branches at once
python scripts/check.py                    # checks the links and the index
```

To use it with an agent, add one line to a project's `CLAUDE.md` or `AGENTS.md`:

```
Before starting, run `python path/to/nexus-example/scripts/resolve.py bread` and follow the rules it prints.
```

Built with Claude Code. I designed the structure and approve every rule.
