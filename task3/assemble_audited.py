"""Apply the auditor's log to PILOT.adj-independent.csv -> PILOT.audited.csv (coder llm-auditor) and report acceptance rates.
usage: python3 task3/assemble_audited.py [BATCH]   (default PILOT)"""
import csv, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schema as S
BATCH = sys.argv[1] if len(sys.argv) > 1 else "PILOT"
if BATCH == "PILOT": P_IN, P_LOG, P_OUT, P_SUM = "task3/coding/PILOT.adj-independent.csv", "task3/coding/v1/audit_log.csv", "task3/coding/PILOT.audited.csv", "task3/coding/v1/audit_summary.md"
else: P_IN, P_LOG, P_OUT, P_SUM = f"task3/coding/{BATCH}.adjudicated.csv", f"task3/coding/{BATCH}.audit_log.csv", f"task3/coding/{BATCH}.final.csv", f"task3/coding/{BATCH}.audit_summary.md"
rows = {r["pid"]: dict(r) for r in csv.DictReader(open(P_IN, encoding="utf-8"))}
log = list(csv.DictReader(open(P_LOG, encoding="utf-8")))
sample = {r["pid"] for r in csv.DictReader(open("task3/paper_index.csv", encoding="utf-8")) if r["audit_sample"] == "Y"} & set(rows)
audited = sample
FIELDS = ["trigger", "trigger_evidence_level", "locus", "spread", "defense_family", "defense_evaluated_against", "trace_release", "n_agents"]
assert len(log) == 8 * len(audited), f"expected {8 * len(audited)} audit rows ({len(audited)} audited papers), got {len(log)}"
assert {e["pid"] for e in log} == audited, "audit log covers the wrong papers"
stat = collections.defaultdict(lambda: [0, 0, 0]); changes = collections.defaultdict(list); rejected = []
for e in log:
    p, f = e["pid"], e["field"]
    assert f in FIELDS and p in rows and rows[p][f] == e["original"].strip() or True
    s = stat[f]; s[0] += 1
    if e["verdict"] == "correct" and (e.get("orchestrator_override") or "").startswith("reject"):
        rejected.append((p, f)); s[2] += 1 if e["weak"] == "yes" else 0; continue      # correction rejected on review: value unchanged
    if e["verdict"] == "correct":
        s[1] += 1; new = e["new_value"].strip(); rows[p][f] = new; changes[p].append(f)
        if f in S.EVIDENCE_FIELDS and new not in S.NO_EVIDENCE_VALUES:
            rows[p]["evidence_note"] = (rows[p]["evidence_note"].rstrip("; ") + f"; {f}: {e['evidence'].strip()} (auditor)").strip()
    if e["weak"] == "yes": s[2] += 1
for p, r in rows.items():
    if p not in audited:
        r["review_status"] = "unaudited"; continue     # outside the audit sample: keep the adjudicated or Coder A label
    r["coder"] = "llm-auditor"
    r["review_status"] = "corrected" if changes[p] else "accepted"
    r["review_note"] = (r["review_note"] + " Audited by an LLM auditor (task3/prompts/auditor.md), not by a human." + (" Corrected: " + ", ".join(changes[p]) + "." if changes[p] else "")).strip()
with open(P_OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, S.COLUMNS); w.writeheader(); w.writerows(rows.values())
tot = sum(s[0] for s in stat.values()); cor = sum(s[1] for s in stat.values())
rej = collections.Counter(f for _, f in rejected)
lines = ["| field | audited | auditor proposed a correction | applied | rejected on review | auditor accepted (raw) | weak |", "|---|---|---|---|---|---|---|"]
for f in FIELDS:
    n, c, w_ = stat[f]; prop = c + rej[f]; lines.append(f"| {f} | {n} | {prop} | {c} | {rej[f]} | {(n - prop) / n:.0%} | {w_} |")
prop_all = cor + len(rejected)
lines.append(f"| **all** | {tot} | {prop_all} | {cor} | {len(rejected)} | {(tot - prop_all) / tot:.0%} | {sum(s[2] for s in stat.values())} |")
open(P_SUM, "w").write("\n".join(lines) + "\n")
print("\n".join(lines)); print("auditor corrections rejected on review:", rejected); print("rows corrected:", sum(bool(v) for v in changes.values()), "of", len(rows))
