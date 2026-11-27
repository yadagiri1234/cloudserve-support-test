<!-- DRAFT: AI-generated. Review and edit before use. -->
> **Draft notice.** This file was generated from measured evidence. Review every section before submitting.

<!-- GENERATED:START -->
# Final checklist

Tick each item yourself after you have checked it. Nothing here is ticked for you.

## Submission guide items

- [ ] The archive is named FirstnameLastname_Capstone_Submission.zip with no spaces. Command: `python -m evaluation.check_submission --archive <zip>`
- [ ] The archive contains exactly four top-level folders with the prescribed names. Command: `python -m evaluation.check_submission --archive <zip>`
- [ ] The video runs, the audio is audible and the screen content is legible.
- [ ] The video runs between eighteen and twenty-two minutes.
- [ ] The live demonstration includes a success, an escalation and a guardrail firing.
- [ ] The report is a single PDF and follows the prescribed section order. Command: `python -m evaluation.check_submission --archive <zip>`
- [ ] Every figure and table in the report is numbered and referred to in the text.
- [ ] The effort log has entries throughout the three weeks, not only at the end.
- [ ] The repository runs from a clean checkout following your own README. Command: `python scripts/rehearse_clean_checkout.py`
- [ ] No credentials appear anywhere in the repository or its history. Command: `python scripts/repo_scan.py`
- [ ] All five stage workbooks are included and completed.
- [ ] The requirements revision log shows at least one substantive change.
- [ ] The hidden evaluation set was used once, and the report says when (Hidden_Set_Statement).
- [ ] The report contains your declaration of AI tool use.
- [ ] The archive is submitted in time.

## Gate and automated checks

- [ ] Gate: the clean-checkout rehearsal passed and docs/rehearsal_log.md records the result. Command: `python scripts/rehearse_clean_checkout.py`
- [ ] Secret_Scan: no finding in tracked files or git history. Command: `python scripts/repo_scan.py`
- [ ] Archive_Checker: the final archive passes every check. Command: `python -m evaluation.check_submission --archive <zip>`
- [ ] The test suite passes. Command: `python -m pytest tests/ -v`
- [ ] AI-tool-use declaration: written in the report in your own words.
- [ ] Hidden_Set_Statement: the report states when the hidden set was used, once.
- [ ] Five stage workbooks: each is completed by you.
- [ ] Effort log: entries are dated throughout the project, written by you.

## Documents with unresolved user markers

| File | Unresolved markers |
| --- | --- |
| declaration.md | 4 |
| effort_log.md | 114 |
| fairness_audit.md | 6 |
| findings.md | 0 |
| incident_procedure.md | 12 |
| kill_switch_answers.md | 2 |
| report_skeleton.md | 31 |
| risk_register.md | 8 |
| stage_1_discovery.md | 308 |
| stage_2_prd_v1.md | 110 |
| stage_3_prompt_library.md | 1519 |
| stage_4_sprint_plan.md | 365 |
| stage_5_prd_revision_log.md | 127 |
| video_outline.md | 7 |
<!-- GENERATED:END -->
