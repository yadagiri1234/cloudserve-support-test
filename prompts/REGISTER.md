# Prompt Register

Every prompt file under `prompts/` is listed here with its version identifier
(`PR-<nn> v<major>.<minor>`). When a prompt file changes, bump its version in the file
header and in this table.

| file | version | purpose | requirement ids |
| --- | --- | --- | --- |
| prompts/build/PR-01_classify.md | PR-01 v1.0 | Classify a ticket into intent, urgency, and confidence | 3.1, 3.2, 3.3, 3.5, 3.7 |
| prompts/build/PR-03_generate.md | PR-03 v0.1 | Generate a cited answer grounded in retrieved passages | 6.1, 6.2, 6.3, 6.4, 6.6, 6.7, 25.1, 25.3 |
