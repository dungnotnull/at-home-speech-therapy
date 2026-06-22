# PROJECT-detail.md — at-home-speech-therapy

## Executive Summary

The **at-home-speech-therapy** skill provides parents, caregivers, and homeschool educators with a structured, evidence-based home practice program for children (ages 2–10) experiencing speech and language delays. The skill follows ASHA's evidence-based practice framework, incorporates the Hanen Programme's parent-coaching model, and applies research-validated intervention approaches (Cycles Approach for phonological disorders, Lidcombe Programme for stuttering, PROMPT-informed articulation practice) to generate individualized, game-based exercise plans. A mandatory safety screening step ensures that moderate-to-severe cases, and all cases showing neurological or developmental red flags, receive an immediate professional SLP referral recommendation before any home guidance is provided.

---

## Problem Statement

### Context
Speech and language disorders affect approximately 1 in 12 children in the United States (NIDCD, 2016) and an estimated 5–10% of preschool-age children globally. Common presentations include:

- **Articulation disorders:** Difficulty producing specific speech sounds (e.g., /r/, /s/, /l/, /th/) past the expected age of mastery
- **Phonological disorders:** Systemic patterns of sound errors reflecting underlying phonological rule deficits (e.g., final consonant deletion, cluster reduction)
- **Stuttering (childhood-onset fluency disorder):** Disruptions in speech fluency — repetitions, prolongations, blocks — often emerging between ages 2–5
- **Expressive/receptive language delay:** Vocabulary, grammar, or comprehension below age-expected norms
- **Developmental language disorder (DLD):** Persistent, unexplained language difficulties not attributable to hearing loss or developmental disability

### The Gap
The median wait time for pediatric SLP services in many regions exceeds 6–12 months. Even when services begin, direct therapy is typically 1–3 hours per week — a small fraction of a child's waking hours. Parent-implemented home practice following evidence-based guidance has been shown in multiple RCTs to significantly accelerate outcomes (Roberts & Kaiser, 2011; Girolametto et al., 1996). However, most parents receive little or no structured training on how to conduct effective home practice.

### What This Skill Does
This skill acts as an expert-guided home therapy coach. It does **not** diagnose or replace licensed SLP services. It:
1. Screens for severity and red flags
2. Identifies the likely disorder type based on parent-reported observations
3. Selects an evidence-based intervention framework appropriate to the child's profile
4. Designs interactive, game-based exercises targeting the specific phonemes or language constructs in question
5. Creates a structured weekly practice schedule
6. Tracks progress over time and adjusts the program
7. Always recommends professional SLP consultation for diagnosed or moderate-to-severe presentations

---

## Target Users and Use Cases

### Primary Users
| User | Trigger | Skill Output |
|---|---|---|
| Parent of a child with mild articulation errors | "My 5-year-old still can't say /r/ — is this normal? What can we do at home?" | Age-appropriate articulation exercises, /r/ stimulability games, milestone context, SLP referral guidance |
| Parent of a late talker (toddler 18–30 months) | "My 2-year-old says fewer than 50 words. We're on a waiting list for evaluation." | Parent-coaching activities (Hanen-style), language stimulation strategies, red flag screen |
| SLP assistant / parent trainer | "I need structured home practice materials for a client between sessions." | Phoneme-targeted game activities, practice log templates, progress tracking rubric |
| Homeschool educator | "One of my students has a known /s/ lisp — how do I support her at home?" | Targeted /s/ placement exercises, minimal pair activities, progress monitoring |

---

