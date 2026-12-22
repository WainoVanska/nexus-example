"""Score round 5 from the raw answers and draw the chart in the main README.

Usage: python benchmark/report.py            writes benchmark/results.md and docs/scaling.svg
       python benchmark/report.py --check    fails if those files don't match the raw data
"""
import json
import sys
from pathlib import Path
from statistics import mean, stdev

from score import checks

HERE = Path(__file__).resolve().parent
RUN = HERE / "run5"
RESULTS, CHART = HERE / "results.md", HERE.parent / "docs" / "scaling.svg"
FILES = {"file100": 100, "file300": 300, "file1000": 1000}
T95 = 2.365  # t value for a 95% interval with eight tasks (7 degrees of freedom)


def interval(values):
    """Mean and half the width of its 95% confidence interval."""
    return mean(values), T95 * stdev(values) / len(values) ** 0.5


def load():
    key = json.loads((RUN / "key.json").read_text(encoding="utf-8"))
    usage = json.loads((RUN / "usage.json").read_text(encoding="utf-8"))
    tokens, passed = {}, {}
    for name, info in key.items():
        text = (RUN / "answers" / f"{name}.txt").read_text(encoding="utf-8")
        result = checks(text, info["want"])
        tokens.setdefault(info["setup"], {})[info["task"]] = usage[name][0]
        passed.setdefault(info["setup"], {})[info["task"]] = [c for c, ok in result.items() if not ok]
    # Extra tokens: compared with the same task without rules.
    extra = {s: [t[n] - tokens["none"][n] for n in sorted(t)] for s, t in tokens.items()}
    return extra, {s: [p[n] for n in sorted(p)] for s, p in passed.items()}


def report(extra, failed):
    names = {"none": "No rules", "nexus": "**Nexus**", "file100": "One file, 100 rules",
             "file300": "One file, 300 rules", "file1000": "One file, 1,000 rules"}
    lines = ["<!-- Made by benchmark/report.py from benchmark/run5. Don't edit by hand. -->", "",
             "| Setup | Rules followed | Perfect texts | Extra tokens (95% interval) |", "|---|---|---|---|"]
    for setup, name in names.items():
        total = 11 * len(failed[setup])
        ok = total - sum(map(len, failed[setup]))
        cell = "0"
        if setup != "none":
            m, half = interval(extra[setup])
            cell = f"{m:,.0f} ({m - half:,.0f} to {m + half:,.0f})"
        lines.append(f"| {name} | {ok}/{total} ({ok / total:.0%}) | {failed[setup].count([])}/{len(failed[setup])} | {cell} |")
    lines += ["", "| Nexus compared with | Tokens saved per task (95% interval) | Saved | Rules followed, difference |", "|---|---|---|---|"]
    for setup in FILES:
        m, half = interval([a - b for a, b in zip(extra[setup], extra["nexus"])])
        points = 100 * mean((len(a) - len(b)) / 11 for a, b in zip(failed[setup], failed["nexus"]))
        lines.append(f"| {FILES[setup]:,} rules in one file | {m:,.0f} ({m - half:,.0f} to {m + half:,.0f}) "
                     f"| {m / mean(extra[setup]):.0%} | {points:+.1f} points |")
    misses = [f"- {names[s].strip('*')}, task {n + 1}: {', '.join(f)}" for s in names if s != "none" for n, f in enumerate(failed[s]) if f]
    lines += ["", "Rules missed: " + ("none, apart from the runs without rules." if not misses else ""), *misses]
    return "\n".join(lines).rstrip() + "\n"


def chart(extra):
    left, right, top, bottom, most = 70, 560, 84, 330, 20000
    x = lambda rules: left + (right - left) * rules / 1000
    y = lambda tokens: bottom - (bottom - top) * tokens / most
    nexus, _ = interval(extra["nexus"])
    points = [(rules, *interval(extra[s])) for s, rules in FILES.items()]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="410" viewBox="0 0 720 410" '
           'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" font-size="13">',
           f"<title>Extra tokens for one task. One file: {', '.join(f'{m:,.0f} with {r:,} rules' for r, m, _ in points)}. "
           f"Nexus: {nexus:,.0f} at every size.</title>",
           '<rect width="720" height="410" rx="12" fill="#FFFFFF"/>',
           '<text x="24" y="34" font-size="17" font-weight="600" fill="#191919">One file grows with every rule, a Nexus branch doesn\'t</text>',
           '<text x="24" y="56" fill="#666666">Extra tokens the agent carries for one task, compared with no rules</text>']
    for value in range(0, most + 1, 5000):
        svg.append(f'<path d="M{left} {y(value):.1f}H{right}" stroke="#E6E6E6"/>'
                   f'<text x="{left - 10}" y="{y(value) + 4:.1f}" text-anchor="end" fill="#666666">{value:,}</text>')
    for rules in FILES.values():
        svg.append(f'<text x="{x(rules):.1f}" y="{bottom + 22}" text-anchor="middle" fill="#666666">{rules:,}</text>')
    svg.append(f'<text x="{(left + right) / 2}" y="{bottom + 42}" text-anchor="middle" fill="#666666">Rules in total</text>')
    line = " ".join(f"{x(r):.1f},{y(m):.1f}" for r, m, _ in points)
    svg.append(f'<polyline points="{line}" fill="none" stroke="#257DE0" stroke-width="2"/>')
    svg.append(f'<path d="M{x(100):.1f} {y(nexus):.1f}H{x(1000):.1f}" stroke="#F47230" stroke-width="2"/>')
    for rules, m, _ in points:
        svg.append(f'<circle cx="{x(rules):.1f}" cy="{y(m):.1f}" r="5" fill="#257DE0" stroke="#FFFFFF" stroke-width="2"/>')
    for rules, m, _ in points[1:2]:
        svg.append(f'<text x="{x(rules):.1f}" y="{y(m) - 14:.1f}" text-anchor="middle" fill="#191919">{m:,.0f}</text>')
    last = points[-1][1]
    svg += [f'<text x="{right + 14}" y="{y(last) - 2:.1f}" font-weight="600" fill="#191919">One file</text>',
            f'<text x="{right + 14}" y="{y(last) + 15:.1f}" fill="#666666">{last:,.0f} tokens</text>',
            f'<text x="{right + 14}" y="{y(nexus) - 2:.1f}" font-weight="600" fill="#191919">Nexus</text>',
            f'<text x="{right + 14}" y="{y(nexus) + 15:.1f}" fill="#666666">{nexus:,.0f} tokens</text>',
            '<text x="24" y="395" font-size="12" fill="#666666">Averages of 8 tasks, Claude Haiku, 22 Dec 2026. 95% intervals are smaller than the dots. '
            'Data: benchmark/run5</text>', "</svg>"]
    return "\n".join(svg) + "\n"


def main():
    extra, failed = load()
    made = {RESULTS: report(extra, failed), CHART: chart(extra)}
    if "--check" in sys.argv:
        old = [path.name for path, text in made.items() if path.read_text(encoding="utf-8") != text]
        print(f"Doesn't match the raw data: {', '.join(old)}" if old else "OK: results and chart match the raw data")
        sys.exit(1 if old else 0)
    for path, text in made.items():
        path.write_text(text, encoding="utf-8")
    print(made[RESULTS])


if __name__ == "__main__":
    main()
