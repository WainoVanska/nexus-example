# Nexus example

One place for rules and decisions that both people and AI agents can read.

This is a public example of my private knowledge base. The structure is the same, but the rules here are made up for an imaginary café.

![Rules in three levels: global, areas and topics](docs/tree.svg)

## How it works

- **Each level adds to the one above.** If two rules disagree, the more specific one wins.
- **An agent reads one branch, not the whole repo.** [INDEX.md](INDEX.md) knows that "bread" means `kitchen/baking`.
- **Ideas are free, rules need approval.** Anyone can add a note to the [inbox](inbox/README.md). Rules change only through an approved pull request.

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
└── scripts/
    ├── resolve.py            prints the rules for one topic
    └── check.py              finds broken links and missing topics
```

Every rule folder has one `CONVENTIONS.md`.

## Try it

Python 3, nothing to install.

```
python scripts/resolve.py bread
python scripts/check.py
```

To use it with an agent, add one line to a project's `CLAUDE.md` or `AGENTS.md`:

```
Before starting, run `python path/to/nexus-example/scripts/resolve.py bread` and follow the rules it prints.
```

## How I use the real one

I revised for a data structures exam with Claude, and rules started to form along the way: draw a picture when it helps, give hints instead of answers, how to use colours. I saved them under `school`. When I started revising for linear algebra, they were already there.

In the background it goes like this:

1. One line in a project tells Claude which branch it belongs to.
2. A script prints that branch, and Claude follows it.
3. If something new comes up, it goes to the inbox. I decide later if it becomes a rule.

This also saves tokens. My linear algebra branch is about 500 words, while the whole repo is about 2,600.

## Why not just use the AI's own memory?

An app's memory is handy, but it mostly writes itself and stays in that app. Here:

- **I decide what is saved.** Nothing becomes a rule without my approval.
- **I can see why.** Git shows what changed and when.
- **It isn't tied to one tool.** They are plain files, so any agent or person can read them.

Built with Claude Code. I designed the structure and approve every rule.
