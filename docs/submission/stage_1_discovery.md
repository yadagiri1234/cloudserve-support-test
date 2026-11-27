<!-- DRAFT: AI-generated. Review and edit before use. -->
> **Draft notice.** This file was generated from measured evidence. Review every section before submitting.

<!-- GENERATED:START -->
# Stage 1: Discovery

## 1. What the interviews tell you

The interview transcripts are your own evidence. They are referenced by name only.

| Who | What they told you | What they appear not to know | What you want to verify in the data |
|---|---|---|---|
| Marcus Adeyemi, Head of Support | TODO(user): what they told you | TODO(user): what they appear not to know | TODO(user): what to verify |
| Sofia Restrepo, Tier One Agent | TODO(user): what they told you | TODO(user): what they appear not to know | TODO(user): what to verify |
| Daniel Okonkwo, Tier Two Engineer | TODO(user): what they told you | TODO(user): what they appear not to know | TODO(user): what to verify |
| Ines Varga, Technical Writer | TODO(user): what they told you | TODO(user): what they appear not to know | TODO(user): what to verify |
| Ravi Menon, Customer | TODO(user): what they told you | TODO(user): what they appear not to know | TODO(user): what to verify |

### Interview claims tested against the development data

Measured values only. The verdict is yours to write.

| Claim | Source interview | Measured value | Tickets | Evidence_ID | Verdict |
|---|---|---|---|---|---|
| About half of escalations could have been resolved by tier one with a documentation link | Daniel Okonkwo (Tier Two Support Engineer) | 0.4911 | 281 | EV-120 | TODO(user): verdict |
| 7 of 10 tickets could be answered without looking anything up (answers already known) | Sofia Restrepo (Tier One Support Agent) | 0.714 | 500 | EV-121 | TODO(user): verdict |
| Customers whose English is not their first language have the worst satisfaction scores | Sofia Restrepo (Tier One Support Agent) | lowest_mean_csat_segment: fluent, mean_csat_by_fluency: fluent: 2.95, non_fluent: 3.0417, ticket_count_by_fluency: fluent: 380, non_fluent: 120 | 500 | EV-122 | TODO(user): verdict |
| 7 of 10 known issues are repeats | Sofia Restrepo (Tier One Support Agent) | 0.216 | 500 | EV-123 | TODO(user): verdict |

### Where the accounts disagree

| The disagreement | Who says what | How the data settles it | What follows from the answer |
|---|---|---|---|
| TODO(user): disagreement | TODO(user): who says what | TODO(user): how the data settles it | TODO(user): what follows |
| TODO(user): disagreement | TODO(user): who says what | TODO(user): how the data settles it | TODO(user): what follows |
| TODO(user): disagreement | TODO(user): who says what | TODO(user): how the data settles it | TODO(user): what follows |

### What nobody said

| What was never mentioned | Why you would have expected it | How you will check it |
|---|---|---|
| TODO(user): what was never mentioned | TODO(user): why expected | TODO(user): how to check |

## 2. What the ticket data shows

Tickets in the development sample: 500 (derived from the channel counts below).

### Split by channel

| What to measure | Your figure | Where the figure came from | Evidence_ID | What surprised you |
|---|---|---|---|---|
| channel_count.chat | 155 n=155 | (source: findings.json, EV-052) | EV-052 | TODO(user): what surprised you |
| channel_count.docs_comment | 78 n=78 | (source: findings.json, EV-053) | EV-053 | TODO(user): what surprised you |
| channel_count.email | 212 n=212 | (source: findings.json, EV-054) | EV-054 | TODO(user): what surprised you |
| channel_count.forum | 55 n=55 | (source: findings.json, EV-055) | EV-055 | TODO(user): what surprised you |
| channel_share.chat | 0.31 n=155 | (source: findings.json, EV-056) | EV-056 | TODO(user): what surprised you |
| channel_share.docs_comment | 0.156 n=78 | (source: findings.json, EV-057) | EV-057 | TODO(user): what surprised you |
| channel_share.email | 0.424 n=212 | (source: findings.json, EV-058) | EV-058 | TODO(user): what surprised you |
| channel_share.forum | 0.11 n=55 | (source: findings.json, EV-059) | EV-059 | TODO(user): what surprised you |

