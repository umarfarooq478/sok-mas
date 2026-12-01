"""Write the list of disagreements the adjudicator must decide: all disagreements minus the fields resolved by fixed rules (schema.AUTO_RESOLVED).
usage: python3 task3/make_adjudication_list.py BATCH   -> task3/coding/BATCH.adjudication_input.csv"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schema as S
b = sys.argv[1]
rows = list(csv.DictReader(open(f"task3/coding/{b}.disagreements.csv", encoding="utf-8")))
keep = [r for r in rows if r["field"] not in S.AUTO_RESOLVED]
with open(f"task3/coding/{b}.adjudication_input.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["pid", "field", "llm_a", "llm_b"]); [w.writerow([r["pid"], r["field"], r["llm_a"], r["llm_b"]]) for r in keep]
print(f"{len(rows)} disagreements, {len(rows) - len(keep)} resolved by fixed rule, {len(keep)} for the adjudicator -> task3/coding/{b}.adjudication_input.csv")
