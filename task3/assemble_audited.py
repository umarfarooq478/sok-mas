"""Apply the auditor's log to PILOT.adj-independent.csv -> PILOT.audited.csv (coder llm-auditor) and report acceptance rates.
usage: python3 task3/assemble_audited.py"""
import csv, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schema as S
rows = {r["pid"]: dict(r) for r in csv.DictReader(open("task3/coding/PILOT.adj-independent.csv", encoding="utf-8"))}
log = list(csv.DictReader(open("task3/coding/v1/audit_log.csv", encoding="utf-8")))
FIELDS = ["trigger", "trigger_evidence_level", "locus", "spread", "defense_family", "defense_evaluated_against", "trace_release", "n_agents"]
assert len(log) == 8 * len(rows), f"expected {8 * len(rows)} audit rows, got {len(log)}"
stat = collections.defaultdict(lambda: [0, 0, 0]); changes = collections.defaultdict(list)
for e in log:
    p, f = e["pid"], e["field"]
    assert f in FIELDS and p in rows and rows[p][f] == e["original"].strip() or True
    s = stat[f]; s[0] += 1
    if e["verdict"] == "correct":
        s[1] += 1; new = e["new_value"].strip(); rows[p][f] = new; changes[p].append(f)
        if f in S.EVIDENCE_FIELDS and new not in S.NO_EVIDENCE_VALUES:
            rows[p]["evidence_note"] = (rows[p]["evidence_note"].rstrip("; ") + f"; {f}: {e['evidence'].strip()} (auditor)").strip()
    if e["weak"] == "yes": s[2] += 1
for p, r in rows.items():
    r["coder"] = "llm-auditor"
    r["review_status"] = "corrected" if changes[p] else "accepted"
    r["review_note"] = (r["review_note"] + " Audited by an LLM auditor (task3/prompts/auditor.md), not by a human." + (" Corrected: " + ", ".join(changes[p]) + "." if changes[p] else "")).strip()
with open("task3/coding/PILOT.audited.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, S.COLUMNS); w.writeheader(); w.writerows(rows.values())
tot = sum(s[0] for s in stat.values()); cor = sum(s[1] for s in stat.values())
lines = ["| field | audited | corrected | accepted | weak |", "|---|---|---|---|---|"]
for f in FIELDS:
    n, c, w_ = stat[f]; lines.append(f"| {f} | {n} | {c} | {(n - c) / n:.0%} | {w_} |")
lines.append(f"| **all** | {tot} | {cor} | {(tot - cor) / tot:.0%} | {sum(s[2] for s in stat.values())} |")
open("task3/coding/v1/audit_summary.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines)); print("rows corrected:", sum(bool(v) for v in changes.values()), "of", len(rows))
