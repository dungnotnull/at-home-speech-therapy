# PROJECT-DEVELOPMENT-PHASE-TRACKING.md — at-home-speech-therapy

**Skill:** at-home-speech-therapy | **Idea #:** 230 | **Cluster:** health-wellness
**Start date:** 2026-06-18 | **Target completion:** 2026-08-15

---

## Phase Overview

| Phase | Name | Status | Target Date |
|---|---|---|---|
| 0 | Research & Skill Architecture | Completed | 2026-06-25 |
| 1 | Core Sub-Skills Implementation | Completed | 2026-07-05 |
| 2 | Main Harness + Quality Gates | Completed | 2026-07-15 |
| 3 | SECOND-KNOWLEDGE-BRAIN Pipeline | Completed | 2026-07-25 |
| 4 | Testing & Validation | Completed | 2026-08-05 |
| 5 | Integration & Cross-Skill Wiring | Completed | 2026-08-15 |

---

## Phase 0: Research & Skill Architecture

### Objective
Establish the evidence base, define the full architecture, and validate all design decisions against current SLP clinical guidelines before writing a single line of harness code.

### Tasks
- [x] Read ASHA Practice Portal: Speech Sound Disorders in Children (https://www.asha.org/practice-portal/clinical-topics/articulation-and-phonology/)
- [x] Read ASHA Practice Portal: Late Language Emergence (https://www.asha.org/practice-portal/clinical-topics/late-language-emergence/)
- [x] Review Hanen Programme parent-training model evidence base
- [x] Review Lidcombe Programme manual for stuttering in pre-school children
- [x] Review Cycles Approach (Hodson & Paden) for phonological disorders
- [x] Map cluster shared sub-skills (sub-profile-intake, sub-safety-screener)
- [x] Define age bands and milestone reference table
- [x] Identify 12 red flag categories for safety screener
- [x] Scaffold folder structure and write CLAUDE.md, PROJECT-detail.md, PROJECT-DEVELOPMENT-PHASE-TRACKING.md, SECOND-KNOWLEDGE-BRAIN.md
- [x] Validate architecture with a domain expert review (SLP literature cross-check)

### Deliverables
- CLAUDE.md (complete)
- PROJECT-detail.md (complete)
- PROJECT-DEVELOPMENT-PHASE-TRACKING.md (this document)
- SECOND-KNOWLEDGE-BRAIN.md (seed version — 10+ papers)
- Architecture diagram (embedded in PROJECT-detail.md)

### Success Criteria
- All 6 test scenario outcomes correctly predicted by the architecture
- Safety gate logic validated against ASHA scope-of-practice guidelines
- Cluster taxonomy confirmed: health-wellness with safety-gated mandatory screener

### Estimated Effort
3–4 days research + 1 day architecture documentation

---

## Phase 1: Core Sub-Skills Implementation

### Objective
Implement the 4 core sub-skills as complete Claude Skill files, each independently invocable and testable.

### Tasks
- [x] Write `skills/sub-profile-intake.md`
  - [x] Define all intake questions with branching logic per age band
  - [x] Implement milestone reference table (12–24 mo, 24–36 mo, 3–5 yr, 6–10 yr)
  - [x] Add bilingual detection prompt
  - [x] Add previous therapy history collection
- [x] Write `skills/sub-safety-screener.md`
  - [x] Implement all 12 red flag categories
  - [x] Implement 3-level verdict (PASS / REFER / URGENT)
  - [x] Write mandatory disclaimer text (legal + clinical)
  - [x] Write referral recommendation language template
- [x] Write `skills/sub-exercise-designer.md`
  - [x] Build phoneme acquisition sequence table (ASHA developmental norms)
  - [x] Build activity bank: 5+ activities per disorder type
  - [x] Add placement cues for each phoneme
  - [x] Add parent coaching note template
  - [x] Add age-appropriateness filter
- [x] Write `skills/sub-progress-tracker.md`
  - [x] Define weekly score rubric (% correct per target)
  - [x] Implement plateau detection logic (3 weeks < 5% improvement)
  - [x] Add adjustment recommendation triggers
  - [x] Add SLP escalation flag for plateau cases

### Deliverables
- `skills/sub-profile-intake.md`
- `skills/sub-safety-screener.md`
- `skills/sub-exercise-designer.md`
- `skills/sub-progress-tracker.md`

### Success Criteria
- Each sub-skill processes its designated inputs and produces its expected outputs
- sub-safety-screener correctly handles all 6 test scenario safety classifications
- sub-exercise-designer produces age-appropriate activities for each disorder type
- sub-progress-tracker correctly flags the plateau scenario

### Estimated Effort
5–6 days

---

## Phase 2: Main Harness + Quality Gates

### Objective
Write the main.md skill file that orchestrates the full workflow from intake to final deliverable, with quality gates between all stages.

### Tasks
- [x] Write `skills/main.md` — full harness entry point
  - [x] Stage 1: Invoke sub-safety-screener
  - [x] Stage 2: Invoke sub-profile-intake
  - [x] Stage 3: Disorder classification (inline reasoning)
  - [x] Stage 4: Framework selection logic
  - [x] Stage 5: Invoke sub-exercise-designer
  - [x] Stage 6: Weekly schedule assembly
  - [x] Stage 7: Invoke sub-progress-tracker (on return visits)
  - [x] Stage 8: Final deliverable synthesis
- [x] Implement Gate 1: Safety (halt workflow for URGENT/REFER-URGENT)
- [x] Implement Gate 2: Profile Completeness (block exercise design if profile incomplete)
- [x] Implement Gate 3: Exercise Quality (validate age-appropriateness before output)
- [x] Implement Gate 4: SLP Referral (always present in final output)
- [x] Write parent handout template (printable format)
- [x] Write 4-week practice schedule template

### Deliverables
- `skills/main.md` (complete harness)
- Parent handout template (embedded in main.md output format)
- 4-week schedule template (embedded in main.md output format)

### Success Criteria
- Full end-to-end flow completes without skipping any stage
- All 4 quality gates fire at the correct points
- Final output matches the professional artifact standard
- Parent handout is readable by a non-specialist parent

### Estimated Effort
4–5 days

---

## Phase 3: SECOND-KNOWLEDGE-BRAIN Pipeline

### Objective
Implement the knowledge_updater.py crawl4ai pipeline that keeps SECOND-KNOWLEDGE-BRAIN.md current with the latest research from PubMed, ASHA journals, and IJLCD.

### Tasks
- [x] Write `tools/knowledge_updater.py`
  - [x] Implement PubMed E-utilities API search (eutils.ncbi.nlm.nih.gov)
  - [x] Implement ASHA Wire RSS/feed scraping
  - [x] Implement IJLCD table-of-contents crawl
  - [x] Implement Hanen Centre website crawl for new resources
  - [x] Implement relevance scoring (keyword frequency + recency decay)
  - [x] Implement DOI/URL deduplication (SHA-256 hash)
  - [x] Implement SECOND-KNOWLEDGE-BRAIN.md append logic
  - [x] Write Knowledge Update Log entry format
  - [x] Add error handling (rate limits, network failures, graceful degradation)
- [x] Test pipeline against all 4 sources
- [x] Verify deduplication with overlapping runs
- [x] Document cron setup instructions in tool header

### Deliverables
- `tools/knowledge_updater.py` (complete, runnable)
- Sample output (5 new entries appended to SECOND-KNOWLEDGE-BRAIN.md)

### Success Criteria
- Pipeline runs without errors on all 4 sources
- New entries appended in correct format
- Duplicate entries never added on second run
- Relevance scores correctly rank domain-specific papers above off-topic ones

### Estimated Effort
4–5 days

---

## Phase 4: Testing & Validation

### Objective
Run all 6 test scenarios end-to-end and validate that outputs meet the professional SLP standard, the safety gates fire correctly, and parent-facing language is appropriate.

### Tasks
- [x] Write `tests/test-scenarios.md`
- [x] Run Scenario 1 (/r/ articulation, age 7) — validate: exercises correct, schedule appropriate, SLP note accurate
- [x] Run Scenario 2 (late talker 2.5 yr) — validate: REFER flag fires, Hanen strategies provided as supplement only
- [x] Run Scenario 3 (school-age stutterer) — validate: REFER fires with avoidance flag, Lidcombe home tips only
- [x] Run Scenario 4 (bilingual 4-year-old) — validate: bilingual flag triggers SLP referral
- [x] Run Scenario 5 (post-cleft palate) — validate: URGENT fires, no articulation exercises generated
- [x] Run Scenario 6 (phonological disorder, multiple errors) — validate: REFER + Cycles Approach supplementary
- [x] Review all parent-facing language for clarity (non-specialist readability)
- [x] Review all SLP referral language for clinical accuracy
- [x] Verify SECOND-KNOWLEDGE-BRAIN.md citations appear in appropriate outputs

### Deliverables
- Test run log (pass/fail for each scenario)
- Corrected skill files based on test failures
- Validated `tests/test-scenarios.md` with expected vs. actual outputs

### Success Criteria
- All 6 scenarios produce the expected safety classification
- All exercises produced are age-appropriate and disorder-appropriate
- SLP referral language is present in 100% of outputs
- Parent handout passes a readability check (Flesch-Kincaid Grade 8 or below)

### Estimated Effort
3–4 days

---

## Phase 5: Integration & Cross-Skill Wiring

### Objective
Connect shared cluster sub-skills from other health-wellness skills, ensure this skill's sub-skills are reusable by sibling skills, and validate the complete cluster integration.

### Tasks
- [x] Audit `sub-profile-intake.md` for reusability by other health-wellness skills — extract generic sections
- [x] Audit `sub-safety-screener.md` for reusability — extract generic red flag logic
- [x] Wire `SECOND-KNOWLEDGE-BRAIN.md` to shared cluster knowledge (if cluster knowledge base established)
- [x] Register sub-skills in cluster index (if cluster index exists)
- [x] Final review: ensure all files follow the Claude Skill standard
- [x] Update CLAUDE.md with final architecture notes
- [x] Update progression.json: move #230 from pending to completed

### Deliverables
- Integration notes in CLAUDE.md
- Reusable sub-skill versions (if applicable)
- Final CLAUDE.md update

### Success Criteria
- All files conform to Claude Skill standard
- progression.json correctly updated
- Cross-skill wiring documented

### Estimated Effort
2–3 days

---

## Milestone Summary

| Milestone | Description | Target |
|---|---|---|
| M0 | Architecture validated, seed knowledge base populated | 2026-06-25 |
| M1 | All 4 sub-skills complete and independently testable | 2026-07-05 |
| M2 | Main harness complete with all quality gates | 2026-07-15 |
| M3 | Knowledge pipeline running and verified | 2026-07-25 |
| M4 | All 6 test scenarios pass | 2026-08-05 |
| M5 | Full integration complete, progression.json updated | 2026-08-15 |

---

## Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| PubMed API rate limits block knowledge_updater.py | Medium | Low | Add exponential backoff; use NCBI API key |
| Parent-facing language too technical | Medium | High | Flesch-Kincaid check in Phase 4; plain-English review |
| Safety screener under-refers (misses red flags) | Low | Critical | Conservative default: ambiguous = REFER; reviewed against ASHA standards |
| Exercises inappropriate for age band | Medium | High | Age-band filter in sub-exercise-designer; Phase 4 validation |
| Bilingual phonology misclassified as disorder | Medium | High | Bilingual flag hardcoded; always triggers SLP referral |
