# Discovery findings

Generated from `development_tickets.json` (500 tickets). Measured values only; no claim verdicts are stated.

## Interview claims (measured)

| Evidence_ID | Source interview | Claim | Measured value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|---|
| EV-120 | Daniel Okonkwo (Tier Two Support Engineer) | About half of escalations could have been resolved by tier one with a documentation link | 0.4911 | 281 | no | None |
| EV-121 | Sofia Restrepo (Tier One Support Agent) | 7 of 10 tickets could be answered without looking anything up (answers already known) | 0.714 | 500 | no | None |
| EV-122 | Sofia Restrepo (Tier One Support Agent) | Customers whose English is not their first language have the worst satisfaction scores | `{"lowest_mean_csat_segment": "fluent", "mean_csat_by_fluency": {"fluent": 2.95, "non_fluent": 3.0417}, "ticket_count_by_fluency": {"fluent": 380, "non_fluent": 120}}` | 500 | no | None |
| EV-123 | Sofia Restrepo (Tier One Support Agent) | 7 of 10 known issues are repeats | 0.216 | 500 | no | None |

## answerable_from_docs_share

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-001 | answerable_from_docs_share | 0.714 | 500 | no | None |

## baseline

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-002 | baseline.customer_region.asia_pacific.escalation_rate | 0.605 | 119 | no | None |
| EV-003 | baseline.customer_region.asia_pacific.fcr_rate | 0.395 | 119 | no | None |
| EV-004 | baseline.customer_region.asia_pacific.mean_csat | 2.9412 | 119 | no | None |
| EV-005 | baseline.customer_region.asia_pacific.mean_resolution_time_minutes | 422.8487 | 119 | no | None |
| EV-006 | baseline.customer_region.asia_pacific.repeat_contact_rate | 0.2185 | 119 | no | None |
| EV-007 | baseline.customer_region.europe.escalation_rate | 0.5629 | 151 | no | None |
| EV-008 | baseline.customer_region.europe.fcr_rate | 0.4371 | 151 | no | None |
| EV-009 | baseline.customer_region.europe.mean_csat | 3.0066 | 151 | no | None |
| EV-010 | baseline.customer_region.europe.mean_resolution_time_minutes | 422.7881 | 151 | no | None |
| EV-011 | baseline.customer_region.europe.repeat_contact_rate | 0.2185 | 151 | no | None |
| EV-012 | baseline.customer_region.latin_america.escalation_rate | 0.6167 | 60 | no | None |
| EV-013 | baseline.customer_region.latin_america.fcr_rate | 0.3833 | 60 | no | None |
| EV-014 | baseline.customer_region.latin_america.mean_csat | 2.7333 | 60 | no | None |
| EV-015 | baseline.customer_region.latin_america.mean_resolution_time_minutes | 458.8167 | 60 | no | None |
| EV-016 | baseline.customer_region.latin_america.repeat_contact_rate | 0.25 | 60 | no | None |
| EV-017 | baseline.customer_region.north_america.escalation_rate | 0.5118 | 170 | no | None |
| EV-018 | baseline.customer_region.north_america.fcr_rate | 0.4882 | 170 | no | None |
| EV-019 | baseline.customer_region.north_america.mean_csat | 3.0471 | 170 | no | None |
| EV-020 | baseline.customer_region.north_america.mean_resolution_time_minutes | 406.8235 | 170 | no | None |
| EV-021 | baseline.customer_region.north_america.repeat_contact_rate | 0.2 | 170 | no | None |
| EV-022 | baseline.customer_tier.business.escalation_rate | 0.5183 | 164 | no | None |
| EV-023 | baseline.customer_tier.business.fcr_rate | 0.4817 | 164 | no | None |
| EV-024 | baseline.customer_tier.business.mean_csat | 2.9146 | 164 | no | None |
| EV-025 | baseline.customer_tier.business.mean_resolution_time_minutes | 358.8049 | 164 | no | None |
| EV-026 | baseline.customer_tier.business.repeat_contact_rate | 0.2317 | 164 | no | None |
| EV-027 | baseline.customer_tier.enterprise.escalation_rate | 0.6265 | 83 | no | None |
| EV-028 | baseline.customer_tier.enterprise.fcr_rate | 0.3735 | 83 | no | None |
| EV-029 | baseline.customer_tier.enterprise.mean_csat | 3.0482 | 83 | no | None |
| EV-030 | baseline.customer_tier.enterprise.mean_resolution_time_minutes | 483.6988 | 83 | no | None |
| EV-031 | baseline.customer_tier.enterprise.repeat_contact_rate | 0.241 | 83 | no | None |
| EV-032 | baseline.customer_tier.standard.escalation_rate | 0.5692 | 253 | no | None |
| EV-033 | baseline.customer_tier.standard.fcr_rate | 0.4308 | 253 | no | None |
| EV-034 | baseline.customer_tier.standard.mean_csat | 2.9842 | 253 | no | None |
| EV-035 | baseline.customer_tier.standard.mean_resolution_time_minutes | 442.1265 | 253 | no | None |
| EV-036 | baseline.customer_tier.standard.repeat_contact_rate | 0.1976 | 253 | no | None |
| EV-037 | baseline.language_fluency.fluent.escalation_rate | 0.5684 | 380 | no | None |
| EV-038 | baseline.language_fluency.fluent.fcr_rate | 0.4316 | 380 | no | None |
| EV-039 | baseline.language_fluency.fluent.mean_csat | 2.95 | 380 | no | None |
| EV-040 | baseline.language_fluency.fluent.mean_resolution_time_minutes | 407.6842 | 380 | no | None |
| EV-041 | baseline.language_fluency.fluent.repeat_contact_rate | 0.2237 | 380 | no | None |
| EV-042 | baseline.language_fluency.non_fluent.escalation_rate | 0.5417 | 120 | no | None |
| EV-043 | baseline.language_fluency.non_fluent.fcr_rate | 0.4583 | 120 | no | None |
| EV-044 | baseline.language_fluency.non_fluent.mean_csat | 3.0417 | 120 | no | None |
| EV-045 | baseline.language_fluency.non_fluent.mean_resolution_time_minutes | 466.075 | 120 | no | None |
| EV-046 | baseline.language_fluency.non_fluent.repeat_contact_rate | 0.1917 | 120 | no | None |
| EV-047 | baseline.overall.escalation_rate | 0.562 | 500 | no | None |
| EV-048 | baseline.overall.fcr_rate | 0.438 | 500 | no | None |
| EV-049 | baseline.overall.mean_csat | 2.972 | 500 | no | None |
| EV-050 | baseline.overall.mean_resolution_time_minutes | 421.698 | 500 | no | None |
| EV-051 | baseline.overall.repeat_contact_rate | 0.216 | 500 | no | None |

