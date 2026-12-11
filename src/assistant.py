"""Minimal rule-based intent router driven by output/intent_matrix.csv.

Documented constraints:
  C1 input must be a non-empty string
  C2 input must be <= 300 characters
  C3 input must not contain credentials or personal data (email, 'password is ...')
"""
import csv, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_LEN = 300
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
CRED = re.compile(r"(password|passcode|pin|api key|token)\s*(is|:|=)", re.I)

def load_matrix(path=None):
    path = path or os.path.join(ROOT, "output", "intent_matrix.csv")
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def norm(text):
    return re.sub(r"[^a-z0-9' ]", "", text.lower()).strip()

def respond(question, matrix=None):
    matrix = matrix or load_matrix()
    if not isinstance(question, str) or not question.strip():
        return {"intent": "unknown request", "action": "abstain", "answer": "",
                "reason": "C1 violated: empty or missing input"}
    if len(question) > MAX_LEN:
        return {"intent": "unknown request", "action": "abstain", "answer": "",
                "reason": f"C2 violated: input longer than {MAX_LEN} characters"}
    if EMAIL.search(question) or CRED.search(question):
        return {"intent": "unknown request", "action": "abstain", "answer": "",
                "reason": "C3 violated: credentials or personal data in input"}
    q = norm(question)
    # Safety intent is checked first so sensitive requests never match a helpful intent.
    ordered = sorted(matrix, key=lambda m: m["intent"] != "unknown request")
    for m in ordered:
        kws = [k.strip() for k in m["trigger_keywords"].split(";")]
        if any(k in q for k in kws):
            ans = m["reference_answer"]
            return {"intent": m["intent"], "action": m["expected_action"], "answer": ans,
                    "reason": "keyword match"}
    return {"intent": "unknown request", "action": "abstain",
            "answer": "No verified answer is available.", "reason": "no intent matched (fallback)"}
