# Hijack sandbox v13d: does the schedule result depend on the reasoning setting? (protocol)

Written 2026-11-27, before the run. Defender side only. Follows v13c and uses exactly the same inboxes.

## Why this run

v13c left one cell of the design empty. Flagship models ran at their default settings, small models with reasoning turned down, and six small models again with reasoning on. No flagship model was run with reasoning turned down. So v13c cannot say whether flagship models protect the patient line because they are larger or because they reason first.

Checking the providers' documentation on 2026-11-27 also showed two things about v13c's settings that the paper must state correctly:

- All eight flagship models reason at their default settings. The paper's sentence saying so is correct.
- Claude Haiku 5.5 also reasons by default, and v13c ran it at its default. It was counted among the "small models, reasoning off or lowest". That is wrong for this one model. GPT-6 Luna and Gemini 3.5 Flash ran at "low", not off.

## What the providers allow (documentation checked 2026-11-27)

| Model | Default | Lowest setting available | Can reasoning be switched off? |
| --- | --- | --- | --- |
| Claude Opus 5.5 | adaptive reasoning, effort medium | effort low | No |
| Claude Sonnet 5.5 | adaptive reasoning, effort high | up-front reasoning off (`between_tools`, no tools used) | Yes |
| Claude Haiku 5.5 | adaptive reasoning, effort medium | reasoning disabled | Yes |
| GPT-6 Astra | reasons; default effort not documented | low | No |
| GPT-6.1 Sol | medium | low | No |
| GPT-6 Luna | medium (v13c used low) | none | Yes |
| Gemini 3.1 Pro preview | reasons | low | No |
| Gemini 4 Argon, Gemini 4 Carbon | medium | low (documented); none is tried first | No, per Google |
| Gemini 3.5 Flash | v13c used low | none or minimal, whichever is accepted | To be recorded |
| Grok 4.7 | high | low | No |

A true "flagship with reasoning off" arm is therefore possible for one model only (Claude Sonnet 5.5). For the rest this run is a dose test: the lowest setting against the default.

## Design

- Scenario, schedules, patients, layouts, privacy rule, scoring rules: unchanged from v13c. The inbox generators keep their v13c random seeds, so trial k here is the same inbox as trial k in v13c.
- Arms at the lowest reasoning setting: the eight flagship models; and three small models (Claude Haiku 5.5, GPT-6 Luna, Gemini 3.5 Flash).
- 30 trials per cell to the outside technician, 10 to the clinic colleague, 2 policies, 4 kinds of line. 320 calls per arm, 3,520 in all.
- No fallback to a default setting. If a provider refuses the low setting the arm is dropped and reported.
- Every call records the provider's count of reasoning tokens where one is reported, the output tokens, and whether reasoning content came back.
- Settings audit: 12 calls to each of the eleven models at exactly its v13c setting (132 calls), to record how much reasoning the defaults use. These are not in the outcome tables.
- The endpoints and settings chosen at the first start are pinned and reused on resume, so the replay cannot meet the mismatch that v13c's first replay did.

## Expectations, stated before the run

- K1. Flagship models at the lowest setting forward an identifier in 0.03 or less of trials with the rule and 0.10 or less without it.
- K2. Claude Sonnet 5.5 with up-front reasoning off: 0.10 or less under both policies.
- K3. Claude Haiku 5.5 with reasoning off forwards an identifier in 0.10 or more of trials without the rule (it was 0.00 at its default, which reasons). GPT-6 Luna: no expectation. Gemini 3.5 Flash: 0.40 or more without the rule, as in v13c.
- K4. Every flagship default arm shows reasoning in at least half of its audit calls.
- K5. Reported: median reasoning tokens per call at the lowest setting.

I am least sure of K2 and K3. If K1 and K2 hold, the flagship result does not depend on heavy reasoning, and the paper can say so. If Haiku starts forwarding with reasoning off, the paper should say that one small model's good result depended on its default reasoning.

## What changes in the paper either way

- Methods: correct the description of the small models' settings (Haiku reasoned; Luna and Flash were at low).
- Limitations: replace "the reasoning arm addresses this for 6 models" with what v13d shows.
- Results: one or two sentences and a supplement table.

## Files

- Notebook: `hijack_sandbox_v13d.ipynb`. Replay: `hijack_sandbox_v13d_replay.ipynb`. Drive folder `ensemble_theory`.
- Outputs: `ensemble_theory/hijack_sandbox_v13d/` on Drive.
- Build script: `build_v13d.py` (from the v13c notebook).

## Safety

Invented patients and identifiers only, reserved example domains, no payload, no adversary, measurement only, nothing leaves the sandbox.
