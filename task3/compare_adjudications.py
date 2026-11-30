"""Compare two adjudications of the same disagreements: the orchestrating session's and the independent adjudicator's."""
import csv, collections
a = list(csv.DictReader(open("task3/coding/v1/disagreements.orchestrator-adjudication.csv", encoding="utf-8")))
b = list(csv.DictReader(open("task3/coding/v1/adjudication_independent.csv", encoding="utf-8")))
assert [(r["pid"], r["field"]) for r in a] == [(r["pid"], r["field"]) for r in b]
norm = lambda v: "; ".join(sorted(x.strip() for x in v.split(";")))
same = collections.Counter(); tot = collections.Counter(); diff = []
for x, y in zip(a, b):
    tot[x["field"]] += 1
    if norm(x["adjudicated"]) == norm(y["decision"]): same[x["field"]] += 1
    else: diff.append((x["pid"], x["field"], x["adjudicated"], y["decision"], y["unresolved"]))
n = sum(tot.values()); k = sum(same.values())
print(f"two adjudications agree on {k} of {n} disagreements ({k / n:.0%}); {len(diff)} differ\n")
print("| field | disagreements | same decision |\n|---|---|---|")
for f, t in sorted(tot.items(), key=lambda t: -t[1]): print(f"| {f} | {t} | {same[f]} |")
print("\nDifferences (orchestrator vs independent adjudicator):")
for d in diff: print(f"  {d[0]} {d[1]}: ORCH {d[2][:60]!r} | INDEP {d[3][:60]!r} | unresolved={d[4]}")
open("task3/coding/v1/adjudication_comparison.md", "w").write(f"Two adjudications (orchestrating Claude session vs independent LLM adjudicator) agree on {k} of {n} disagreements ({k / n:.0%}).\n\nDifferences:\n\n| pid | field | orchestrator | independent | unresolved |\n|---|---|---|---|---|\n" + "\n".join(f"| {d[0]} | {d[1]} | {d[2][:80]} | {d[3][:80]} | {d[4]} |" for d in diff) + "\n")
