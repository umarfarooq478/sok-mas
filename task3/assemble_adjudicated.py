"""Build PILOT.adj-independent.csv from Coder A's sheet plus the independent adjudicator's decisions.
Same normalization as the orchestrator's sheet: Coder A's row is the base (free-text fields stay Coder A's), disagreement fields are overridden,
`not studied` (removed in v1.1) becomes `not reported`, and defense_family is cut to two values. The result is labelled llm-adjudicator."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schema as S
BATCH = sys.argv[1] if len(sys.argv) > 1 else "PILOT"
if BATCH == "PILOT":   # the pilot's files live in task3/coding/v1/
    P_A, P_DEC, P_OUT = "task3/coding/v1/llm-a.csv", "task3/coding/v1/adjudication_independent.csv", "task3/coding/PILOT.adj-independent.csv"
else:
    P_A, P_DEC, P_OUT = f"task3/coding/{BATCH}.llm-a.csv", f"task3/coding/{BATCH}.adjudication.csv", f"task3/coding/{BATCH}.adjudicated.csv"
A = {r["pid"]: dict(r) for r in csv.DictReader(open(P_A, encoding="utf-8"))}
B = {r["pid"]: dict(r) for r in csv.DictReader(open(P_A.replace("llm-a", "llm-b"), encoding="utf-8"))} if BATCH != "PILOT" else {}
dec = list(csv.DictReader(open(P_DEC, encoding="utf-8")))
touched = {d["pid"] for d in dec}
unres = {}
for d in dec:
    row = A[d["pid"]]
    new = d["decision"].strip()
    if d["field"] in S.EVIDENCE_FIELDS and new != row[d["field"]].strip() and new not in S.NO_EVIDENCE_VALUES:
        row["evidence_note"] = (row["evidence_note"].rstrip("; ") + f"; {d['field']}: {d['evidence'].strip()} (adjudicator)").strip()
    row[d["field"]] = new
    if d["unresolved"] == "yes": unres.setdefault(d["pid"], []).append(d["field"])
DEPTH = {"abstract-only": 0, "abstract-plus-sections": 1, "full-text": 2}; LEVEL = {"low": 0, "medium": 1, "high": 2}
if BATCH != "PILOT":   # fields resolved by the fixed rules in schema.AUTO_RESOLVED
    for p, r in A.items():
        b = B[p]; before = (r["coded_from"], r["confidence"], r["evidence_type"])
        if DEPTH[b["coded_from"]] > DEPTH[r["coded_from"]]: r["coded_from"] = b["coded_from"]
        if LEVEL[b["confidence"]] < LEVEL[r["confidence"]]: r["confidence"] = b["confidence"]
        ev = [x.strip() for x in r["evidence_type"].split(";") if x.strip()]
        for x in (x.strip() for x in b["evidence_type"].split(";") if x.strip()):
            if x not in ev: ev.append(x)
        r["evidence_type"] = "; ".join(ev[:2])
        if (r["coded_from"], r["confidence"], r["evidence_type"]) != before: touched.add(p)
for p, r in A.items():
    # rows with no disagreement are Coder A's row unchanged (Coder B agreed on every scored field); only rows with a decision are adjudicated
    r["coder"] = "llm-adjudicator" if (p in touched or BATCH == "PILOT") else "llm-a"; r["review_status"] = "pending"
    if r["spread"] == "not studied": r["spread"] = "not reported"
    v = [x.strip() for x in r["defense_family"].split(";")]
    if len(v) > 2: r["defense_family"] = "; ".join(v[:2])
    note = ("adjudicated by an independent LLM adjudicator (task3/prompts/adjudicator.md), not by a human." if r["coder"] == "llm-adjudicator" else "Coder A's row; Coder B agreed on every scored field. No human checked it.")
    if p in unres: note += " Unresolved: " + ", ".join(unres[p]) + "."
    orig = r["review_note"] if r["review_note"] != "none" else ""
    r["review_note"] = (note + " " + orig).strip()
with open(P_OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, S.COLUMNS); w.writeheader(); w.writerows(A.values())
print("wrote", P_OUT + ";", sum(len(v) for v in unres.values()), "unresolved decisions on", len(unres), "papers")