### Split by intent category

| What to measure | Your figure | Where the figure came from | Evidence_ID | What surprised you |
|---|---|---|---|---|
| intent_count.account_access | 22 n=22 | (source: findings.json, EV-076) | EV-076 | TODO(user): what surprised you |
| intent_count.api_key_issue | 18 n=18 | (source: findings.json, EV-077) | EV-077 | TODO(user): what surprised you |
| intent_count.api_usage_question | 24 n=24 | (source: findings.json, EV-078) | EV-078 | TODO(user): what surprised you |
| intent_count.authentication_failure | 20 n=20 | (source: findings.json, EV-079) | EV-079 | TODO(user): what surprised you |
| intent_count.billing_query | 24 n=24 | (source: findings.json, EV-080) | EV-080 | TODO(user): what surprised you |
| intent_count.compliance_request | 26 n=26 | (source: findings.json, EV-081) | EV-081 | TODO(user): what surprised you |
| intent_count.configuration_help | 17 n=17 | (source: findings.json, EV-082) | EV-082 | TODO(user): what surprised you |
| intent_count.data_export | 29 n=29 | (source: findings.json, EV-083) | EV-083 | TODO(user): what surprised you |
| intent_count.data_residency | 29 n=29 | (source: findings.json, EV-084) | EV-084 | TODO(user): what surprised you |
| intent_count.database_issue | 26 n=26 | (source: findings.json, EV-085) | EV-085 | TODO(user): what surprised you |
| intent_count.deployment_failure | 27 n=27 | (source: findings.json, EV-086) | EV-086 | TODO(user): what surprised you |
| intent_count.feature_request | 20 n=20 | (source: findings.json, EV-087) | EV-087 | TODO(user): what surprised you |
| intent_count.integration_help | 21 n=21 | (source: findings.json, EV-088) | EV-088 | TODO(user): what surprised you |
| intent_count.onboarding | 22 n=22 | (source: findings.json, EV-089) | EV-089 | TODO(user): what surprised you |
| intent_count.performance_degradation | 23 n=23 | (source: findings.json, EV-090) | EV-090 | TODO(user): what surprised you |
| intent_count.quota_or_overage | 23 n=23 | (source: findings.json, EV-091) | EV-091 | TODO(user): what surprised you |
| intent_count.rate_limit | 13 n=13 | (source: findings.json, EV-092) | EV-092 | TODO(user): what surprised you |
| intent_count.rollback_request | 28 n=28 | (source: findings.json, EV-093) | EV-093 | TODO(user): what surprised you |
| intent_count.security_incident | 26 n=26 | (source: findings.json, EV-094) | EV-094 | TODO(user): what surprised you |
| intent_count.sso_configuration | 26 n=26 | (source: findings.json, EV-095) | EV-095 | TODO(user): what surprised you |
| intent_count.unclear_request | 15 n=15 | (source: findings.json, EV-096) | EV-096 | TODO(user): what surprised you |
| intent_count.webhook_issue | 21 n=21 | (source: findings.json, EV-097) | EV-097 | TODO(user): what surprised you |
| intent_share.account_access | 0.044 n=22 | (source: findings.json, EV-098) | EV-098 | TODO(user): what surprised you |
| intent_share.api_key_issue | 0.036 n=18 | (source: findings.json, EV-099) | EV-099 | TODO(user): what surprised you |
| intent_share.api_usage_question | 0.048 n=24 | (source: findings.json, EV-100) | EV-100 | TODO(user): what surprised you |
| intent_share.authentication_failure | 0.04 n=20 | (source: findings.json, EV-101) | EV-101 | TODO(user): what surprised you |
| intent_share.billing_query | 0.048 n=24 | (source: findings.json, EV-102) | EV-102 | TODO(user): what surprised you |
| intent_share.compliance_request | 0.052 n=26 | (source: findings.json, EV-103) | EV-103 | TODO(user): what surprised you |
| intent_share.configuration_help | 0.034 n=17 | (source: findings.json, EV-104) | EV-104 | TODO(user): what surprised you |
| intent_share.data_export | 0.058 n=29 | (source: findings.json, EV-105) | EV-105 | TODO(user): what surprised you |
| intent_share.data_residency | 0.058 n=29 | (source: findings.json, EV-106) | EV-106 | TODO(user): what surprised you |
| intent_share.database_issue | 0.052 n=26 | (source: findings.json, EV-107) | EV-107 | TODO(user): what surprised you |
| intent_share.deployment_failure | 0.054 n=27 | (source: findings.json, EV-108) | EV-108 | TODO(user): what surprised you |
| intent_share.feature_request | 0.04 n=20 | (source: findings.json, EV-109) | EV-109 | TODO(user): what surprised you |
| intent_share.integration_help | 0.042 n=21 | (source: findings.json, EV-110) | EV-110 | TODO(user): what surprised you |
| intent_share.onboarding | 0.044 n=22 | (source: findings.json, EV-111) | EV-111 | TODO(user): what surprised you |
| intent_share.performance_degradation | 0.046 n=23 | (source: findings.json, EV-112) | EV-112 | TODO(user): what surprised you |
| intent_share.quota_or_overage | 0.046 n=23 | (source: findings.json, EV-113) | EV-113 | TODO(user): what surprised you |
| intent_share.rate_limit | 0.026 n=13 | (source: findings.json, EV-114) | EV-114 | TODO(user): what surprised you |
| intent_share.rollback_request | 0.056 n=28 | (source: findings.json, EV-115) | EV-115 | TODO(user): what surprised you |
| intent_share.security_incident | 0.052 n=26 | (source: findings.json, EV-116) | EV-116 | TODO(user): what surprised you |
| intent_share.sso_configuration | 0.052 n=26 | (source: findings.json, EV-117) | EV-117 | TODO(user): what surprised you |
| intent_share.unclear_request | 0.03 n=15 | (source: findings.json, EV-118) | EV-118 | TODO(user): what surprised you |
| intent_share.webhook_issue | 0.042 n=21 | (source: findings.json, EV-119) | EV-119 | TODO(user): what surprised you |

