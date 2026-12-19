# How the papers are coded, and how to report it

Rewritten Nov 30, 2026. It records what was actually done, which is **an all-LLM coding pipeline with no human coder, adjudicator or auditor**, and how to say so in the paper.

## 1. Short answer

There is no co-author, and on Nov 30 you asked for the human steps (adjudication and audit) to be run with a different prompt instead of by a person, with the paper disclosing it. That is what was done, and it can be reported honestly **as an LLM pipeline**. It cannot be reported as "a human adjudicated and audited", because no human did. The records say so: rows are labeled `llm-a`, `llm-b`, `llm-adjudicator` and `llm-auditor`, the label `human` is reserved for rows a person actually codes or checks, and the validator prints how many rows a human checked (0 so far).

What the pipeline measures:

1. Whether the codebook can be applied the same way twice (agreement between two LLM coders).
2. Whether a separate LLM adjudicator and a separate LLM auditor, each with its own prompt and reading of the paper, find mistakes in the result.

What it does not give: independent evidence that the codes are right. All four roles are language models from one vendor, so shared errors are possible, and the pilot shows the adjudication step itself is unstable (Section 8).

## 2. The design

| Step | Role label | Model tier | Prompt | What it does |
|---|---|---|---|---|
| Code, pass A | `llm-a` | Opus | `task3/prompts/coder_a.md` (+ `coder_common.md`) | Codes every paper. Careful research-assistant framing: abstract first, then the PDF to confirm and add detail. |
| Code, pass B | `llm-b` | Sonnet | `task3/prompts/coder_b.md` (+ `coder_common.md`) | Codes every paper. Skeptical-auditor framing: evaluation first, abstract second; requires support in the experiments for the key fields; takes the narrower code when unsure. |
| Compare | script | | `task3/agreement.py` | Per-field agreement, Cohen's kappa for single-value fields, first-value and set agreement for multi-value fields, and the list of disagreements. |
| Adjudicate | `llm-adjudicator` | Opus | `task3/prompts/adjudicator.md` | Sees both rows, both coders' notes and the paper; decides each disagreement by the codebook and the paper's text, with a quote or rule as evidence; marks a decision `unresolved` if the sources do not settle it. |
| Audit | `llm-auditor` | Sonnet | `task3/prompts/auditor.md` | Checks eight fields (the six key fields, `trace_release`, `n_agents`) of the adjudicated rows in the audit sample (20% of each batch, plus the whole pilot) against the paper, without seeing the coders' sheets. Verdict per field: accept or correct, with evidence. |
| Human check | `human` | | | **Optional and not yet done.** If you personally check rows, they are recorded with `coder = human` and reported separately. |

Independence is by fresh context, different prompt and different model tier. The coders cannot see each other's sheets, and the auditor cannot see the coders' or the adjudicator's reasoning. The adjudicator sees both coders, by design. The codebook is shared and frozen (v1). Prompts are frozen with it.

### Stopping rule (proposed)

If the auditor corrects more than 10% of audited rows on any key field in a batch, the auditor checks every row for that field in that batch, and the codebook entry is reopened. The pilot's corrections were 1 of 90 on the six key fields (Section 8), so no rule would have fired.

## 3. What you can and cannot claim

**Can claim:**
- Each paper was coded twice by independent LLM coders (different models and prompts) against a fixed codebook; agreement per field is X.
- A separate LLM adjudicator decided every disagreement against the paper text, and a separate LLM auditor checked a random 20% of the adjudicated rows (and all pilot rows) against the papers and corrected Y% of the audited checks.
- The codebook, prompts, all sheets, the adjudication decisions with evidence and the audit log are released.

**Cannot claim:**
- That a human coded, adjudicated or audited any row (unless a person actually does, in which case state exactly how many).
- "Inter-coder reliability" or "inter-rater reliability" without saying the raters are LLMs.
- That a kappa of 0.7 or higher, the threshold from the human-coding literature, validates the codes.
- Independence in the full sense (see Section 5).

## 4. Conditions for honest reporting

