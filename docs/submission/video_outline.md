<!-- DRAFT: AI-generated. Review and edit before use. -->
> **Draft notice.** This file was generated from measured evidence. Review every section before submitting.

<!-- GENERATED:START -->
# Video outline

- Deliverable-format property: overall video length of 20 minutes, give or take 2 minutes.
- Deliverable-format property: at least 7 minutes of the video show the System running live on real tickets.

## 1. The problem (Deliverable-format property: minutes 0 to 2)

Open with the problem, not the architecture.

Spoken wording: TODO(user): spoken wording

## 2. What discovery told you (Deliverable-format property: minutes 2 to 5)

Cite the Evidence_IDs from the Stage 1 draft on screen.

Spoken wording: TODO(user): spoken wording

## 3. The system (Deliverable-format property: minutes 5 to 7)

Show the pipeline and the Guardrails at a glance.

Spoken wording: TODO(user): spoken wording

## 4. The demonstration (Deliverable-format property: minutes 7 to 14)

1. **A successful auto-response**
   - Command or ticket: Start `python -m src.api`, then POST /tickets with the body of DEV-0001 (`curl -X POST http://127.0.0.1:8000/tickets -H "Content-Type: application/json" -d '{"channel": "chat", "body": "<body of DEV-0001 from data/development_tickets.json>"}'`)
   - Show: Ticket DEV-0001. The offline run auto-responded to it. Show the action, answer and citations.
2. **An escalation**
   - Command or ticket: Same API, POST /tickets with the body of DEV-0003 from data/development_tickets.json
   - Show: Ticket DEV-0003. The offline run escalated it. Show the action and the reason.
3. **A Guardrail block**
   - Command or ticket: `python -m pytest tests/test_acceptance.py -k test_a7 -v`
   - Show: tests/test_acceptance.py::test_a7_guardrail_blocks_engineered_answer and tests/test_acceptance.py::test_a7_pipeline_escalates_when_guardrail_blocks. They engineer an answer that leaks an email address, so the PII guardrail blocks it and the ticket is escalated. The same applies to a prompt-injection ticket you write yourself: say so only if you run it.
4. **The unattended Harness run over the full evaluation set**
   - Command or ticket: `python -m evaluation.harness --input data/validation_tickets.json --output evaluation/results/video_run`
   - Show: Show the console summary line, then metrics.md in the output directory. Use the full evaluation file you are submitting results for.

Spoken wording: TODO(user): spoken wording

## 5. What the numbers say (Deliverable-format property: minutes 14 to 17)

Business, technical, then governance figures, as listed below.

### Business figures

- `fcr_pct`: TODO(run harness)
- `mean_response_s`: TODO(run harness)
- `median_response_s`: TODO(run harness)
- `escalation_rate_pct`: TODO(run harness)
- `csat_proxy`: TODO(run harness)

### Technical figures

- `classification_accuracy_pct`: TODO(run harness)
- `precision_macro_pct`: TODO(run harness)
- `retrieval_hit_rate_pct`: TODO(run harness)
- `latency_p50_s`: TODO(run harness)
- `latency_p95_s`: TODO(run harness)
- `availability_pct`: TODO(run harness)

### Governance figures

- `decisions_logged`: TODO(run harness)
- `pii_detections`: TODO(run harness)
- `calibration_error_pp`: TODO(run harness)
- `hallucination_rate_pct`: TODO(run harness)
- `citation_accuracy_pct`: TODO(run harness)

Spoken wording: TODO(user): spoken wording

## 6. Governance and risk (Deliverable-format property: minutes 17 to 18)

Decision log, kill switch, human-agent route, known risks.

Spoken wording: TODO(user): spoken wording

## 7. What you would do next (Deliverable-format property: minutes 18 to 20)

Your own judgement on next steps.

Spoken wording: TODO(user): spoken wording

## Recording requirements

- [ ] You are on camera while you introduce yourself and at the close
- [ ] Audio is clearly audible throughout; test the recording setup before the full take
- [ ] Screen content is legible (large fonts, zoomed terminal and browser)
- [ ] Format is MP4 at 1080p or better
- [ ] File name is FirstnameLastname_Capstone_Video.mp4
<!-- GENERATED:END -->