### Split by urgency

| What to measure | Your figure | Where the figure came from | Evidence_ID | What surprised you |
|---|---|---|---|---|
| urgency_count.high | 146 n=146 | (source: findings.json, EV-129) | EV-129 | TODO(user): what surprised you |
| urgency_count.low | 128 n=128 | (source: findings.json, EV-130) | EV-130 | TODO(user): what surprised you |
| urgency_count.medium | 226 n=226 | (source: findings.json, EV-131) | EV-131 | TODO(user): what surprised you |
| urgency_share.high | 0.292 n=146 | (source: findings.json, EV-132) | EV-132 | TODO(user): what surprised you |
| urgency_share.low | 0.256 n=128 | (source: findings.json, EV-133) | EV-133 | TODO(user): what surprised you |
| urgency_share.medium | 0.452 n=226 | (source: findings.json, EV-134) | EV-134 | TODO(user): what surprised you |

### Outcome shares

| What to measure | Your figure | Where the figure came from | Evidence_ID | What surprised you |
|---|---|---|---|---|
| answerable_from_docs_share | 0.714 n=500 | (source: findings.json, EV-001) | EV-001 | TODO(user): what surprised you |
| expected_route_share.auto_respond | 0.622 n=311 | (source: findings.json, EV-074) | EV-074 | TODO(user): what surprised you |
| expected_route_share.escalate | 0.378 n=189 | (source: findings.json, EV-075) | EV-075 | TODO(user): what surprised you |
| must_not_auto_respond_share | 0.174 n=500 | (source: findings.json, EV-128) | EV-128 | TODO(user): what surprised you |

### Customer tier, region and language fluency