1. **Say it is an LLM pipeline, everywhere.** Methods, limitations and any AI-use statement. Give model ids, prompt versions and dates. (Exact model ids still need recording from the run logs; the aliases used here, Opus and Sonnet, are not enough for a paper.)
2. **State the limits of independence.** All four roles are language models from one vendor. They share training data and can share errors. Agreement and a clean audit are not proof of correctness.
3. **Report the instability of the adjudication step** (Section 8). It is the weakest link and reviewers will find it.
4. **Fix the method before coding and log changes.** Prompts and codebook are frozen at v1; every later change is logged with its reason. No tuning prompts on the corpus to raise agreement.
5. **Release everything.** Codebook, prompts, every sheet including superseded ones, the disagreement and decision logs, the audit log, in the anonymized repository.
6. **Check the venue's rules.** I have **not** checked the USENIX Security '27 CFP or its policy on generative-AI use. It must be read in Task 9 (the plan already has "reread the CFP"). Do not assume a rule either way.
7. **Do not let this pipeline be the only evidence for a headline finding.** Task 6 findings that rest on a handful of papers should be checked against the source papers by a person.
8. **Disclose on the record that this was a choice made for lack of a co-author**, as you intend. A sentence is drafted below.

If you can check even a small sample yourself (for example the six key fields of 30 random rows), do it, record it as `human`, and report it. It is the single most useful addition to this pipeline.

## 5. Limits (say these in the paper)

- Same vendor, correlated errors. A model from another vendor for one role would reduce this; it was not available in this setup (the first attempt at a third model failed for lack of usage credits).
- The coders, adjudicator and auditor read abstracts only for the 231 papers with no PDF. `coded_from` records this per row.
- The codebook was written by an LLM with you, then applied by LLMs. None of the roles is a naive reader of it.
- The pilot has 15 papers. Agreement and acceptance rates from a sample that small are pointers, not estimates.
- The audit sample is 20% of each batch. A rare error type can slip through. The auditor's `weak` flags (accepts it could not firmly support) are reported with the acceptance rate.
- Some reviewers will be skeptical of an LLM-only pipeline. The released logs and the instability result are the honest answer to that.

## 6. What to report (checklist for the paper)

- The models (exact ids), prompt versions, run dates, and any settings known.
- Per-field agreement and kappa between coders A and B; the fields that carry RQ2 and RQ3 reported separately.
- Number and share of rows with at least one disagreement; where disagreements concentrate.
- How many decisions the adjudicator marked `unresolved`, and how stable adjudication is.
- Audit sample size, acceptance rate per audited field, the number of `weak` accepts, and the corrections.
- The pilot, what it changed in the codebook, and the frozen version.
- Share of rows coded from the abstract only.
- How many rows a person checked (0 if none).

## 7. Draft text for the methods section (placeholders to fill)

> **Coding procedure.** We coded each of the *N* papers against a fixed codebook of 22 fields (Appendix X). As the study had a single author and no second coder, **no human coded, adjudicated or audited the sheets**; we used an LLM-only pipeline and report it as such. Two independent coding passes used [model A id] with a research-assistant prompt and [model B id] with a skeptical-auditor prompt that required experimental support for the trigger and defense fields. A separate adjudicator ([model id], its own prompt) decided every disagreement against the paper text and marked decisions it could not settle as unresolved. A separate auditor ([model id], its own prompt) checked a random [20]% of the adjudicated rows against the papers on eight fields. All passes ran in fresh contexts, used the same frozen codebook (v1, frozen after a 15-paper pilot), and are released with their prompts [anonymized link]. Agreement between the two coding passes was κ = [..] on average over single-valued fields (range [..]–[..]); for the fields that carry RQ2 and RQ3 it was [..]. The auditor corrected [..]% of audited checks. In a pilot, two adjudications of the same disagreements matched on only [46]% of decisions, so we treat adjudicated values as provisional. All roles are language models from one vendor, so their errors may be correlated; [the first author checked N rows against the papers, accepting M]. We report agreement between LLM passes, not human inter-coder reliability.

Fill the brackets from the script outputs and logs. Do not fill any bracket you cannot back with a file. The bracketed sentence about the author's own check applies only if you do one.

## 8. What the pilot showed (Nov 23 to 30)