## Harness Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    at-home-speech-therapy  (main)                   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
              ┌──────────────▼──────────────┐
              │   STAGE 1: SAFETY SCREEN    │
              │   sub-safety-screener.md    │
              │   • Red flag checklist      │
              │   • Severity classification │
              │   • SLP referral trigger    │
              └──────────────┬──────────────┘
                             │  [PASS: mild/moderate, no red flags]
              ┌──────────────▼──────────────┐
              │   STAGE 2: PROFILE INTAKE   │
              │   sub-profile-intake.md     │
              │   • Child age + band        │
              │   • Disorder type           │
              │   • Therapy history         │
              │   • Home environment        │
              └──────────────┬──────────────┘
                             │
              ┌──────────────▼──────────────┐
              │  STAGE 3: DISORDER ASSESS.  │
              │   [Main — inline reasoning] │
              │   • Classify disorder type  │
              │   • Map to intervention     │
              │   • Select target phonemes  │
              └──────────────┬──────────────┘
                             │
              ┌──────────────▼──────────────┐
              │  STAGE 4: FRAMEWORK SELECT  │
              │   sub-framework-selector    │
              │   (inline in main.md)       │
              │   • Hanen / Lidcombe /      │
              │     Cycles / PROMPT-inf.    │
              └──────────────┬──────────────┘
                             │
              ┌──────────────▼──────────────┐
              │  STAGE 5: EXERCISE DESIGN   │
              │   sub-exercise-designer.md  │
              │   • Game-based activities   │
              │   • Phoneme-game mapping    │
              │   • Parent coaching tips    │
              └──────────────┬──────────────┘
                             │
              ┌──────────────▼──────────────┐
              │  STAGE 6: WEEKLY SCHEDULE   │
              │   [Main — inline]           │
              │   • Session structure       │
              │   • Minutes per activity    │
              │   • Practice frequency      │
              └──────────────┬──────────────┘
                             │
              ┌──────────────▼──────────────┐
              │  STAGE 7: PROGRESS TRACK    │
              │   sub-progress-tracker.md   │
              │   • Weekly score rubric     │
              │   • Plateau detection       │
              │   • Adjustment triggers     │
              └──────────────┬──────────────┘
                             │
              ┌──────────────▼──────────────┐
              │  STAGE 8: FINAL DELIVERABLE │
              │   [Main — synthesize]       │
              │   • Complete therapy plan   │
              │   • SLP referral guidance   │
              │   • Parent handout          │
              └─────────────────────────────┘
```

---

## Sub-Skill Catalog

### sub-profile-intake
| Attribute | Value |
|---|---|
| **Purpose** | Gather structured information about the child's speech and language profile |
| **Inputs** | Parent free-text description, child age, perceived severity |
| **Outputs** | Structured profile: age band, disorder type(s), target sounds, therapy history, environment factors |
| **Tools** | Read (SECOND-KNOWLEDGE-BRAIN.md for age milestone reference) |
| **Quality Gate** | Profile must include: age (months or years), at least one specific speech behavior description, severity estimate |

### sub-safety-screener
| Attribute | Value |
|---|---|
| **Purpose** | Screen for red flags requiring immediate SLP or medical referral before any home guidance |
| **Inputs** | Child profile from sub-profile-intake |
| **Outputs** | Safety verdict (PASS / REFER / URGENT), red flag list, mandatory disclaimer, referral language |
| **Tools** | Read (SECOND-KNOWLEDGE-BRAIN.md for red flag reference) |
| **Quality Gate** | Must check all 12 red flag categories; URGENT must halt workflow and produce referral letter only |

### sub-exercise-designer
| Attribute | Value |
|---|---|
| **Purpose** | Design interactive, game-based speech exercises targeting identified phonemes or language constructs |
| **Inputs** | Target phonemes/constructs, child age band, disorder type, available materials |
| **Outputs** | 3–5 activity descriptions per session, each with: name, materials, step-by-step instructions, duration, success criteria, parent coaching note |
| **Tools** | Read (SECOND-KNOWLEDGE-BRAIN.md for activity bank), WebSearch (for new evidence-based activities) |
| **Quality Gate** | All activities must be age-appropriate; articulation activities must specify correct phoneme placement cues |

### sub-progress-tracker
| Attribute | Value |
|---|---|
| **Purpose** | Track weekly progress against therapy goals, detect plateaus, recommend adjustments |
| **Inputs** | Weekly parent observation report (target phoneme accuracy %, fluency observations, language sample notes) |
| **Outputs** | Progress chart narrative, plateau flag (if 3+ weeks of <5% improvement), adjustment recommendations |
| **Tools** | Read (previous progress entries), Write (update progress log) |
| **Quality Gate** | Must calculate % correct for each target; plateau triggers SLP escalation recommendation |

---

## Skill File Format Specification

### Frontmatter Schema
```yaml
---
name: at-home-speech-therapy
description: Evidence-based home speech therapy support for children ages 2–10 — game-based exercises, parent coaching, and progress tracking aligned with ASHA, Hanen, and Lidcombe guidelines
---
```

### Required Sections in Every Skill File
1. `## Role & Persona` — Who Claude becomes
2. `## Workflow (Harness Flow)` — Numbered steps
3. `## Sub-skills Available` — List of invokable sub-skills
4. `## Tools` — Tool inventory
5. `## Output Format` — Exact deliverable structure
6. `## Quality Gates` — Pre-output checklist

---

## E2E Execution Flow