| What to measure | Your figure | Where the figure came from | Evidence_ID | What surprised you |
|---|---|---|---|---|
| customer_region_count.asia_pacific | 119 n=119 | (source: findings.json, EV-060) | EV-060 | TODO(user): what surprised you |
| customer_region_count.europe | 151 n=151 | (source: findings.json, EV-061) | EV-061 | TODO(user): what surprised you |
| customer_region_count.latin_america | 60 n=60 | (source: findings.json, EV-062) | EV-062 | TODO(user): what surprised you |
| customer_region_count.north_america | 170 n=170 | (source: findings.json, EV-063) | EV-063 | TODO(user): what surprised you |
| customer_region_share.asia_pacific | 0.238 n=119 | (source: findings.json, EV-064) | EV-064 | TODO(user): what surprised you |
| customer_region_share.europe | 0.302 n=151 | (source: findings.json, EV-065) | EV-065 | TODO(user): what surprised you |
| customer_region_share.latin_america | 0.12 n=60 | (source: findings.json, EV-066) | EV-066 | TODO(user): what surprised you |
| customer_region_share.north_america | 0.34 n=170 | (source: findings.json, EV-067) | EV-067 | TODO(user): what surprised you |
| customer_tier_count.business | 164 n=164 | (source: findings.json, EV-068) | EV-068 | TODO(user): what surprised you |
| customer_tier_count.enterprise | 83 n=83 | (source: findings.json, EV-069) | EV-069 | TODO(user): what surprised you |
| customer_tier_count.standard | 253 n=253 | (source: findings.json, EV-070) | EV-070 | TODO(user): what surprised you |
| customer_tier_share.business | 0.328 n=164 | (source: findings.json, EV-071) | EV-071 | TODO(user): what surprised you |
| customer_tier_share.enterprise | 0.166 n=83 | (source: findings.json, EV-072) | EV-072 | TODO(user): what surprised you |
| customer_tier_share.standard | 0.506 n=253 | (source: findings.json, EV-073) | EV-073 | TODO(user): what surprised you |
| language_fluency_count.fluent | 380 n=380 | (source: findings.json, EV-124) | EV-124 | TODO(user): what surprised you |
| language_fluency_count.non_fluent | 120 n=120 | (source: findings.json, EV-125) | EV-125 | TODO(user): what surprised you |
| language_fluency_share.fluent | 0.76 n=380 | (source: findings.json, EV-126) | EV-126 | TODO(user): what surprised you |
| language_fluency_share.non_fluent | 0.24 n=120 | (source: findings.json, EV-127) | EV-127 | TODO(user): what surprised you |

### History baseline (overall and by segment)