**Coders (15 papers, n too small for stable kappa):**
- v0 run: `trigger` and `trigger_evidence_level` 87% exact agreement (kappa 0.79), `defense_evaluated_against` 93% (kappa 0.91), `spread` 67%, `locus` 60%, `mechanism_candidate` 47%, `confidence` 60% (kappa 0.33). Their notes flagged six ambiguities, which became codebook v1.
- v1 run (a regression test of the new rules, not a reliability estimate): the three RQ2/RQ3 fields were disputed on one paper only (P003), but total disagreements did not fall (51 to 54), because four secondary fields got worse. Four more rule fixes followed. Detail: `task3/coding/pilot_comparison.md`.
- Some disagreement comes from the prompts, not the codebook: the skeptical coder writes `not reported` where the other accepts an abstract's claim. The agreement figure partly measures how different the prompts are.

**Adjudication is unstable.** Two adjudications of the same 54 disagreements, one by the orchestrating Claude session and one by an independent LLM adjudicator with its own prompt, **agree on only 25 of 54 (46%)**. They differ on the fields with the most judgment: `locus` (2 of 7 the same), `detection_method` (1 of 4), `evidence_type` (0 of 2), `coded_from` (0 of 2), and on one RQ2 field: P003 `trigger` and `trigger_evidence_level` (adjudicated `adversarial` and `both` respectively). Some of that is rule gaps (what counts as `locus`, how to use `coded_from` on an adjudicated row), some is genuine judgment. Table: `task3/coding/v1/adjudication_comparison.md`. The independent adjudicator also marked 7 decisions `unresolved`. **Do not present adjudicated values as settled.**

**Audit (pilot, all 15 rows, 8 fields, 120 checks, auditor Sonnet tier):**
- 6 corrections, so 95% of checks were accepted; 14 accepts were marked `weak`.
- On the six key fields: 1 correction in 90 checks (`spread` for P128, itself a weak correction). `trigger`, `trigger_evidence_level`, `locus`, `defense_family` and `defense_evaluated_against` had no corrections. Ten of the 14 `weak` flags are on key fields, six of them on `spread`.
- `trace_release`: 4 of 15 corrected. The adjudicated sheet said `no` on papers that merely release code or are silent; the auditor set `not reported`, which is what the v1 rule says. This is the field where the pipeline needs the most care.
- `n_agents`: 1 of 15 corrected.
- Read this as: the key fields are stable under a second LLM check. It is not independent evidence they are right.

The final pilot sheet is `task3/coding/PILOT.audited.csv` (labeled `llm-auditor`, `review_status` accepted or corrected by the auditor). The earlier orchestrator adjudication is kept as `PILOT.adj-orchestrator.csv` and the independent adjudication as `PILOT.adj-independent.csv`.

## 9. A correction to an earlier claim

An earlier version of this note said the pilot had produced a concrete example of correlated error: both coders wrote a Hugging Face URL for the MAST dataset that was supposedly not in the paper. **That was wrong.** The URL is in the paper (Section 1, footnote 2); my text search had been cut off after six lines and missed it. The first adjudication therefore dropped a correct URL, which is fixed in the record. What is still true: one coder gave a GitHub URL for a different pilot paper (P032) that no one could find in the extracted text, so it is recorded as unconfirmed. The rule "write only a URL you saw in the text" stays as a precaution, but this pilot did not demonstrate shared-memory error, and the paper must not claim it did.

## 10. Cost and effort

- LLM cost: four roles over the corpus (two coders on every paper; the adjudicator on disagreements; the auditor on 20% of rows). The pilot's two coders took about 5 to 7 minutes each for 15 papers, the adjudicator about 6 minutes for 54 decisions, and the auditor about 2 minutes.
- Your time: none is required by this pipeline. A personal check of a sample is optional and recommended (Section 4).

## 11. Batch log

### B01 (20 papers, theme T1 failure attribution and debugging; finished Dec 1)