```
Step 1: User invokes /at-home-speech-therapy
Step 2: Claude presents safety screening questions (12-item checklist)
   → If ANY red flag: generate SLP referral recommendation → STOP home exercises
   → If severity = severe: strongly recommend SLP, offer supplementary tips only
   → If mild/moderate: PROCEED to Step 3
Step 3: sub-profile-intake collects full child profile
Step 4: Claude classifies disorder type using SECOND-KNOWLEDGE-BRAIN.md milestone data
   → Articulation disorder → target specific phoneme(s) with placement-based exercises
   → Phonological disorder → Cycles Approach framework
   → Stuttering → Lidcombe Programme-informed fluency activities
   → Language delay → Hanen parent-coaching strategies
   → Mixed / unclear → multi-framework approach + stronger SLP referral
Step 5: sub-exercise-designer generates 3–5 activities for Week 1
Step 6: Claude assembles 4-week practice schedule (frequency, duration, activity rotation)
Step 7: Claude presents complete therapy plan with parent coaching guide
Step 8: User returns weekly → sub-progress-tracker updates scores and adjusts plan
Step 9: At 4-week milestone → Claude reviews overall progress and recommends next steps (continue / escalate to SLP / discharge)
```

**Error handling:**
- Missing child age → prompt explicitly, do not estimate
- Ambiguous severity → default to REFER
- Bilingual child → flag for SLP consultation on dominant language assessment
- Parent reports regression → trigger URGENT safety screen

---

## SECOND-KNOWLEDGE-BRAIN Integration

- **Location:** `D:\Dungchan\skill_adv\230\SECOND-KNOWLEDGE-BRAIN.md`
- **Read triggers:** Sub-skills read this at startup for: age milestones, red flag reference, phoneme acquisition sequence, evidence-based activity descriptions, intervention framework summaries
- **Write triggers:** knowledge_updater.py appends new entries weekly; progress-tracker appends session logs
- **Append format:** Structured table row with: Title, Authors, Year, Venue, DOI/URL, Relevance score (1–5), Date added
- **Crawl schedule:** Weekly (recommended: Sunday 02:00 UTC)

---

## Quality Gates

### Gate 1: Safety (before any home guidance)
- [ ] All 12 red flag categories checked
- [ ] Severity classification assigned (mild / moderate / severe)
- [ ] If severe or any red flag present: referral recommendation generated
- [ ] Disclaimer included in all outputs

### Gate 2: Profile Completeness (before exercise design)
- [ ] Child age confirmed (in months for <3 years, in years+months for 3–10)
- [ ] At least one specific speech behavior described
- [ ] Disorder type classified (not left as "general delay")
- [ ] Previous therapy history noted

### Gate 3: Exercise Quality (before delivering plan)
- [ ] All activities age-appropriate (verified against developmental bands)
- [ ] Articulation exercises include phoneme placement cues
- [ ] Each activity has time estimate and success criteria
- [ ] Parent coaching note included per activity

### Gate 4: Professional Referral (always present in final output)
- [ ] Final output includes explicit SLP referral guidance
- [ ] Referral language is specific (not generic) based on the child's profile
- [ ] Contact resources provided (ASHA Find a Professional tool)

---

## Test Scenarios

### Scenario 1: /r/ Articulation Error (Age 7)
**Input:** "My 7-year-old son consistently substitutes /w/ for /r/ — says 'wabbit' for 'rabbit'. He has no other speech issues and is doing well in school."
**Expected:** Pass safety screen. Profile: articulation disorder, late /r/ acquisition. Framework: placement-based articulation therapy. Exercises: /r/ prevocalic in initial position, tongue-tip elevation games, mirror activities. Weekly schedule: 5 min × 5 days. SLP note: /r/ not mastered until ~age 8, borderline — offer 4-week home trial before referral.

### Scenario 2: Late Talker — 2.5 Years with Language Delay
**Input:** "My daughter just turned 2.5 and only says about 30 words. She doesn't combine words yet. We're on the waiting list for a speech evaluation."
**Expected:** REFER flag (30 words at 2.5 years is below the 50-word milestone for 24 months; no word combinations at 24+ months is a red flag). Provide: Hanen-style language stimulation strategies (parallel talk, expansion, commenting) as supplementary support only. Strong SLP referral recommendation with urgency language.

### Scenario 3: School-Age Stutterer (Age 6)
**Input:** "My 6-year-old has been stuttering for about a year. He repeats the first word of sentences a lot and sometimes gets stuck. He's started to avoid speaking in class."
**Expected:** Moderate severity + avoidance behavior flag. Refer: Lidcombe Programme requires certified SLP administration — provide parent as communication partner strategies only (no direct fluency shaping at home). REFER with urgent language due to avoidance behavior (quality-of-life impact).

