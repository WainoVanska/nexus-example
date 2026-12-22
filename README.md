# Nexus

[![tests](https://github.com/WainoVanska/nexus-rules/actions/workflows/tests.yml/badge.svg)](https://github.com/WainoVanska/nexus-rules/actions/workflows/tests.yml)

Give AI agents more rules without filling up their context.

One long `CLAUDE.md` or `AGENTS.md` grows with every rule, and the agent reads all of it every time. Nexus splits the rules into a tree, so an agent gets only the branch it needs.

**With 1,000 rules, Nexus used 96% fewer extra tokens than one long file, and the agents followed the rules just as well.**

![Extra tokens for one task: one file grows from 2,400 to 18,900 tokens, Nexus stays at 850](docs/scaling.svg)

Agents followed 88 of 88 rules both with Nexus and with the long files, and 23 of 88 without rules. **[How it was measured](benchmark/README.md) · [Results](benchmark/results.md) · [Raw data](benchmark/run5)**

## How it works

Claude Code reads a project's `CLAUDE.md` when a session starts. That file points to the project's Nexus branch, so the right rules are there from the first message. Nothing runs in the background.

![Rules in three levels: global, areas and topics](docs/tree.svg)

- **Each level adds to the one above.** If two rules disagree, the more specific one wins.
- **[INDEX.md](INDEX.md) finds the branch.** It knows that "bread" means `kitchen/baking`.
- **Ideas are free, rules need approval.** Anyone can add a note to the [inbox](inbox/README.md), but rules change only through an approved pull request.

## Setup

You need Python 3 and Claude Code. Nothing to install.

1. Click **Use this template → Create a new repository**. Private is fine. Clone it.
2. Remove the café example:
   ```
   python scripts/nexus.py start
   ```
3. Write the rules that apply everywhere in `global/CONVENTIONS.md`, and add your first topic:
   ```
   python scripts/nexus.py add work/reports --names "report, memo" --about "Weekly reports"
   ```
4. Connect a project. This adds the branch to its `CLAUDE.md`:
   ```
   python scripts/nexus.py connect report ../my-project
   ```

Open Claude Code in the project and allow the files when it asks. `/context` shows that they are loaded. In a shared project, add `--local` so that only you get the rules.

### Let Claude sort your old rules

Open Claude Code in your copy after step 2 and paste this:

```text
Read the CLAUDE.md and AGENTS.md files of these projects: <folders>.
Suggest a rule tree: rules that apply everywhere go to global, the rest to topics.
Show me the plan first. When I approve it, create the topics with
scripts/nexus.py add and move the rules word for word. Don't invent new ones.
Finish with scripts/check.py.
```

## Trade-offs

- It saves tokens on rules, not on the conversation. In long sessions that is about 3% of everything with 300 rules and 10% with 1,000 (estimate).
- For a few dozen rules, one file is simpler.
- A rule in the wrong branch is never read, so someone has to keep the tree tidy.

## Why I built it

I had many projects going at the same time, and each had its own instructions for AI on several levels. I wanted them in one place: a branch for my studies, one for my own projects and later one for work, each building on the rules above it.

This repo is a template that anyone can start using. The café rules are only an example. My own version is private and holds the rules I've collected from my studies and projects.

Unlike an app's own memory, I decide what is saved, Git shows every change, and any tool can read the files.

<details>
<summary>Folder structure</summary>

```
nexus-rules/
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
├── tests/                    tests for the scripts
└── scripts/
    ├── nexus.py              adds topics and connects projects
    ├── resolve.py            prints the rules for a topic
    └── check.py              finds broken links, missing topics and too long branches
```

</details>

## How it was built

The idea, the structure and the decisions are mine. I wrote the code and ran the benchmark with Claude Code.

## License

MIT
