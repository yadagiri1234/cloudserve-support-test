<!-- DRAFT: AI-generated. Review and edit before use. -->
> **Draft notice.** This file was generated from measured evidence. Review every section before submitting.

<!-- GENERATED:START -->
# Report Skeleton

## Section list

1. Executive summary
2. The problem
3. Discovery findings
4. Requirements
5. Architecture and design
6. Implementation
7. Evaluation
8. Governance and risk
9. The requirements revision
10. Conclusions

Appendices follow section 10.

Deliverable-format property: total length 20 to 30 pages excluding appendices. Appendices are unlimited. These page counts describe the report format the Submission Guide asks for.

## 1. Executive summary (Deliverable-format property: 1 page)

- TODO(user): the problem in one paragraph
- TODO(user): what you built
- TODO(user): what it achieved
- TODO(user): the single most important caveat

## 2. The problem (Deliverable-format property: 2 to 3 pages)

Baseline figures measured on the development tickets:

| Evidence_ID | Key | Value | Tickets | Low sample | Source |
|---|---|---|---|---|---|
| EV-001 | answerable_from_docs_share | 0.714 | 500 | no | (source: findings.json, EV-001) |
| EV-047 | baseline.overall.escalation_rate | 0.562 | 500 | no | (source: findings.json, EV-047) |
| EV-048 | baseline.overall.fcr_rate | 0.438 | 500 | no | (source: findings.json, EV-048) |
| EV-049 | baseline.overall.mean_csat | 2.972 | 500 | no | (source: findings.json, EV-049) |
| EV-050 | baseline.overall.mean_resolution_time_minutes | 421.698 | 500 | no | (source: findings.json, EV-050) |
| EV-051 | baseline.overall.repeat_contact_rate | 0.216 | 500 | no | (source: findings.json, EV-051) |
| EV-074 | expected_route_share.auto_respond | 0.622 | 311 | no | (source: findings.json, EV-074) |
| EV-075 | expected_route_share.escalate | 0.378 | 189 | no | (source: findings.json, EV-075) |
| EV-128 | must_not_auto_respond_share | 0.174 | 500 | no | (source: findings.json, EV-128) |

- TODO(user): what CloudServe asked for
- TODO(user): what discovery revealed
- TODO(user): the gap between the two

## 3. Discovery findings (Deliverable-format property: 3 to 4 pages)

Interview claims checked against the tickets:

| Evidence_ID | Claim | Source interview | Value | Tickets | Source |
|---|---|---|---|---|---|
| EV-120 | About half of escalations could have been resolved by tier one with a documentation link | Daniel Okonkwo (Tier Two Support Engineer) | 0.4911 | 281 | (source: findings.json, EV-120) |
| EV-121 | 7 of 10 tickets could be answered without looking anything up (answers already known) | Sofia Restrepo (Tier One Support Agent) | 0.714 | 500 | (source: findings.json, EV-121) |
| EV-122 | Customers whose English is not their first language have the worst satisfaction scores | Sofia Restrepo (Tier One Support Agent) | {'lowest_mean_csat_segment': 'fluent', 'mean_csat_by_fluency': {'fluent': 2.95, 'non_fluent': 3.0417}, 'ticket_count_by_fluency': {'fluent': 380, 'non_fluent': 120}} | 500 | (source: findings.json, EV-122) |
| EV-123 | 7 of 10 known issues are repeats | Sofia Restrepo (Tier One Support Agent) | 0.216 | 500 | (source: findings.json, EV-123) |

Population shares:

| Evidence_ID | Key | Value | Tickets | Low sample | Source |
|---|---|---|---|---|---|
| EV-056 | channel_share.chat | 0.31 | 155 | no | (source: findings.json, EV-056) |
| EV-057 | channel_share.docs_comment | 0.156 | 78 | no | (source: findings.json, EV-057) |
| EV-058 | channel_share.email | 0.424 | 212 | no | (source: findings.json, EV-058) |
| EV-059 | channel_share.forum | 0.11 | 55 | no | (source: findings.json, EV-059) |
| EV-071 | customer_tier_share.business | 0.328 | 164 | no | (source: findings.json, EV-071) |
| EV-072 | customer_tier_share.enterprise | 0.166 | 83 | no | (source: findings.json, EV-072) |
| EV-073 | customer_tier_share.standard | 0.506 | 253 | no | (source: findings.json, EV-073) |
| EV-126 | language_fluency_share.fluent | 0.76 | 380 | no | (source: findings.json, EV-126) |
| EV-127 | language_fluency_share.non_fluent | 0.24 | 120 | no | (source: findings.json, EV-127) |
| EV-132 | urgency_share.high | 0.292 | 146 | no | (source: findings.json, EV-132) |
| EV-133 | urgency_share.low | 0.256 | 128 | no | (source: findings.json, EV-133) |
| EV-134 | urgency_share.medium | 0.452 | 226 | no | (source: findings.json, EV-134) |

The full tables belong in the appendices (Appendix C).

- TODO(user): the two or three findings that changed the design
- TODO(user): interpretation of the discovery figures

## 4. Requirements (Deliverable-format property: 2 to 3 pages)

- TODO(user): how the requirements followed from the findings (cite the requirement identifiers)
- TODO(user): limitations of the requirements

## 5. Architecture and design (Deliverable-format property: 3 to 4 pages)

- TODO(user): the system as built
- TODO(user): the alternatives you considered
- TODO(user): why you chose as you did

## 6. Implementation (Deliverable-format property: 2 to 3 pages)