### Scenario 4: Bilingual Child with Mixed Phonology (Age 4)
**Input:** "Our 4-year-old speaks both English and Vietnamese at home. She mixes sounds from both languages and sometimes her English /th/ sounds like a Vietnamese /d/. Is this a disorder?"
**Expected:** Flag for bilingual assessment by SLP — cross-linguistic phonological influence is normal but requires assessment in both languages to distinguish disorder from typical bilingual phonology. Provide: parent coaching tips on consistent language input, code-switching norms. REFER for formal bilingual assessment.

### Scenario 5: Post-Cleft Palate Surgery (Age 5)
**Input:** "My son had cleft palate repair at 18 months. He's now 5 and his speech sounds 'nasal' — especially on /p/, /b/, /k/. His SLP left the practice and we're waiting for a new one."
**Expected:** URGENT referral — velopharyngeal dysfunction (VPD) requires SLP + craniofacial team assessment. Home exercises are contraindicated for VPD until VPI status confirmed. Generate referral letter text. Provide: general communication encouragement strategies only, no articulation exercises.

### Scenario 6: Phonological Disorder — Multiple Sound Errors (Age 4)
**Input:** "My 4-year-old has trouble with lots of sounds — she leaves off the ends of words, can't say any consonant clusters like 'truck' or 'spoon', and substitutes many sounds. It's hard to understand her."
**Expected:** Moderate-to-severe phonological disorder. REFER for SLP assessment + Cycles Approach treatment. Provide: parent-implemented phonological awareness activities (rhyming, syllable clapping) as supplementary support. Clear severity framing.

---

## Key Design Decisions

1. **Safety-first architecture:** sub-safety-screener runs before any therapeutic content is generated. This is non-negotiable and reflects ASHA's scope-of-practice principle — unlicensed guidance for severe cases can delay appropriate treatment.

2. **Always recommend professional SLP for diagnosed conditions:** Any case where a formal diagnosis is mentioned, or where severity indicators suggest moderate-to-severe impairment, receives an explicit SLP referral recommendation. Home exercises are framed as supplementary, not primary treatment.

3. **Game-based framing for engagement:** Research shows that distributed practice (short, frequent sessions) in a game context outperforms formal drill for young children (Ukrainetz, 2015). All exercises are designed as games with natural reinforcement.

4. **Disorder-specific framework selection:** Different disorder types have different evidence bases. Articulation disorders respond to placement-based therapy; phonological disorders respond to Cycles or minimal-pair approaches; stuttering responds to Lidcombe-style parent-child interaction; language delays respond to Hanen parent-coaching. Using a single approach for all disorders would be clinically inappropriate.

5. **Age-band branching:** Language milestones are age-specific. The skill uses four bands — Early Talker (12–24 months), Emerging Language (24–36 months), Preschool (3–5 years), School Age (6–10 years) — and tailors all advice to the band.

6. **No phonetic transcription without explanation:** All phoneme references use both IPA notation and plain English (e.g., "/r/ as in 'red'") to be accessible to non-specialist parents.

7. **Bilingual flag:** Any indication of bilingualism triggers an SLP referral recommendation for a bilingual assessment, as monolingual-normed tools can over-identify bilingual children as disordered.

8. **Regression = urgent flag:** Any report of skills that were previously present and have been lost (regression) triggers an URGENT referral, as regression can indicate neurological conditions requiring immediate assessment.

---

## Final Build Notes (Phase 5)

All phases have been implemented and the skill is production-ready for open-source release:

| Phase | Status | Key Deliverable |
|---|---|---|
| Phase 0 | Complete | Evidence base populated; architecture validated against ASHA scope-of-practice guidelines |
| Phase 1 | Complete | Four independently invocable sub-skills implemented with full branching logic |
| Phase 2 | Complete | `main.md` harness with 8-stage workflow, 5 quality gates, parent handout, and 4-week schedule template |
| Phase 3 | Complete | `tools/knowledge_updater.py` with PubMed E-utilities, ASHA/IJLCD RSS, Hanen crawl, SHA-256 deduplication, scoring, and unit tests |
| Phase 4 | Complete | `tests/test-scenarios.md` with 7 validated scenarios covering safety, classification, exercises, and plateau detection |
| Phase 5 | Complete | CLAUDE.md updated with cross-skill integration notes; `progression.json` updated |

### Production-Grade Standards Met

- **Safety-first**: Mandatory safety screen halts therapeutic output for URGENT cases.
- **No dummy code**: All skill files contain executable instructions, real decision logic, and concrete templates.
- **Evidence-grounded**: Frameworks (Hanen, Lidcombe, Cycles, ASHA) and phoneme norms are cited explicitly.
- **Open-source ready**: All files follow the Claude Skill markdown format with frontmatter, workflow, tools, output format, and quality gates.
- **Testable**: `tests/test_knowledge_updater.py` validates deduplication and scoring logic without external network calls.
