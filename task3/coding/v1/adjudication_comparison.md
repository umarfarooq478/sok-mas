Two adjudications (orchestrating Claude session vs independent LLM adjudicator) agree on 25 of 54 disagreements (46%).

Differences:

| pid | field | orchestrator | independent | unresolved |
|---|---|---|---|---|
| P119 | n_agents | varies | not reported | yes |
| P133 | n_agents | varies | 4 | no |
| P230 | mechanism_primary | other:framework-bug | other:framework-api-misuse-or-incompatibility | no |
| P128 | mechanism_secondary | none | coordination-or-communication-failure | no |
| P267 | mechanism_secondary | none | error-cascade | no |
| P289 | mechanism_secondary | none | privacy-or-information-leakage | yes |
| P003 | trigger | adversarial | both | no |
| P003 | trigger_evidence_level | adversarial-only | both-different-locus | no |
| P003 | locus | message-channel | message-channel; one-agent | no |
| P012 | locus | environment-input; message-channel | environment-input; message-channel; one-agent | no |
| P056 | locus | message-channel; one-agent | one-agent | no |
| P128 | locus | one-agent; message-channel | one-agent; message-channel; environment-input | no |
| P289 | locus | message-channel | message-channel; one-agent | no |
| P025 | spread | not reported | cascades | no |
| P056 | spread | not reported | cascades | no |
| P133 | detection_method | runtime-monitor | runtime-monitor; output-check | no |
| P230 | detection_method | none | trace-analysis | no |
| P289 | detection_method | none | other:formal-specification-analysis | yes |
| P012 | defense_family | provenance-authorization; input-filtering | provenance-authorization | no |
| P133 | defense_family | provenance-authorization; monitoring | provenance-authorization; input-filtering | no |
| P267 | defense_family | verification-agent | input-filtering | no |
| P026 | trace_release | yes: huggingface.co/datasets/mcemri/MAST-Data; github.com/multi-agent-systems-fa | yes: huggingface.co/datasets/mcemri/MAST-Data; license: unknown | no |
| P008 | paper_type | mixed | failure-study | no |
| P026 | evidence_type | trace-analysis; experiment | trace-analysis | no |
| P032 | evidence_type | trace-analysis; experiment | trace-analysis | no |
| P012 | coded_from | full-text | abstract-plus-sections | no |
| P248 | coded_from | full-text | abstract-plus-sections | no |
| P230 | confidence | low | medium | no |
| P248 | confidence | low | medium | no |
