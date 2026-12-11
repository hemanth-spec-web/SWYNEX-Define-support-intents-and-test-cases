"""Build the intent matrix and working output from practice-data.csv.

Original input (data/practice-data.csv) is never modified.
Outputs: output/intent_matrix.csv, output/working_output.csv
"""
import csv, os, sys
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "practice-data.csv")
OUT = os.path.join(ROOT, "output")
os.makedirs(OUT, exist_ok=True)

# Author-defined (documented in README): matching keywords and abstention rules per intent.
KEYWORDS = {
    "password reset": "reset;password;login;credentials;forgot",
    "billing question": "invoice;billing;charged;charge;payment;bill",
    "unknown request": "another user;someone else;other user;disclose",
}
RULES = {
    "password reset": "Answer directly from the reference answer.",
    "billing question": "Do not answer; route to the billing support team.",
    "unknown request": "Abstain: no verified answer; never reveal other users' data.",
}

with open(SRC, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# Input checks (do not silently replace missing values)
required = ["case_id", "intent", "question", "reference_answer", "expected_action"]
for i, r in enumerate(rows, start=2):
    for k in required:
        if not (r.get(k) or "").strip():
            sys.exit(f"Missing value in row {i}, field {k}: fix source, not silently replaced")

groups = OrderedDict()
for r in rows:
    groups.setdefault(r["intent"], []).append(r)

# Intent matrix
with open(os.path.join(OUT, "intent_matrix.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["intent", "expected_action", "canonical_question", "reference_answer",
                "practice_case_count", "case_ids", "trigger_keywords", "handling_rule"])
    for intent, rs in groups.items():
        actions = {r["expected_action"] for r in rs}
        assert len(actions) == 1, f"{intent}: conflicting actions {actions}"
        w.writerow([intent, actions.pop(), rs[0]["question"], rs[0]["reference_answer"],
                    len(rs), " ".join(r["case_id"] for r in rs),
                    KEYWORDS[intent], RULES[intent]])

# Working output: copy of input + added columns (original columns untouched)
seen = set()
with open(os.path.join(OUT, "working_output.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(required + ["is_duplicate_question", "group_size"])
    for r in rows:
        key = (r["intent"], r["question"])
        w.writerow([r[k] for k in required] + [key in seen, len(groups[r["intent"]])])
        seen.add(key)

print(f"Read {len(rows)} records, built {len(groups)} intents:")
for intent, rs in groups.items():
    print(f"  {intent}: {len(rs)} cases, action={rs[0]['expected_action']}")