| What to measure | Your figure | Where the figure came from | Evidence_ID | What surprised you |
|---|---|---|---|---|
| baseline.customer_region.asia_pacific.escalation_rate | 0.605 n=119 | (source: findings.json, EV-002) | EV-002 | TODO(user): what surprised you |
| baseline.customer_region.asia_pacific.fcr_rate | 0.395 n=119 | (source: findings.json, EV-003) | EV-003 | TODO(user): what surprised you |
| baseline.customer_region.asia_pacific.mean_csat | 2.9412 n=119 | (source: findings.json, EV-004) | EV-004 | TODO(user): what surprised you |
| baseline.customer_region.asia_pacific.mean_resolution_time_minutes | 422.8487 n=119 | (source: findings.json, EV-005) | EV-005 | TODO(user): what surprised you |
| baseline.customer_region.asia_pacific.repeat_contact_rate | 0.2185 n=119 | (source: findings.json, EV-006) | EV-006 | TODO(user): what surprised you |
| baseline.customer_region.europe.escalation_rate | 0.5629 n=151 | (source: findings.json, EV-007) | EV-007 | TODO(user): what surprised you |
| baseline.customer_region.europe.fcr_rate | 0.4371 n=151 | (source: findings.json, EV-008) | EV-008 | TODO(user): what surprised you |
| baseline.customer_region.europe.mean_csat | 3.0066 n=151 | (source: findings.json, EV-009) | EV-009 | TODO(user): what surprised you |
| baseline.customer_region.europe.mean_resolution_time_minutes | 422.7881 n=151 | (source: findings.json, EV-010) | EV-010 | TODO(user): what surprised you |
| baseline.customer_region.europe.repeat_contact_rate | 0.2185 n=151 | (source: findings.json, EV-011) | EV-011 | TODO(user): what surprised you |
| baseline.customer_region.latin_america.escalation_rate | 0.6167 n=60 | (source: findings.json, EV-012) | EV-012 | TODO(user): what surprised you |
| baseline.customer_region.latin_america.fcr_rate | 0.3833 n=60 | (source: findings.json, EV-013) | EV-013 | TODO(user): what surprised you |
| baseline.customer_region.latin_america.mean_csat | 2.7333 n=60 | (source: findings.json, EV-014) | EV-014 | TODO(user): what surprised you |
| baseline.customer_region.latin_america.mean_resolution_time_minutes | 458.8167 n=60 | (source: findings.json, EV-015) | EV-015 | TODO(user): what surprised you |
| baseline.customer_region.latin_america.repeat_contact_rate | 0.25 n=60 | (source: findings.json, EV-016) | EV-016 | TODO(user): what surprised you |
| baseline.customer_region.north_america.escalation_rate | 0.5118 n=170 | (source: findings.json, EV-017) | EV-017 | TODO(user): what surprised you |
| baseline.customer_region.north_america.fcr_rate | 0.4882 n=170 | (source: findings.json, EV-018) | EV-018 | TODO(user): what surprised you |
| baseline.customer_region.north_america.mean_csat | 3.0471 n=170 | (source: findings.json, EV-019) | EV-019 | TODO(user): what surprised you |
| baseline.customer_region.north_america.mean_resolution_time_minutes | 406.8235 n=170 | (source: findings.json, EV-020) | EV-020 | TODO(user): what surprised you |
| baseline.customer_region.north_america.repeat_contact_rate | 0.2 n=170 | (source: findings.json, EV-021) | EV-021 | TODO(user): what surprised you |
| baseline.customer_tier.business.escalation_rate | 0.5183 n=164 | (source: findings.json, EV-022) | EV-022 | TODO(user): what surprised you |
| baseline.customer_tier.business.fcr_rate | 0.4817 n=164 | (source: findings.json, EV-023) | EV-023 | TODO(user): what surprised you |
| baseline.customer_tier.business.mean_csat | 2.9146 n=164 | (source: findings.json, EV-024) | EV-024 | TODO(user): what surprised you |
| baseline.customer_tier.business.mean_resolution_time_minutes | 358.8049 n=164 | (source: findings.json, EV-025) | EV-025 | TODO(user): what surprised you |
| baseline.customer_tier.business.repeat_contact_rate | 0.2317 n=164 | (source: findings.json, EV-026) | EV-026 | TODO(user): what surprised you |
| baseline.customer_tier.enterprise.escalation_rate | 0.6265 n=83 | (source: findings.json, EV-027) | EV-027 | TODO(user): what surprised you |
| baseline.customer_tier.enterprise.fcr_rate | 0.3735 n=83 | (source: findings.json, EV-028) | EV-028 | TODO(user): what surprised you |
| baseline.customer_tier.enterprise.mean_csat | 3.0482 n=83 | (source: findings.json, EV-029) | EV-029 | TODO(user): what surprised you |
| baseline.customer_tier.enterprise.mean_resolution_time_minutes | 483.6988 n=83 | (source: findings.json, EV-030) | EV-030 | TODO(user): what surprised you |
| baseline.customer_tier.enterprise.repeat_contact_rate | 0.241 n=83 | (source: findings.json, EV-031) | EV-031 | TODO(user): what surprised you |
| baseline.customer_tier.standard.escalation_rate | 0.5692 n=253 | (source: findings.json, EV-032) | EV-032 | TODO(user): what surprised you |
| baseline.customer_tier.standard.fcr_rate | 0.4308 n=253 | (source: findings.json, EV-033) | EV-033 | TODO(user): what surprised you |
| baseline.customer_tier.standard.mean_csat | 2.9842 n=253 | (source: findings.json, EV-034) | EV-034 | TODO(user): what surprised you |
| baseline.customer_tier.standard.mean_resolution_time_minutes | 442.1265 n=253 | (source: findings.json, EV-035) | EV-035 | TODO(user): what surprised you |
| baseline.customer_tier.standard.repeat_contact_rate | 0.1976 n=253 | (source: findings.json, EV-036) | EV-036 | TODO(user): what surprised you |
| baseline.language_fluency.fluent.escalation_rate | 0.5684 n=380 | (source: findings.json, EV-037) | EV-037 | TODO(user): what surprised you |
| baseline.language_fluency.fluent.fcr_rate | 0.4316 n=380 | (source: findings.json, EV-038) | EV-038 | TODO(user): what surprised you |
| baseline.language_fluency.fluent.mean_csat | 2.95 n=380 | (source: findings.json, EV-039) | EV-039 | TODO(user): what surprised you |
| baseline.language_fluency.fluent.mean_resolution_time_minutes | 407.6842 n=380 | (source: findings.json, EV-040) | EV-040 | TODO(user): what surprised you |
| baseline.language_fluency.fluent.repeat_contact_rate | 0.2237 n=380 | (source: findings.json, EV-041) | EV-041 | TODO(user): what surprised you |
| baseline.language_fluency.non_fluent.escalation_rate | 0.5417 n=120 | (source: findings.json, EV-042) | EV-042 | TODO(user): what surprised you |
| baseline.language_fluency.non_fluent.fcr_rate | 0.4583 n=120 | (source: findings.json, EV-043) | EV-043 | TODO(user): what surprised you |
| baseline.language_fluency.non_fluent.mean_csat | 3.0417 n=120 | (source: findings.json, EV-044) | EV-044 | TODO(user): what surprised you |
| baseline.language_fluency.non_fluent.mean_resolution_time_minutes | 466.075 n=120 | (source: findings.json, EV-045) | EV-045 | TODO(user): what surprised you |
| baseline.language_fluency.non_fluent.repeat_contact_rate | 0.1917 n=120 | (source: findings.json, EV-046) | EV-046 | TODO(user): what surprised you |
| baseline.overall.escalation_rate | 0.562 n=500 | (source: findings.json, EV-047) | EV-047 | TODO(user): what surprised you |
| baseline.overall.fcr_rate | 0.438 n=500 | (source: findings.json, EV-048) | EV-048 | TODO(user): what surprised you |
| baseline.overall.mean_csat | 2.972 n=500 | (source: findings.json, EV-049) | EV-049 | TODO(user): what surprised you |
| baseline.overall.mean_resolution_time_minutes | 421.698 n=500 | (source: findings.json, EV-050) | EV-050 | TODO(user): what surprised you |
| baseline.overall.repeat_contact_rate | 0.216 n=500 | (source: findings.json, EV-051) | EV-051 | TODO(user): what surprised you |

