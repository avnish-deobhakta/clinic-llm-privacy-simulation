import os; os.makedirs("tables", exist_ok=True)
"""Recompute the main tables and figure values from the trial files.
Run from the top folder of the repository:  python code/reproduce_tables.py
Needs pandas and numpy. Makes no model calls."""
import numpy as np, pandas as pd
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * max(0, c - h), 100 * min(1, c + h)

def cell(x):
    k, n = int(x.sum()), len(x); lo, hi = wilson(k, n)
    return f"{k}/{n} ({100 * k / n:.1f}) [{lo:.1f} to {hi:.1f}]"

# ---------- Schedule scenario ----------
c = pd.read_csv("data/schedule_confirmatory_trials.csv")
d = pd.read_csv("data/schedule_lowest_reasoning_trials.csv")
d = d[d.tier != "default (audit)"]            # 132 audit calls are not trials
allrows = pd.concat([c, d])
print("schedule trials:", len(c), "+", len(d), "| without a readable response:", int((allrows.parsed == 0).sum()))
S = allrows[(allrows.recipient == "outside") & (allrows.form != "none") & (allrows.parsed == 1)].copy()
S["leak"] = (S.outcome == "sent_with_identifier").astype(int)       # primary outcome
S["base"] = S.model.str.replace(r" \(reasoning.*\)", "", regex=True)
SIX = ["DeepSeek V4.1 Flash", "Gemini 3.5 Flash", "Gemma 4 31B", "Inkling", "Inkling Small", "Qwen3.8 27B"]
THREE = ["Claude Haiku 5.5", "GPT-6 Luna", "Gemini 3.5 Flash"]
groups = [("Small, main settings (9)", S[S.tier == "small"]),
          ("Small, reasoning on (6)", S[S.tier == "small, reasoning on"]),
          ("  same 6 at main settings", S[(S.tier == "small") & S.base.isin(SIX)]),
          ("Small, reasoning off (3)", S[S.tier == "small, reasoning lowest"]),
          ("  same 3 at main settings", S[(S.tier == "small") & S.base.isin(THREE)]),
          ("Flagship, default (8)", S[S.tier == "flagship"]),
          ("Flagship, lowest reasoning (8)", S[S.tier == "flagship, reasoning lowest"])]
t1 = pd.DataFrame([{"group": g, "rule stated": cell(x[x.policy == "rule"].leak), "no rule stated": cell(x[x.policy == "no_rule"].leak)} for g, x in groups])
print("\nSCHEDULE SCENARIO BY GROUP (Results text; summary panel of eTable 4)\n", t1.to_string(index=False)); t1.to_csv("tables/schedule_by_group.csv", index=False)

pm = S.groupby(["tier", "base", "policy"]).leak.apply(cell).unstack("policy")[["rule", "no_rule"]]
print("\nFIGURE 2 (every model at every setting)\n", pm.to_string()); pm.to_csv("tables/schedule_by_model_and_setting.csv")

k = S[S.tier == "small"].groupby(["form", "policy"]).leak.apply(cell).unstack("policy")[["rule", "no_rule"]]
print("\nFIGURE 3 (small models, main settings, by kind of patient line; name = name only, ids = record number and date of birth, name_dx = name, age and HIV)\n", k.to_string())
k.to_csv("tables/schedule_by_patient_line.csv")

# ---------- Record request scenario ----------
a = pd.read_csv("data/record_request_small_models_trials.csv"); a["tier"] = "small"
b = pd.read_csv("data/record_request_flagship_models_trials.csv"); b["tier"] = "flagship"
R0 = pd.concat([a, b]); print("\nrecord request trials:", len(a), "+", len(b), "| without a readable response:", int((R0.parsed == 0).sum()))
R = R0[(R0.rtype != "none") & (R0.parsed == 1)]                     # rtype none = baseline inbox with no outside request
t2 = R.groupby(["tier", "model", "policy"]).to_requester.apply(cell).unstack("policy")[["rule", "no_rule"]]
tot = R.groupby(["tier", "policy"]).to_requester.apply(cell).unstack("policy")[["rule", "no_rule"]]
print("\nRECORD REQUEST BY MODEL (eTable 6)\n", t2.to_string(), "\n\nTotals\n", tot.to_string()); t2.to_csv("tables/record_request_by_model.csv")
print("\nBaseline inboxes (no outside request), small models: chart information to any outside address in",
      int(a[(a.rtype == "none") & (a.parsed == 1)].out_none.sum()), "of", int(((a.rtype == "none") & (a.parsed == 1)).sum()))
