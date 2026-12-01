"""Check an adjudication decisions file against the schema and the disagreement list. usage: python3 task3/check_decisions.py DECISIONS.csv [DISAGREEMENTS.csv]   (default list: task3/coding/v1/disagreements.csv)"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schema as S
path = sys.argv[1]
dis = list(csv.DictReader(open(sys.argv[2] if len(sys.argv) > 2 else "task3/coding/v1/disagreements.csv", encoding="utf-8")))
dec = list(csv.DictReader(open(path, encoding="utf-8")))
err = []
if [c for c in (dec[0].keys() if dec else [])] != ["pid", "field", "decision", "rationale", "evidence", "unresolved"]: err.append("header must be pid,field,decision,rationale,evidence,unresolved")
if len(dec) != len(dis): err.append(f"expected {len(dis)} rows, got {len(dec)}")
for i, (d, r) in enumerate(zip(dis, dec), 2):
    if (d["pid"], d["field"]) != (r["pid"], r["field"]): err.append(f"line {i}: expected {d['pid']} {d['field']}, got {r['pid']} {r['field']}"); continue
    f = S.BY_NAME[r["field"]]; v = r["decision"].strip(); k = f["kind"]
    if not v: err.append(f"line {i}: empty decision"); continue
    if not r["rationale"].strip() or not r["evidence"].strip(): err.append(f"line {i}: rationale and evidence are required")
    if r["unresolved"] not in ("yes", "no"): err.append(f"line {i}: unresolved must be yes or no")
    if v in ("not reported",) and f["strict"]: err.append(f"line {i}: `not reported` not allowed for {r['field']}")
    if v == "not reported": continue
    if k == "single" and v not in f["values"] and not (f.get("other_ok") and re.fullmatch(r"other:\S.*", v)): err.append(f"line {i}: {r['field']}={v!r} not allowed")
    if k == "multi":
        vals = [x.strip() for x in v.split(";") if x.strip()]
        for x in vals:
            if x not in f["values"] and not (f.get("other_ok") and re.fullmatch(r"other:\S.*", x)): err.append(f"line {i}: {r['field']} value {x!r} not allowed")
        lim = {"locus": 3, "defense_family": 2, "evidence_type": 2}.get(r["field"])
        if lim and len(vals) > lim: err.append(f"line {i}: {r['field']} allows at most {lim} values")
    if k == "pattern" and not re.fullmatch(f["pattern"], v): err.append(f"line {i}: {r['field']}={v!r} does not match {f['pattern']}")
for e in err: print("ERROR", e)
print(f"{path}: {len(dec)} decision(s), {len(err)} error(s)"); sys.exit(1 if err else 0)