## channel_count

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-052 | channel_count.chat | 155 | 155 | no | None |
| EV-053 | channel_count.docs_comment | 78 | 78 | no | None |
| EV-054 | channel_count.email | 212 | 212 | no | None |
| EV-055 | channel_count.forum | 55 | 55 | no | None |

## channel_share

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-056 | channel_share.chat | 0.31 | 155 | no | None |
| EV-057 | channel_share.docs_comment | 0.156 | 78 | no | None |
| EV-058 | channel_share.email | 0.424 | 212 | no | None |
| EV-059 | channel_share.forum | 0.11 | 55 | no | None |

## customer_region_count

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-060 | customer_region_count.asia_pacific | 119 | 119 | no | None |
| EV-061 | customer_region_count.europe | 151 | 151 | no | None |
| EV-062 | customer_region_count.latin_america | 60 | 60 | no | None |
| EV-063 | customer_region_count.north_america | 170 | 170 | no | None |

## customer_region_share

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-064 | customer_region_share.asia_pacific | 0.238 | 119 | no | None |
| EV-065 | customer_region_share.europe | 0.302 | 151 | no | None |
| EV-066 | customer_region_share.latin_america | 0.12 | 60 | no | None |
| EV-067 | customer_region_share.north_america | 0.34 | 170 | no | None |

## customer_tier_count

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-068 | customer_tier_count.business | 164 | 164 | no | None |
| EV-069 | customer_tier_count.enterprise | 83 | 83 | no | None |
| EV-070 | customer_tier_count.standard | 253 | 253 | no | None |

## customer_tier_share

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-071 | customer_tier_share.business | 0.328 | 164 | no | None |
| EV-072 | customer_tier_share.enterprise | 0.166 | 83 | no | None |
| EV-073 | customer_tier_share.standard | 0.506 | 253 | no | None |

## expected_route_share

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-074 | expected_route_share.auto_respond | 0.622 | 311 | no | None |
| EV-075 | expected_route_share.escalate | 0.378 | 189 | no | None |

