<!-- DRAFT: AI-generated. Review and edit before use. -->
> **Draft notice.** This file was generated from measured evidence. Review every section before submitting.

<!-- GENERATED:START -->
# Incident Procedure

Each step names the artefact or command of the system that supports it. Roles and durations are yours to enter.

| Step | What to do (artefact or command) | Who does it | How long it should take |
|---|---|---|---|
| 1. Detect | Watch `GET /metrics` (`kill_switch_active`, `guardrail_blocks_total`, `pii_detections_total`, `provider_failures_total`, `offline_mode_active`, `ticket_processing_seconds`) and `GET /health`. Requirement 14. | TODO(user): who does it | TODO(user): how long it should take |
| 2. Activate the Kill_Switch | Send `POST /admin/kill-switch` with the `ADMIN_TOKEN` header and body `{"active": true}`, or create the flag file at `KILL_SWITCH_PATH` (`storage/kill_switch.flag` by default). Every ticket then escalates. Requirement 12.1, 12.2. | TODO(user): who does it | TODO(user): how long it should take |
| 3. Contain | Confirm `kill_switch_active` is 1 on `GET /metrics`. Tickets are still ingested, classified and logged. Read the activation entry (timestamp, actor) in `KILL_SWITCH_AUDIT_PATH` (`storage/kill_switch_audit.log`). Requirement 12.3, 12.4, 12.7, 12.8. | TODO(user): who does it | TODO(user): how long it should take |
| 4. Review Decision_Records | Query the `decisions` table of the Decision_Log at `DECISIONS_DB_PATH` (`storage/decisions.db`) by `ticket_id` and `action_taken`, using `guardrail_results`, `prompt_version` and `reason` to reconstruct each automated decision. Requirement 8. | TODO(user): who does it | TODO(user): how long it should take |
| 5. Customer remediation | List the tickets whose `action_taken` was `auto_respond` while the fault was present, using the Decision_Log. Hand each one to a human agent through the escalation record from `build_escalation_record` in `src/route.py`. | TODO(user): who does it | TODO(user): how long it should take |
| 6. Recovery | Clear the flag file or send `POST /admin/kill-switch` with `{"active": false}`. Check `kill_switch_active` is 0 on `GET /metrics`, then run `python -m evaluation.harness --input data/validation_tickets.json --output <dir>` and compare the Metrics_Report with the previous one. | TODO(user): who does it | TODO(user): how long it should take |
<!-- GENERATED:END -->
