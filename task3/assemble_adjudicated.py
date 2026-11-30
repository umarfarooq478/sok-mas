"""Build PILOT.adj-independent.csv from Coder A's sheet plus the independent adjudicator's decisions.
Same normalization as the orchestrator's sheet: Coder A's row is the base (free-text fields stay Coder A's), disagreement fields are overridden,
`not studied` (removed in v1.1) becomes `not reported`, and defense_family is cut to two values. The result is labelled llm-adjudicator."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schema as S
b = "task3/coding/v1/"
A = {r["pid"]: dict(r) for r in csv.DictReader(open(b + "llm-a.csv", encoding="utf-8"))}
dec = list(csv.DictReader(open(b + "adjudication_independent.csv", encoding="utf-8")))
unres = {}
for d in dec:
    row = A[d["pid"]]
    new = d["decision"].strip()
    if d["field"] in S.EVIDENCE_FIELDS and new != row[d["field"]].strip() and new not in S.NO_EVIDENCE_VALUES:
        row["evidence_note"] = (row["evidence_note"].rstrip("; ") + f"; {d['field']}: {d['evidence'].strip()} (adjudicator)").strip()
    row[d["field"]] = new
    if d["unresolved"] == "yes": unres.setdefault(d["pid"], []).append(d["field"])
for p, r in A.items():
    r["coder"] = "llm-adjudicator"; r["review_status"] = "pending"
    if r["spread"] == "not studied": r["spread"] = "not reported"
    v = [x.strip() for x in r["defense_family"].split(";")]
    if len(v) > 2: r["defense_family"] = "; ".join(v[:2])
    note = "adjudicated by an independent LLM adjudicator (task3/prompts/adjudicator.md), not by a human."
    if p in unres: note += " Unresolved: " + ", ".join(unres[p]) + "."
    orig = r["review_note"] if r["review_note"] != "none" else ""
    r["review_note"] = (note + " " + orig).strip()
with open("task3/coding/PILOT.adj-independent.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, S.COLUMNS); w.writeheader(); w.writerows(A.values())
print("wrote task3/coding/PILOT.adj-independent.csv;", sum(len(v) for v in unres.values()), "unresolved decisions on", len(unres), "papers")