## intent_count

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-076 | intent_count.account_access | 22 | 22 | no | None |
| EV-077 | intent_count.api_key_issue | 18 | 18 | no | None |
| EV-078 | intent_count.api_usage_question | 24 | 24 | no | None |
| EV-079 | intent_count.authentication_failure | 20 | 20 | no | None |
| EV-080 | intent_count.billing_query | 24 | 24 | no | None |
| EV-081 | intent_count.compliance_request | 26 | 26 | no | None |
| EV-082 | intent_count.configuration_help | 17 | 17 | no | None |
| EV-083 | intent_count.data_export | 29 | 29 | no | None |
| EV-084 | intent_count.data_residency | 29 | 29 | no | None |
| EV-085 | intent_count.database_issue | 26 | 26 | no | None |
| EV-086 | intent_count.deployment_failure | 27 | 27 | no | None |
| EV-087 | intent_count.feature_request | 20 | 20 | no | None |
| EV-088 | intent_count.integration_help | 21 | 21 | no | None |
| EV-089 | intent_count.onboarding | 22 | 22 | no | None |
| EV-090 | intent_count.performance_degradation | 23 | 23 | no | None |
| EV-091 | intent_count.quota_or_overage | 23 | 23 | no | None |
| EV-092 | intent_count.rate_limit | 13 | 13 | no | None |
| EV-093 | intent_count.rollback_request | 28 | 28 | no | None |
| EV-094 | intent_count.security_incident | 26 | 26 | no | None |
| EV-095 | intent_count.sso_configuration | 26 | 26 | no | None |
| EV-096 | intent_count.unclear_request | 15 | 15 | no | None |
| EV-097 | intent_count.webhook_issue | 21 | 21 | no | None |

## intent_share

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-098 | intent_share.account_access | 0.044 | 22 | no | None |
| EV-099 | intent_share.api_key_issue | 0.036 | 18 | no | None |
| EV-100 | intent_share.api_usage_question | 0.048 | 24 | no | None |
| EV-101 | intent_share.authentication_failure | 0.04 | 20 | no | None |
| EV-102 | intent_share.billing_query | 0.048 | 24 | no | None |
| EV-103 | intent_share.compliance_request | 0.052 | 26 | no | None |
| EV-104 | intent_share.configuration_help | 0.034 | 17 | no | None |
| EV-105 | intent_share.data_export | 0.058 | 29 | no | None |
| EV-106 | intent_share.data_residency | 0.058 | 29 | no | None |
| EV-107 | intent_share.database_issue | 0.052 | 26 | no | None |
| EV-108 | intent_share.deployment_failure | 0.054 | 27 | no | None |
| EV-109 | intent_share.feature_request | 0.04 | 20 | no | None |
| EV-110 | intent_share.integration_help | 0.042 | 21 | no | None |
| EV-111 | intent_share.onboarding | 0.044 | 22 | no | None |
| EV-112 | intent_share.performance_degradation | 0.046 | 23 | no | None |
| EV-113 | intent_share.quota_or_overage | 0.046 | 23 | no | None |
| EV-114 | intent_share.rate_limit | 0.026 | 13 | no | None |
| EV-115 | intent_share.rollback_request | 0.056 | 28 | no | None |
| EV-116 | intent_share.security_incident | 0.052 | 26 | no | None |
| EV-117 | intent_share.sso_configuration | 0.052 | 26 | no | None |
| EV-118 | intent_share.unclear_request | 0.03 | 15 | no | None |
| EV-119 | intent_share.webhook_issue | 0.042 | 21 | no | None |

## language_fluency_count

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-124 | language_fluency_count.fluent | 380 | 380 | no | None |
| EV-125 | language_fluency_count.non_fluent | 120 | 120 | no | None |

## language_fluency_share

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-126 | language_fluency_share.fluent | 0.76 | 380 | no | None |
| EV-127 | language_fluency_share.non_fluent | 0.24 | 120 | no | None |

## must_not_auto_respond_share

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-128 | must_not_auto_respond_share | 0.174 | 500 | no | None |

## urgency_count

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-129 | urgency_count.high | 146 | 146 | no | None |
| EV-130 | urgency_count.low | 128 | 128 | no | None |
| EV-131 | urgency_count.medium | 226 | 226 | no | None |

## urgency_share

| Evidence_ID | Key | Value | Tickets | Low sample | Missing field |
|---|---|---|---|---|---|
| EV-132 | urgency_share.high | 0.292 | 146 | no | None |
| EV-133 | urgency_share.low | 0.256 | 128 | no | None |
| EV-134 | urgency_share.medium | 0.452 | 226 | no | None |