- **Roles:** Coder A (Opus tier), Coder B (Sonnet tier), adjudicator (Opus tier), auditor (Sonnet tier), all LLM; no human checked any row (0 of 20). Final sheet: `task3/coding/B01.final.csv` (16 rows labeled `llm-adjudicator`, 4 audited rows labeled `llm-auditor`; rows outside the audit sample have `review_status = unaudited`).
- **Agreement between the coders** (exact; kappa where single-valued): `trigger` 95% (0.65), `trigger_evidence_level` 95% (0.65), `spread` 95% (0.64), `trace_release` 95% (0.86), `defense_evaluated_against` 85% (0.66), `paper_type` 85% (0.76), `system_type` 80% (0.59), `n_agents` 75% (0.53), `mechanism_primary` 75% (0.68), `defense_family` 70%, `locus` 55% (80% on the first value), `evidence_type` 50%. All 20 papers had at least one disagreement (62 in total). Kappas are lower than the percentages suggest because 19 of 20 papers are `benign-bug`, which makes chance agreement high.
- **Fixed rules (new):** `coded_from`, `confidence` and `evidence_type` disagreements (19 of the 62) are resolved by fixed rules in `schema.AUTO_RESOLVED`, not by the adjudicator, because they describe the coder's reading or are a union of evidence kinds, and the pilot showed adjudicators cannot settle them consistently. The adjudicator decided the other 43.
- **Adjudication:** 43 decisions, 19 marked `unresolved` on 12 papers (mostly `n_agents` where a paper uses many systems with no counts, and abstract-only papers whose defense or mechanism is not described). One adjudicator decision was overridden by the orchestrating session (P145 `defense_family`: the value came from a codebook illustration, not from evidence); the override is written into the decision file.
- **Audit (4 papers: P066, P100, P140, P145; 8 fields; 32 checks):** the auditor accepted 31 and proposed one correction (97% accepted). That correction (P145 `defense_family` to `monitoring`) was a weak guess that the auditor itself said could equally be `sandboxing-isolation`; it was **rejected on review** and the value stays `not reported`. Ten accepts were marked `weak`, seven of them on the two abstract-only audited papers. The paper should report the auditor's raw result (1 proposed correction in 32) and the rejected correction, not "100% accepted".
- **Coverage:** 11 of 20 rows are abstract-only (no PDF), 12 of 20 are `low` confidence, 14 have no defense, and 7 have no named mechanism (`not reported`), which is expected for attribution papers.
- **Scope recommendations** for six papers are in `task3/scope_decisions.csv` (P050 recommended for exclusion at the final merge).
- **Rule tensions found** are logged in `task3/codebook_issues.md`; the codebook is not changed mid-run.

### B02 (20 papers, theme T1 failure attribution and debugging; finished Dec 18)

- **Roles:** Coder A (Opus tier), Coder B (Sonnet tier), adjudicator (Opus tier), auditor (Sonnet tier), all LLM; no human checked any row (0 of 20). Final sheet: `task3/coding/B02.final.csv` (16 rows `llm-adjudicator`, 4 audited rows `llm-auditor`).
- **Agreement between the coders:** `trigger`, `trigger_evidence_level`, `defense_family` and `defense_evaluated_against` 100%; `spread` 95% (kappa 0.73); `paper_type` 95%; `system_type` 80%; `locus` 75% (90% on the first value); `n_agents` 70%; `mechanism_primary` 70%; `trace_release` 70% (kappa 0.37); `evidence_type` 50%. 54 disagreements on all 20 papers. Kappa is not meaningful for the trigger fields here because the coders agreed everywhere and most papers share a value.
- **Adjudication:** 17 disagreements resolved by fixed rules, 37 decided by the adjudicator, 11 marked `unresolved` on 9 papers (mostly `n_agents` and `system_type` where papers give no counts or structure).
- **Audit (P156, P160, P197, P201; 32 checks):** 30 accepted, 2 corrections proposed (94% raw), 9 rows weak (7 on P201, which has no PDF). The `spread` correction for P201 (`cascades` to `not reported`, abstract only) was applied. The `trace_release` correction for P156 (`not reported` to `yes`, Zenodo artifact) was **rejected on review**: the artifact holds annotated bug reports and code, not run traces (codebook issue 5). Report raw result and the rejection, as for B01.
- **Coverage:** 12 of 20 rows have a PDF read, 8 abstract-only; P198 has no abstract or PDF and is coded from its title alone (most key fields `not reported`).
- **Scope concerns for the final merge:** P156 (many bugs not multi-agent specific), P171 (one of three systems is single-agent), P185 (workflow nodes are role-specific LLM calls), P218 (TRAIL traces may be single-agent), P198 (could not be checked).
- **Possible slip not yet checked:** the adjudicator noticed P187 `n_agents` = 5 from both coders while Table 3 lists 6 model configurations.
- **Rule tensions** are appended to `task3/codebook_issues.md` (issues 10 to 12).

