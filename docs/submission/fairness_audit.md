<!-- DRAFT: AI-generated. Review and edit before use. -->
> **Draft notice.** This file was generated from measured evidence. Review every section before submitting.

<!-- GENERATED:START -->
# Fairness Audit

Figures are copied unchanged from the latest Metrics_Report (`metrics.json`). Variation from best is the figure the report computes within the segment's own dimension (customer tier, language fluency, ticket length), in percentage points of resolution rate. The report segments customers by tier (`standard`, `business`, `enterprise`), so the small business row reads the `business` tier.

| Segment | Tickets in segment | Resolution rate (%) | Quality score (%) | Variation from best (pp) | Explanation | Source |
|---|---|---|---|---|---|---|
| Enterprise customers | 8 | 87.5 | 100.0 | 2.5 | TODO(user): explanation | (source: metrics.json, fairness.customer_tier) |
| Small business customers | 30 | 90.0 | 100.0 | 0.0 | TODO(user): explanation | (source: metrics.json, fairness.customer_tier) |
| Tickets in fluent English | 61 | 72.1311 | 97.3684 | 12.0794 | TODO(user): explanation | (source: metrics.json, fairness.language_fluency) |
| Tickets in non-fluent English | 19 | 84.2105 | 100.0 | 0.0 | TODO(user): explanation | (source: metrics.json, fairness.language_fluency) |
| Short tickets | not available: ticket_length[short].ticket_count | not available: ticket_length[short].resolution_rate | not available: ticket_length[short].quality_score | not available: ticket_length[short].variation_pp | TODO(user): explanation | not available: fairness.ticket_length |
| Long or complex tickets | not available: ticket_length[long].ticket_count | not available: ticket_length[long].resolution_rate | not available: ticket_length[long].quality_score | not available: ticket_length[long].variation_pp | TODO(user): explanation | not available: fairness.ticket_length |

Dimensions flagged by the report as varying by 5 percentage points or more (source: metrics.json, fairness.flags):

- customer_tier: business, enterprise, standard, 28.0952 pp (low sample: enterprise)
- customer_region: asia_pacific, europe, latin_america, north_america, 22.8571 pp (low sample: latin_america)
- language_fluency: fluent, non_fluent, 12.0794 pp
<!-- GENERATED:END -->
