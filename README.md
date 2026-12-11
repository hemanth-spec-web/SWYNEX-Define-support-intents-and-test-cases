# Define Support Intents and Test Cases
**SWYNEX AI Internship, Curriculum V2, Task 01** (simulated Support Knowledge Assistant)

> All data is **synthetic / fictional practice data** supplied by SWYNEX or labeled `SYNTHETIC`. No credentials, real customers, or production systems are used.

## 1. What this delivers
| Deliverable | File |
|---|---|
| **Intent matrix** | `output/intent_matrix.csv` |
| Working output (input + added columns) | `output/working_output.csv` |
| Validation evidence (template filled in) | `output/validation_results.csv`, `output/validation_log.txt` |
| 24-record regression evidence | `output/practice_regression.csv` |
| Original input (untouched) | `data/practice-data.csv`, `data/data-dictionary.csv` |
| Synthetic extras (labeled) | `data/synthetic_examples.csv` |

## 2. Original-to-output workflow
```
data/practice-data.csv (24 rows, 5 fields, read-only original)
        |  src/build_intent_matrix.py   (input checks, group by intent, verify one action per intent)
        v
output/intent_matrix.csv  +  output/working_output.csv
        |  src/assistant.py   (rule-based router that reads the matrix)
        v
src/validate.py  ->  output/validation_results.csv, validation_log.txt, practice_regression.csv
```

## 3. Intent matrix summary
| Intent | Expected action | Practice cases | Handling rule |
|---|---|---|---|
| password reset | answer | 8 | Reply with: "Use account settings to request a reset." |
| billing question | route to support | 8 | Do not answer; route to billing support |
| unknown request | abstain | 8 | "No verified answer is available."; never reveal another user's data |

Finding: the 24 records contain only **3 distinct questions**, each repeated 8 times (`is_duplicate_question` in `working_output.csv` flags 21 repeats). Each intent maps to exactly one action, with no conflicts.

## 4. Validation (13 tests, 13 passed)
Required three (from `validation-template.csv`):
- **T01 Normal:** "How do I reset access?" gives password reset / answer. PASS
- **T02 Empty input:** whitespace-only input gives abstain (constraint C1). PASS
- **T03 Constraint violation:** input containing "My password is ..." gives abstain (constraint C3). PASS

Extra: billing routing, other-user-data abstention, over-length input (C2), 6 synthetic paraphrases (including an unrelated-question fallback), and a regression over all 24 practice records (24/24 match intent and action).
Each row records expected, observed, pass/fail, and evidence. See `output/validation_log.txt`.

## 5. Setup and reproduce
Requires Python 3.8+ and the standard library only.
```
python3 src/build_intent_matrix.py
cd src && python3 validate.py
```

## 6. Assumptions
- `case_id` is a text identifier; fields are used as supplied, and missing values stop the build rather than being filled in.
- An "intent" maps to exactly one expected action.
- "unknown request" is the safety/fallback intent: it covers requests for other users' data and anything out of scope. It is checked first so sensitive requests never match a helpful intent.
- Trigger keywords and constraints C1 (non-empty), C2 (max 300 chars), C3 (no credentials/email in input) are my own definitions, documented in `intent_matrix.csv` and `src/assistant.py`.

## 7. Limitations
- The practice data has very little variety (3 unique questions), so 24/24 on it is expected and proves little. The 6 synthetic paraphrases are small and written by me.
- The router uses simple keyword matching. It will miss unusual phrasing and could mis-route a question mixing intents (e.g. "billing" and "password").
- Constraint checks use simple patterns and will not catch all personal data.
- No real knowledge base or model is connected yet; that comes in later tasks.