### B03 (20 papers, theme T1 failure attribution and debugging; finished Dec 18)

- **Roles:** Coder A (Opus tier), Coder B (Sonnet tier), adjudicator (Opus tier), auditor (Sonnet tier), all LLM; no human checked any row (0 of 20). Final sheet: `task3/coding/B03.final.csv` (16 rows `llm-adjudicator`, 4 audited rows `llm-auditor`).
- **Independence note:** Coder B opened `task3/coding/example.csv` (the worked example, P023) once to check the header. It holds nothing from B03 or the other coder, so it does not affect independence.
- **Agreement between the coders:** `trigger`, `trigger_evidence_level`, `defense_evaluated_against`, `mechanism_secondary` and `coded_from` 100%; `trace_release` 95%; `spread` 90% (kappa 0.44); `defense_family` 90%; `system_type` 80%; `paper_type` 80%; `locus` 75% (95% on the first value); `evidence_type` 75%; `mechanism_primary` 60%; `n_agents` 45% (kappa 0.22). 49 disagreements on all 20 papers. 19 of 20 papers are `benign-bug`, so kappa on the trigger fields says little.
- **Adjudication:** 9 disagreements resolved by fixed rules, 40 decided by the adjudicator, 14 marked `unresolved` on 10 papers (mostly `n_agents` and `system_type`).
- **Audit (P266, P271, P318, P327; 32 checks):** 32 accepted, 0 corrections proposed, 8 rows weak (P318 and P327 have no PDF; `n_agents` weak on P266 and P271). Clean raw acceptance on 4 papers is weak evidence of quality: the auditor and coders share a vendor, and half the audited papers were abstract-only.
- **Coverage:** 15 of 20 rows have a PDF read, 5 abstract-only (P235, P279, P318, P327, P330).
- **Flags for later:** P237 and P283 release code or a testbed, not traces (coded `not reported`; Task 5 should check their repositories); P293 Zenodo deposit holds derived items, not raw traces (adjudicated value should be checked in Task 5); scope concerns for P235, P330 (multi-agent status not stated) and P283 (TRAIL includes single-agent traces); P279 `paper_type` fits neither value cleanly.

## 12. Codebook v2 and the re-check of B01 to B03 (Dec 19)

- **Why:** after B03, seven rule gaps had caused repeated disagreements or unresolved rows (`task3/codebook_issues.md`, issues 1, 2, 5 to 7, 10 to 16). The user approved adopting them as v2. No value list changed; eight rules were clarified (`03_codebook.md`, Section 10).
- **Re-check method:** one Opus-tier LLM pass per sheet (pilot, B01, B02, B03; 55 papers), checking ten fields against the v2 rules from the papers and proposing a change only where the new rule clearly differs. This is **not** a repeat of the two-coder process: each changed value rests on one LLM's reading, and no coder, adjudicator or auditor re-ran. Rows changed carry a "v2 re-check (single LLM pass, not human)" note in `review_note`. All proposals were applied; the list is `task3/coding/v2_recheck_log.csv`.
- **Result:** 26 cells changed on 55 papers: `mechanism_primary` 15 (all `error-cascade` to `not reported`), `trace_release` 5 (to `not reported`), `system_type` 2, `n_agents` 2, `spread` 1 (P128, `cascades` to `not reported`, which reverses an earlier auditor correction because the paper does not measure how far an error moves), `paper_type` 1 (P279 to `defense`). `trigger`, `trigger_evidence_level` and `defense_family` did not change. The key fields for RQ2 and RQ3 are therefore unaffected except `spread` on one paper.
- **Left as they were (borderline):** P195, P200, P280, P283, P328 keep `error-cascade` because the method targets propagation; P177 and P293 keep `trace_release = yes` because released entries include recorded conversations or traces; P008 `trigger` (instructed "vicious" agent) and P133 `n_agents` were not settled by the text.
- **From B04 on:** coders and the adjudicator work under v2. The agreement numbers for B01 to B03 were measured under v1 and must be reported as such.