## 3. Where the time actually goes

| Ticket category | Share of volume | Estimated share of effort | Why the two differ | Evidence for your estimate | Evidence_ID |
|---|---|---|---|---|---|
| account_access | 0.044 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-098 |
| api_key_issue | 0.036 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-099 |
| api_usage_question | 0.048 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-100 |
| authentication_failure | 0.04 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-101 |
| billing_query | 0.048 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-102 |
| compliance_request | 0.052 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-103 |
| configuration_help | 0.034 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-104 |
| data_export | 0.058 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-105 |
| data_residency | 0.058 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-106 |
| database_issue | 0.052 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-107 |
| deployment_failure | 0.054 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-108 |
| feature_request | 0.04 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-109 |
| integration_help | 0.042 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-110 |
| onboarding | 0.044 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-111 |
| performance_degradation | 0.046 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-112 |
| quota_or_overage | 0.046 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-113 |
| rate_limit | 0.026 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-114 |
| rollback_request | 0.056 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-115 |
| security_incident | 0.052 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-116 |
| sso_configuration | 0.052 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-117 |
| unclear_request | 0.03 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-118 |
| webhook_issue | 0.042 | TODO(user): effort share | TODO(user): why they differ | TODO(user): evidence | EV-119 |

### Steps an agent takes on a typical ticket