| Run field | Value | Source |
|---|---|---|
| system_version | TODO(run harness) | (source: metrics.json, run.system_version) |
| ticket_count | TODO(run harness) | (source: metrics.json, run.ticket_count) |
| input_file | TODO(run harness) | (source: metrics.json, run.input_file) |

- TODO(user): how it was built
- TODO(user): what was difficult
- TODO(user): what you would restructure

## 7. Evaluation (Deliverable-format property: 3 to 4 pages)

**Run configuration**

| Field | Value | Source |
|---|---|---|
| Run mode | TODO(run harness) | (source: metrics.json, run.run_mode) |
| Providers | TODO(run harness) | (source: metrics.json, run.providers) |
| Models | TODO(run harness) | (source: metrics.json, run.models) |
| Prompt versions | TODO(run harness) | (source: metrics.json, run.prompt_versions) |

**Measured figures against targets**

No Metrics_Report exists. Run the harness, then regenerate this file.

| Metric | Measured figure | Target | Met or not met | Source |
|---|---|---|---|---|
| fcr_pct | TODO(run harness) | >= 60 | TODO(run harness) | (source: metrics.json, targets.fcr_pct) |
| mean_response_s | TODO(run harness) | < 300 s (5 min) | TODO(run harness) | (source: metrics.json, targets.mean_response_s) |
| csat_proxy | TODO(run harness) | >= 4.0 | TODO(run harness) | (source: metrics.json, targets.csat_proxy) |
| escalation_rate_pct | TODO(run harness) | <= 30 | TODO(run harness) | (source: metrics.json, targets.escalation_rate_pct) |
| classification_precision_pct | TODO(run harness) | >= 85 | TODO(run harness) | (source: metrics.json, targets.classification_precision_pct) |
| hallucination_rate_pct | TODO(run harness) | <= 5 | TODO(run harness) | (source: metrics.json, targets.hallucination_rate_pct) |
| citation_accuracy_pct | TODO(run harness) | >= 95 | TODO(run harness) | (source: metrics.json, targets.citation_accuracy_pct) |
| latency_p95_s | TODO(run harness) | < 3 s | TODO(run harness) | (source: metrics.json, targets.latency_p95_s) |
| availability_pct | TODO(run harness) | >= 99.5 | TODO(run harness) | (source: metrics.json, targets.availability_pct) |
| pii_in_outbound_answers | TODO(run harness) | = 0 | TODO(run harness) | (source: metrics.json, targets.pii_in_outbound_answers) |
| cross_group_variation_pp | TODO(run harness) | < 5 pp | TODO(run harness) | (source: metrics.json, targets.cross_group_variation_pp) |
| calibration_error_pp | TODO(run harness) | <= 5 pp | TODO(run harness) | (source: metrics.json, targets.calibration_error_pp) |
| decision_log_completeness_pct | TODO(run harness) | = 100 | TODO(run harness) | (source: metrics.json, targets.decision_log_completeness_pct) |

**Hidden-set statement** ((source: run_history.jsonl, input_file = hidden_tickets.json)):

no hidden-set run recorded

- TODO(user): method and data used for each figure
- TODO(user): interpretation of the results
- TODO(user): what you did not measure

- TODO(user): limitations: complete the sentence: the figures above should be treated with caution because ...

## 8. Governance and risk (Deliverable-format property: 2 to 3 pages)

| Metric | Measured figure | Target | Met or not met | Source |
|---|---|---|---|---|
| pii_in_outbound_answers | TODO(run harness) | = 0 | TODO(run harness) | (source: metrics.json, targets.pii_in_outbound_answers) |
| cross_group_variation_pp | TODO(run harness) | < 5 pp | TODO(run harness) | (source: metrics.json, targets.cross_group_variation_pp) |
| calibration_error_pp | TODO(run harness) | <= 5 pp | TODO(run harness) | (source: metrics.json, targets.calibration_error_pp) |
| decision_log_completeness_pct | TODO(run harness) | = 100 | TODO(run harness) | (source: metrics.json, targets.decision_log_completeness_pct) |
| hallucination_rate_pct | TODO(run harness) | <= 5 | TODO(run harness) | (source: metrics.json, targets.hallucination_rate_pct) |
| citation_accuracy_pct | TODO(run harness) | >= 95 | TODO(run harness) | (source: metrics.json, targets.citation_accuracy_pct) |

Register, fairness audit and incident procedure drafts: `docs/submission/`.

- TODO(user): risk register summary
- TODO(user): fairness audit interpretation
- TODO(user): decision logging and incident procedure

## 9. The requirements revision (Deliverable-format property: 1 to 2 pages)

Source: `docs/submission/stage_5_prd_revision_log.md`.

- TODO(user): what changed
- TODO(user): what prompted it
- TODO(user): what it taught you

## 10. Conclusions (Deliverable-format property: 1 to 2 pages)

- TODO(user): what you would do next
- TODO(user): what remains uncertain
- TODO(user): conclusion

## Appendices

Deliverable-format property: appendices are unlimited and do not count towards the total length.

| Appendix | Content | Where to find it |
|---|---|---|
| A | Filled stage workbooks | docs/submission/stage_1_discovery.md to stage_5_prd_revision_log.md |
| B | Prompt register | prompts/REGISTER.md |
| C | Discovery evidence tables | docs/evidence/findings.md |
| D | Full result tables | evaluation/results/metrics.md and per_ticket.csv |
| E | Code listings | src/ and evaluation/ |

## Declaration of AI tool use

Tools named in `ATTRIBUTION.md`:

- Kiro

- TODO(user): AI tool use declaration
<!-- GENERATED:END -->
