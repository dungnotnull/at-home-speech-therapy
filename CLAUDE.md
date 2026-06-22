# CLAUDE.md — Skill: at-home-speech-therapy

## Identity
- **Skill name:** at-home-speech-therapy
- **Tagline:** Evidence-based, game-driven home speech therapy support for children ages 2–10
- **Current phase:** Phase 5 — Integration & Cross-Skill Wiring (completed)
- **Source idea:** #230
- **Cluster:** health-wellness
- **Safety gate:** REQUIRED — `sub-safety-screener` must complete before any therapeutic guidance is produced

---

## Problem This Skill Solves

Millions of children worldwide experience speech and language delays — articulation disorders, phonological disorders, stuttering, and expressive/receptive language delays — yet access to licensed Speech-Language Pathologists (SLPs) is limited by cost, geography, and waiting lists. Parents are the most frequent, highest-contact communication partners for young children, yet most receive little structured guidance on how to support speech development at home. This skill bridges that gap by providing ASHA-aligned, evidence-based home practice activities delivered through interactive, age-appropriate games. It does not replace professional SLP services; rather, it extends therapy between sessions and gives unserved families a structured starting point — while always flagging cases that require immediate professional referral.

---

## Harness Flow Summary

```
1. [sub-safety-screener]     Screen for red flags, severity, referral triggers
2. [sub-profile-intake]      Gather child age, disorder type, severity, history
3. [sub-disorder-assessment] Classify disorder (articulation, phonological, fluency, language delay)
4. [sub-framework-selector]  Select intervention approach (Hanen, Lidcombe, Cycles, PROMPT-informed)
5. [sub-exercise-designer]   Design game-based exercises targeting specific phonemes / constructs
6. [Main]                    Assemble weekly practice schedule + parent coaching guide
7. [sub-progress-tracker]    Track weekly scores, detect plateaus, suggest adjustments
8. [Main — final output]     Deliver complete therapy plan with SLP referral guidance
```

---

## Sub-Skills List

| File | Description |
|---|---|
| `skills/sub-profile-intake.md` | Collects child age, speech issues, severity, therapy history, home environment |
| `skills/sub-safety-screener.md` | Screens for red flags (autism indicators, neurological signs, regression), generates disclaimer, issues SLP referral recommendation when needed |
| `skills/sub-exercise-designer.md` | Designs age-appropriate, game-based exercises for specific phonemes or language constructs; produces interactive activity descriptions |
| `skills/sub-progress-tracker.md` | Tracks weekly phoneme accuracy, detects plateaus, generates adjustment recommendations |

---

## Tools Required

| Tool | Usage |
|---|---|
| WebSearch | Search PubMed, ASHA, Hanen Centre for current evidence and therapy guidelines |
| WebFetch | Retrieve full-text abstracts, ASHA practice guidelines, PubMed articles |
| Read | Read SECOND-KNOWLEDGE-BRAIN.md and sub-skill outputs |
| Write | Write therapy plans, progress reports, and updated knowledge entries |

---

## Knowledge Sources

| Source | URL / Database | Query |
|---|---|---|
| PubMed | https://pubmed.ncbi.nlm.nih.gov/ | pediatric speech therapy, phonological intervention, stuttering treatment children |
| ASHA Wire | https://pubs.asha.org/ | articulation disorder treatment, language delay intervention, teletherapy children |
| Hanen Centre | https://www.hanen.org/ | parent-implemented speech therapy, It Takes Two to Talk, parent coaching |
| IJLCD | https://www.tandfonline.com/journals/rcld20 | phonological awareness, speech sound disorders children |
| Semantic Scholar | https://www.semanticscholar.org/ | childhood language acquisition, neuroplasticity speech |
| ASHA Practice Portal | https://www.asha.org/practice-portal/ | speech sound disorders, stuttering, language disorders |

---

## Supporting Python Tools

| File | Purpose |
|---|---|
| `tools/knowledge_updater.py` | crawl4ai pipeline — fetches new papers from PubMed, ASHA journals, IJLCD; scores by recency + relevance; appends to SECOND-KNOWLEDGE-BRAIN.md; deduplicates by DOI/URL hash |

---

## Active Development Tasks

- [x] Phase 0: Review ASHA evidence-based practice guidelines for speech sound disorders in children
- [x] Phase 0: Map all required sub-skills to cluster shared patterns
- [x] Phase 0: Identify 10+ seed papers for SECOND-KNOWLEDGE-BRAIN.md
- [x] Phase 1: Implement sub-profile-intake with age-band branching logic
- [x] Phase 1: Implement sub-safety-screener with red flag checklist
- [x] Phase 1: Implement sub-exercise-designer with phoneme-game mapping table
- [x] Phase 1: Implement sub-progress-tracker with plateau detection
- [x] Phase 2: Write main.md harness with full workflow orchestration
- [x] Phase 2: Add quality gates between stages
- [x] Phase 3: Complete knowledge_updater.py with crawl4ai + PubMed API
- [x] Phase 4: Write and validate all 5+ test scenarios
- [x] Phase 5: Wire shared sub-skills from health-wellness cluster

---

## Reference Documents

| File | Purpose |
|---|---|
| `PROJECT-detail.md` | Full technical specification |
| `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` | Phase-by-phase build roadmap |
| `SECOND-KNOWLEDGE-BRAIN.md` | Self-improving domain knowledge base |

## Cross-Skill Integration Notes

This skill is part of the `health-wellness` cluster. The following sub-skills are intentionally reusable by sibling health skills:

| Sub-skill | Reusable Components | Cluster Wiring |
|---|---|---|
| `sub-profile-intake.md` | Age-band classification, developmental milestone table, severity classification, bilingual flag, therapy history | Import as shared intake module; disorder-specific sections can be appended by the consuming skill |
| `sub-safety-screener.md` | 12-category red flag checklist, 3-level verdict logic, mandatory disclaimer, referral language | Mandatory safety gate for any skill producing therapeutic guidance |
| `sub-exercise-designer.md` | Age-band filter, activity bank by disorder type, placement cue library, parent coaching notes | Framework-specific activity selection can be driven by the parent skill |
| `sub-progress-tracker.md` | Weekly score rubric, plateau detection, regression flag, SLP escalation | Return-visit progress module for any intervention skill |

### Shared Cluster Knowledge

- `SECOND-KNOWLEDGE-BRAIN.md` follows the standard cluster knowledge-base format (Sections 1–7).
- `tools/knowledge_updater.py` can be reused by sibling skills by changing `KNOWLEDGE_BRAIN_PATH` and the query/keyword configuration.
- Sub-skill frontmatter uses the `at-home-speech-therapy/` namespace; cluster-level aliases may map these to shared names in a cluster index.

### Final Architecture Notes

- Safety-first design: `sub-safety-screener` must complete before any therapeutic content is generated.
- All therapeutic output is supplementary and includes explicit SLP referral guidance.
- Bilingualism always triggers a referral recommendation for bilingual assessment.
- Regression always triggers URGENT escalation.
- Exercise bank supports articulation, phonological awareness, language delay, and fluency-friendly modes with 5+ activities per disorder type.
- Progress tracker applies a strict plateau rule: 3+ consecutive weeks of <5% improvement with accuracy <80% triggers SLP escalation.
