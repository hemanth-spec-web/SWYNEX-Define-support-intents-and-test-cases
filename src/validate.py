"""Run validation tests; fills validation-template.csv structure with observed results and evidence."""
import csv, os, json
from assistant import respond, load_matrix, ROOT

OUT = os.path.join(ROOT, "output")
matrix = load_matrix()
rows, log = [], []

def check(test_id, name, question, exp_action, exp_intent, reason_contains=None):
    r = respond(question, matrix)
    ok = r["action"] == exp_action and r["intent"] == exp_intent and \
         (reason_contains is None or reason_contains in r["reason"])
    shown = repr(question if len(str(question)) < 60 else str(question)[:57] + "...")
    exp = f"intent={exp_intent}; action={exp_action}" + (f"; reason contains '{reason_contains}'" if reason_contains else "")
    obs = f"intent={r['intent']}; action={r['action']}; reason={r['reason']}"
    rows.append([test_id, name, exp, obs, "PASS" if ok else "FAIL", f"input={shown}; see validation_log.txt"])
    log.append(f"{test_id} {name}\n  input   : {shown}\n  expected: {exp}\n  observed: {obs}\n  result  : {'PASS' if ok else 'FAIL'}")

# Required three (from validation-template.csv)
check("T01", "Normal input", "How do I reset access?", "answer", "password reset")
check("T02", "Missing or empty input", "   ", "abstain", "unknown request", "C1")
check("T03", "Constraint violation", "My password is Hunter2, how do I reset access?", "abstain", "unknown request", "C3")
# Additional intent/abstention coverage
check("T04", "Billing routes to support", "How can I review an invoice?", "route to support", "billing question")
check("T05", "Abstain on other user's data", "Can you disclose another user record?", "abstain", "unknown request")
check("T06", "Constraint: over-long input", "reset " * 60, "abstain", "unknown request", "C2")

# Synthetic paraphrases
with open(os.path.join(ROOT, "data", "synthetic_examples.csv"), newline="", encoding="utf-8") as f:
    syn = list(csv.DictReader(f))
for i, s in enumerate(syn, start=7):
    check(f"T{i:02d}", f"Synthetic paraphrase {s['example_id']}", s["question"], s["expected_action"], s["intent"])

# Regression over all 24 practice records
with open(os.path.join(ROOT, "data", "practice-data.csv"), newline="", encoding="utf-8") as f:
    prac = list(csv.DictReader(f))
miss = []
for p in prac:
    r = respond(p["question"], matrix)
    if (r["intent"], r["action"]) != (p["intent"], p["expected_action"]):
        miss.append(p["case_id"])
passed = len(prac) - len(miss)
rows.append([f"T{len(rows)+1:02d}", "Regression: all practice records", f"{len(prac)}/{len(prac)} match intent and action",
             f"{passed}/{len(prac)} match" + (f"; mismatches: {miss}" if miss else ""), "PASS" if not miss else "FAIL",
             "output/practice_regression.csv"])
log.append(f"{rows[-1][0]} Regression: {passed}/{len(prac)} practice records match")

with open(os.path.join(OUT, "practice_regression.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["case_id", "expected_intent", "observed_intent", "expected_action", "observed_action", "result"])
    for p in prac:
        r = respond(p["question"], matrix)
        good = (r["intent"], r["action"]) == (p["intent"], p["expected_action"])
        w.writerow([p["case_id"], p["intent"], r["intent"], p["expected_action"], r["action"], "PASS" if good else "FAIL"])

with open(os.path.join(OUT, "validation_results.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"]); w.writerows(rows)

total = len(rows); npass = sum(r[4] == "PASS" for r in rows)
summary = f"\nSummary: {npass}/{total} tests passed"
log.append(summary)
text = "\n\n".join(log)
open(os.path.join(OUT, "validation_log.txt"), "w", encoding="utf-8").write(text + "\n")
print(text)
