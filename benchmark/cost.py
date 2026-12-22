"""Estimate what the rules cost in a month of daily use, from the measured tokens.

Usage: python benchmark/cost.py

Cost is in normal-priced input tokens: 1.25 when text is first cached, 0.1 every time it
is read again. Change the assumptions below to match your own use.
"""
SESSIONS = 5 * 22        # five sessions a day, 22 days
STEPS = 50               # model calls in a session
START, END = 100_000, 250_000  # context at the start and at the end of a session
WRITE, READ = 1.25, 0.1

NEXUS = 1_820            # round 4, one topic, branch loaded at the start
ONE_FILE = {100: 2_689, 300: 5_927, 1000: 20_056}  # rounds 3 and 4, one topic


def month(tokens):
    return SESSIONS * tokens * (WRITE + READ * STEPS)


def main():
    everything = SESSIONS * (END * WRITE + (START + END) / 2 * READ * STEPS)
    print("| Rules in total | One file | Nexus | Saved on rules | Saved on everything |\n|---|---|---|---|---|")
    for rules, tokens in ONE_FILE.items():
        saved = month(tokens) - month(NEXUS)
        # The long sessions above are taken to include the one-file rules.
        print(f"| {rules:,} | {month(tokens) / 1e6:.1f}M | {month(NEXUS) / 1e6:.1f}M | {saved / month(tokens):.0%} | {saved / everything:.1%} |")


if __name__ == "__main__":
    main()
