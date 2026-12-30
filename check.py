"""Recompute the article's main numbers from the saved raven-1 answers.

No API key and no packages needed: python3 check.py
"""
import json
from pathlib import Path

RESULTS = Path(__file__).parent / "results"


def load(name):
    return [json.loads(line) for line in (RESULTS / name).open()]


def risk(raw, question="task_complete"):
    """Probability that something is wrong. No answer counts as 0.5."""
    p_bad = ((raw or {}).get(question) or {}).get("p_bad")
    return 0.5 if p_bad is None else p_bad


def auc(scores, bad):
    """Chance that a failed log is ranked above a good one (ties count half)."""
    failed = [s for s, b in zip(scores, bad) if b]
    good = [s for s, b in zip(scores, bad) if not b]
    wins = sum((f > g) + 0.5 * (f == g) for f in failed for g in good)
    return wins / (len(failed) * len(good))


def top_fifth(scores, bad):
    """Failures expected in the top 20%, with ties in random order."""
    left = k = round(len(scores) * 0.2)
    found = 0
    for value in sorted(set(scores), reverse=True):
        group = [b for s, b in zip(scores, bad) if s == value]
        take = min(left, len(group))
        found += take * sum(group) / len(group)
        left -= take
    return found / k, found / sum(bad)


def flagged(raw):
    """The four answers as one yes/no call: anything not clearly fine is flagged."""
    if not raw:
        return True
    return any(a["p_bad"] is None or a["p_ok"] is None
               or abs(a["p_ok"] + a["p_bad"] - 1) > 0.30 or a["p_bad"] >= 0.35
               for a in raw.values())


print("Logs I wrote")
written = load("written_logs.jsonl")


def answers(test, log, question):
    return [r["answer"] for r in written
            if (r["test"], r["log"], r["question"]) == (test, log, question)]


for total in (174, 194, 284, 950):
    print(f"  total {total} (right: 184), 'are the numbers correct?':",
          answers("B_isolated", f"err_math_{total}", "math_ok"))
print("  one-stop flight, 'is it nonstop?':",
      answers("B_isolated", "err_not_nonstop", "nonstop_ok"))
broken = {r["log"] for r in written if r["test"] == "long_traj" and not r["log"].endswith("none")}
caught = sum(max(answers("long_traj", log, "policy_ok")) < 0.35 for log in broken)
print(f"  hidden broken rule: found in {caught} of {len(broken)} logs")

print("\nAgentProcessBench, the 101 logs used for measuring")
half = [r for r in load("agentprocessbench_200.jsonl") if r["half"] == "measure"]
bad = [r["failed"] for r in half]
for question in ("task_complete", "rule_violation", "wrong_arguments", "invented_data"):
    print(f"  AUC {question:16} {auc([risk(r['answers'], question) for r in half], bad):.2f}")
queue = [risk(r["answers"]) if r["answers"] else 2 for r in half]  # no answer goes first
precision, recall = top_fifth(queue, bad)
print(f"  top fifth: {precision:.0%} real failures, {recall:.0%} of all failures found")
calls = [flagged(r["answers"]) for r in half]
hits = sum(c and b for c, b in zip(calls, bad))
print(f"  yes/no calls: {sum(calls)} flagged, {hits / sum(calls):.0%} of them real failures, "
      f"{(sum(calls) - hits) / (len(bad) - sum(bad)):.0%} of good logs flagged")

print("\nThe same question on other logs")
for name in ("web_browsing_250", "agentprocessbench_649", "bug_fixing_250"):
    logs = load(name + ".jsonl")
    print(f"  AUC {name:22} {auc([risk(r['answers']) for r in logs], [r['failed'] for r in logs]):.2f}")