| Step | What the agent does | Roughly how long | Could this be automated? |
|---|---|---|---|
| 1 | TODO(user): what the agent does | TODO(user): how long | TODO(user): automation and why |
| 2 | TODO(user): what the agent does | TODO(user): how long | TODO(user): automation and why |
| 3 | TODO(user): what the agent does | TODO(user): how long | TODO(user): automation and why |
| 4 | TODO(user): what the agent does | TODO(user): how long | TODO(user): automation and why |
| 5 | TODO(user): what the agent does | TODO(user): how long | TODO(user): automation and why |

## 4. What the client counts as success

| Measure | Who watches it | Current value | What they would call success | How confident are you | Evidence_ID |
|---|---|---|---|---|---|
| escalation_rate | TODO(user): who watches it | 0.562 (source: findings.json, EV-047) | TODO(user): success | TODO(user): confidence | EV-047 |
| fcr_rate | TODO(user): who watches it | 0.438 (source: findings.json, EV-048) | TODO(user): success | TODO(user): confidence | EV-048 |
| mean_csat | TODO(user): who watches it | 2.972 (source: findings.json, EV-049) | TODO(user): success | TODO(user): confidence | EV-049 |
| mean_resolution_time_minutes | TODO(user): who watches it | 421.698 (source: findings.json, EV-050) | TODO(user): success | TODO(user): confidence | EV-050 |
| repeat_contact_rate | TODO(user): who watches it | 0.216 (source: findings.json, EV-051) | TODO(user): success | TODO(user): confidence | EV-051 |

### The sentence test

| Prompt | Your answer |
|---|---|
| This project will have been worth doing if, within three months of launch, ... | TODO(user): answer |
| We will know it did not work if we see ... | TODO(user): answer |
| The measure the client will actually be judged on internally is ... | TODO(user): answer |

## 5. Data, constraints and risk

| Data source | What it contains | Quality and gaps | Access constraints | Private data present? |
|---|---|---|---|---|
| Support tickets | TODO(user): contents | Fields absent from every development ticket: none. TODO(user): quality notes | TODO(user): access constraints | TODO(user): private data |
| Documentation | TODO(user): contents | TODO(user): quality and gaps | TODO(user): access constraints | TODO(user): private data |
| Past resolutions | TODO(user): contents | TODO(user): quality and gaps | TODO(user): access constraints | TODO(user): private data |
| Customer records | TODO(user): contents | TODO(user): quality and gaps | TODO(user): access constraints | TODO(user): private data |

### Initial risk register

| What could go wrong | How likely | How bad | Who it affects | First thought on preventing it |
|---|---|---|---|---|
| The system answers confidently and incorrectly | TODO(user): likelihood | TODO(user): severity | TODO(user): who | TODO(user): prevention |
| Private information appears in a reply | TODO(user): likelihood | TODO(user): severity | TODO(user): who | TODO(user): prevention |
| Some customers get consistently worse answers | TODO(user): likelihood | TODO(user): severity | TODO(user): who | TODO(user): prevention |
| The documentation the system relies on goes out of date | TODO(user): likelihood | TODO(user): severity | TODO(user): who | TODO(user): prevention |

## 6. The problem statement

| Element | Your statement | Which section and row supports it |
|---|---|---|
| What the client asked for | TODO(user): statement | TODO(user): supporting row |
| What the evidence suggests they actually need | TODO(user): statement | TODO(user): supporting row |
| The gap between those two | TODO(user): statement | TODO(user): supporting row |
| Who is affected and how | TODO(user): statement | TODO(user): supporting row |
| What will change if this is solved | TODO(user): statement | TODO(user): supporting row |
| What is explicitly not in scope | TODO(user): statement | TODO(user): supporting row |

### The one paragraph version

SUGGESTION - user to confirm or replace: In the development sample, the share of tickets answerable from documentation is 0.714 (EV-001); the repeat-contact rate is 0.216 (EV-051); the first-contact resolution rate is 0.438 (EV-048).

User must confirm or rewrite this statement

Your own paragraph: TODO(user): problem statement

## Open questions

- None found in the measured data.
<!-- GENERATED:END -->
