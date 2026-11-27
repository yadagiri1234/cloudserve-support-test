<!-- DRAFT: AI-generated. Review and edit before use. -->
> **Draft notice.** This file was generated from measured evidence. Review every section before submitting.

<!-- GENERATED:START -->
# Kill Switch Answers

The five Governance Framework questions, answered from Requirement 12 and the kill switch code.

| Question | Answer |
|---|---|
| What is the mechanism? | A file flag at `KILL_SWITCH_PATH` (`src/config.py`) or `POST /admin/kill-switch` in `src/api.py`. While either is active `route()` escalates every ticket with the reason that the Kill_Switch is active. Requirement 12.1, 12.2. The state is `kill_switch_active` on `GET /metrics` (Requirement 12.8). |
| Who is authorised to use it? | Anyone who can create or delete the flag file on the host, or who holds the `ADMIN_TOKEN` header value. A request without a valid token receives HTTP 401 and changes nothing. Requirement 12.6. Every change is audited with timestamp and actor. Requirement 12.7. Named people: TODO(user): authorised users |
| How long until it takes effect? | The next ticket processed, within 5 seconds, with no restart. `is_active()` in `src/kill_switch.py` re-reads the file flag with a `stat` call on every check. Requirement 12.3. Test that verifies the 5-second propagation: the kill-switch property test of design.md Property 32 (task 7.15), which exercises Requirement 12.2, 12.4 and 12.5. |
| What happens to tickets in flight? | The Kill_Switch is re-checked before the answer is released. A ticket in flight when it is activated is escalated. Requirement 12.5. Ingest, classification and logging continue. Requirement 12.4. |
| How is it tested? | Property 32 (design.md) covers activation, in-flight tickets and logging. Property 33 covers invalid tokens (Requirement 12.6) and Property 34 covers audit entries (Requirement 12.7). Method details: TODO(user): how you tested it |
<!-- GENERATED:END -->
