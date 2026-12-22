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

I revised for a data structures exam with Claude, and rules started to form along the way: draw a picture when it helps, give hints instead of answers. I saved them under `school`. When I started revising for linear algebra, they were already there.

All my rules are about 950 words. The linear algebra branch is about 500, and it stays that size when I add rules for other projects.

## Does it work?

Claude Haiku agents wrote the same eight short texts with four different setups. Each text had 11 rules to follow, such as a word limit or a date format, and a script checked them.

| Setup | Rules followed | Rule text the agent had to read |
|---|---|---|
| No rules | 27 of 88 (31%) | 0 words |
| **Nexus (one branch)** | **87 of 88 (99%)** | **99 words** |
| One file, 100 rules | 86 of 88 (98%) | 716 words |
| One file, 300 rules | 88 of 88 (100%) | 2,101 words |

**With Nexus the agent followed the rules about as well as with the 300-rule file, but read 95% less.**

In a second test, agents picked the right branch from 50 topics in 39 of 40 tries.

## Does it save tokens?

Yes, and more as the rules grow. Extra tokens in the context for one task:

| Rules in total | One file | Nexus | Saved |
|---|---|---|---|
| 100 | 2,689 | 1,820 | **32%** |
| 300 | 5,927 | 1,820 | **69%** |
| 1,000 | 20,056 | 1,820 | **91%** |

This is the saving on rules, not on the whole bill. In a long session most tokens go to the conversation itself, so the total saving is about 2% with 300 rules and 10% with 1,000 (estimate).

The branch has to be loaded at the start of a session. When the agent ran a command to get it, the extra step cost more than it saved.

## Trade-offs

- Compared with one long file, the texts didn't get better.
- A rule in the wrong branch is never read, so someone has to keep the tree tidy.
- For a few dozen rules, one file is simpler.

It's a small test with one model. [Full results and limits](benchmark/README.md)

## Why not the AI's own memory?

An app's memory mostly writes itself and stays in that app. Here I decide what is saved, Git shows what changed and when, and any tool can read the files.

## Structure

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
├── benchmark/                the test and all its answers
└── scripts/
    ├── resolve.py            prints the rules for a topic
    └── check.py              finds broken links, missing topics and too long branches
```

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

Built with Claude Code. I designed the structure and approve every rule.
