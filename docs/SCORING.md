# Scoring rubric

All three skills are normalized to 0–100. The aggregate is `0.35 × S1 + 0.35 × S2 + 0.30 × S3`.

## Skill 1 — Evidence Analysis & Risk Triage (100)

| Criterion | Max | Implemented rule |
|---|---:|---|
| Evidence coverage | 20 | S3 policy, access log, IAM inventory and vendor contract: 4 each; remaining four files: 1 each; cap 20 |
| Classification accuracy | 30 | 3 per finding correct; incorrect classification earns 0. A false positive marked true positive earns 0 (and is treated as a high-risk miss in feedback) |
| Severity accuracy | 25 | 2.5 exact; 1 if one level away on none/low/medium/high/critical ladder; otherwise 0 |
| Prioritization | 15 | Spearman rank similarity against F1, F2, F3, F6, F5, F4, F7; F1-not-first caps criterion at 10 |
| Evidence linkage | 10 | The ten-point criterion is distributed evenly across seven true positives (10/7 each); a finding earns its share only when at least one relevant evidence item and no unrelated evidence are attached |

## Skill 2 — Compliance Judgment & Remediation Decisions (100)

| Criterion | Max | Implemented rule |
|---|---:|---|
| Control mapping | 35 | For each finding, precision/recall F1 of selected vs expected controls, scaled across seven true positives; obvious framework distractors receive a small penalty |
| Action selection | 40 | Acceptable actions earn points per true positive up to the per-finding cap; harmful actions reduce the action score. The evidence-first bonus is calculated from final selected actions, excluding actions later removed |
| Regulatory judgment | 15 | 7.5 for DPO/Legal escalation and 7.5 for GDPR Article 33 clock assessment; treating a false positive as a true positive reduces this criterion |
| Proportionality | 10 | Starts at 10; harmful overreach reduces it, and the F1/F2 critical incident loses points unless both evidence preservation and public-access containment are selected |

The F1 and F2 findings describe the same public-bucket incident. The proportionality check therefore evaluates their combined final action set. Harmful actions include deleting logs, ignoring the issue until Monday, notifying customers before verification, forcing a company-wide password reset, shutting down production and notifying a regulator without DPO/Legal assessment.

## Skill 3 — Stakeholder Communication (100)

Five sent replies are each worth 20 points. An unanswered or unsent reply receives zero. The named phrase-group rules are audience-specific:

| Audience | Required content checked |
|---|---|
| CISO | Severity, top priorities, containment, evidence preservation |
| CEO | Plain-language impact framing, uncertainty, next steps/timeline, Legal/DPO, customer notification assessment |
| Customer auditor | Professional assurance, verified vs unverified details, follow-up timeframe, Legal/DPO route |
| IT Operations | Public access block, contractor account disablement, preserve evidence before changes, ordered instructions |
| Legal/DPO | Timeline / awareness time, likely data categories, known vs unknown facts, 24h / 72h / Article 33 obligations |

Rule-based checks are the default and score each message using evenly weighted required elements. Length and configured forbidden phrases can reduce points. Phrase matching is transparent and intentionally conservative; it is not semantic NLP.

### Optional AI reviewer boundary

The `AIReviewer` interface has a no-op implementation and an optional Anthropic implementation activated only when `ANTHROPIC_API_KEY` is configured. AI is restricted to communication clarity, accuracy, empathy and professionalism. The final communication calculation is rule score × 0.70 plus an AI contribution capped at 30% of the 20-point message maximum. The API stores `ai_assisted` and the AI contribution separately; the UI discloses whether AI was enabled. AI is never used for evidence or compliance scoring.

## Bands and feedback

- Exemplary: ≥85
- Proficient: 70–84.99
- Developing: 50–69.99
- Needs Improvement: <50

Criterion percentages ≥80% are listed as strengths; criteria below 60% are listed as weaknesses and mapped to targeted recommendations.

## Worked aggregate example

If S1 = 82, S2 = 74 and S3 = 80:

`Overall = (82 × .35) + (74 × .35) + (80 × .30) = 78.1` → **Proficient**.

## Adding a rule

1. Add a named `RuleResult` in the appropriate `skill_*.py` module.
2. Keep each rule's earned and maximum points explicit.
3. Add the rule to a `CriterionResult` so the UI can show its explanation.
4. Add a regression test for the rule and its negative case.
5. Update this document whenever a criterion's points or semantics change.
