# 🏠 at-home-speech-therapy

> **Evidence-based, game-driven home speech therapy support for children ages 2–10.**

A production-grade Claude Skill (and open-source knowledge base) that helps parents, caregivers, and homeschool educators implement ASHA-aligned, research-grounded home speech and language practice — while always steering moderate-to-severe or red-flag cases toward a licensed Speech-Language Pathologist (SLP).

---

## ✨ What this project does

Speech and language disorders affect roughly **1 in 12 children**, yet SLP wait times often exceed 6–12 months. Parents are the highest-contact communication partners for young children, but most receive little structured guidance on how to support speech development at home.

This skill bridges that gap:

1. **Screens for red flags** with a mandatory 12-item safety checklist.
2. **Collects a structured profile** — age, severity, disorder type, bilingual status, therapy history.
3. **Classifies the presentation** — articulation, phonological, fluency, language delay, or mixed.
4. **Selects an evidence-based framework** — Hanen, Lidcombe-informed, Cycles, or placement-based articulation therapy.
5. **Designs game-based exercises** targeting specific phonemes or language constructs.
6. **Builds a printable 4-week practice schedule** and parent handout.
7. **Tracks weekly progress**, detects plateaus/regression, and triggers SLP escalation when needed.
8. **Always includes SLP referral guidance** and a clinical disclaimer.

> ⚠️ **This project does not diagnose or replace professional SLP services.** It is a supplementary home-practice coach with a safety-first design.

---

## 🗂️ Repository structure

```
at-home-speech-therapy/
├── CLAUDE.md                            # Skill identity, harness flow, integration notes
├── PROJECT-detail.md                    # Full technical specification and design decisions
├── PROJECT-DEVELOPMENT-PHASE-TRACKING.md  # Phase-by-phase roadmap (100% complete)
├── README.md                            # This file
├── SECOND-KNOWLEDGE-BRAIN.md            # Seed knowledge base + self-update protocol
├── progression.json                     # Idea #230 status: completed
│
├── skills/
│   ├── main.md                          # 8-stage harness + 5 quality gates
│   ├── sub-profile-intake.md            # Age-band branching + milestone table + bilingual flag
│   ├── sub-safety-screener.md           # 12 red flags + PASS/REFER/URGENT verdicts
│   ├── sub-exercise-designer.md         # 21 game-based activities + placement cue library
│   └── sub-progress-tracker.md          # Plateau detection + regression flag + SLP escalation
│
├── tests/
│   ├── test-scenarios.md                # 7 validated end-to-end test scenarios
│   ├── test_knowledge_updater.py        # Unit tests for deduplication/scoring/indexing
│   └── test_comprehensive_final_check.py # Final go-live readiness check
│
└── tools/
    ├── knowledge_updater.py             # PubMed + ASHA RSS + IJLCD RSS + Hanen crawler
    └── requirements.txt                 # Python dependencies
```

---

## 🚀 Quick start

### For Claude users

The skill files in `skills/` are designed for Claude Skills / Codex agents. Import or reference the files in your agent configuration. The main entry point is `skills/main.md`, which orchestrates the full workflow.

### For developers / researchers

```bash
# Clone the repository
git clone https://github.com/dungnotnull/at-home-speech-therapy.git
cd at-home-speech-therapy

# Install knowledge updater dependencies
pip install -r tools/requirements.txt

# Run the knowledge updater (dry-run recommended first)
python tools/knowledge_updater.py --dry-run --max-entries 10

# Run the test suite
python tests/test_knowledge_updater.py
python tests/test_comprehensive_final_check.py
```

### Optional: PubMed API key

If you run the knowledge updater frequently, request an NCBI API key and set it before running:

```bash
export NCBI_API_KEY="your_api_key_here"   # Linux/macOS
set NCBI_API_KEY=your_api_key_here        # Windows PowerShell
```

---

## 🛡️ Safety-first design

This project is built around one non-negotiable rule:

> **Safety screening must complete before any therapeutic guidance is produced.**

### 12 red flag categories

| Group | Triggers | Verdict |
|---|---|---|
| **A — Neurological / Structural / Medical** | Regression, head injury/seizure, swallowing/facial asymmetry, sudden voice change, significant prematurity, oral/palatal surgery | **URGENT** |
| **B — Developmental / Behavioral / Functional** | Limited social engagement, confirmed diagnosis, severe unintelligibility at age 4+, physical struggle when speaking, avoidance of speaking situations, professional urgent concern | **REFER** |

- **URGENT** → workflow halts; only a referral message is produced.
- **REFER** → home strategies provided as **supplement only**, with strong SLP referral language.
- **PASS** → full home practice plan generated.

Special rules:
- **Regression is always URGENT**, even if the parent describes it as minor.
- **Bilingualism always triggers a referral recommendation** for bilingual assessment.

---

## 📚 Evidence base

The skill integrates research-validated frameworks:

| Framework / Source | Used for |
|---|---|
| **ASHA evidence-based practice** | Scope of practice, developmental norms, safety guidelines |
| **Hanen Programme** | Parent coaching for language delays — OWL, expansion, parallel talk |
| **Lidcombe Programme** | Fluency-friendly environment for stuttering (not the full protocol) |
| **Cycles Approach (Hodson & Paden)** | Phonological disorders with multiple error patterns |
| **PROMPT-informed techniques** | Placement cues for articulation disorders |
| **PubMed / ASHA journals / IJLCD** | Latest research updates via `tools/knowledge_updater.py` |

Seed references are in `SECOND-KNOWLEDGE-BRAIN.md`.

---

## 🎮 Activity bank overview

`skills/sub-exercise-designer.md` contains **21 game-based activities** across four disorder types:

- **Articulation (6):** Sound Treasure Hunt, Mr. Mouth Puppet, Slow Motion Robot, Flashlight Spotlight, Ball Toss Articulation, Articulation Bingo
- **Phonological awareness (5):** Rhyme Basket, Syllable Clapping, Minimal Pair Mystery Box, Sound Sorting Station, Final Sound Freeze
- **Language delay / Hanen-style (5):** OWL Time, Expansion Echo, Choices, Sabotage Play, Sound-Story Walk
- **Fluency-friendly (5):** Slow Talk Story Time, Turn-Taking Time, Puppet Slow Talk, Car Ride Chat, Pause and Ponder

Every activity includes materials, step-by-step instructions, duration, success criteria, and a parent coaching note.

---

## 📊 Progress tracking

`skills/sub-progress-tracker.md` converts parent-reported weekly data into:

- Percent-correct metrics (from counts or estimate categories)
- Progress patterns: Growth / Maintenance / Plateau / Regression / Mastery
- **Plateau flag:** 3+ consecutive weeks of <5% improvement with accuracy <80%
- **Regression flag:** current accuracy >15% below any previous week
- SLP escalation recommendation when triggered
- 4-week milestone review template

---

## 🧪 Testing

| Test file | Purpose | Command |
|---|---|---|
| `tests/test_knowledge_updater.py` | Deduplication, relevance scoring, recency scoring, table indexing | `python tests/test_knowledge_updater.py` |
| `tests/test_comprehensive_final_check.py` | Go-live readiness: file presence, content completeness, JSON validity | `python tests/test_comprehensive_final_check.py` |
| `tests/test-scenarios.md` | Manual end-to-end validation across 7 clinical scenarios | Review + run through `skills/main.md` |

---

## 🔧 Knowledge updater

`tools/knowledge_updater.py` keeps `SECOND-KNOWLEDGE-BRAIN.md` current:

- **PubMed** — E-utilities search + article summaries
- **ASHA journals** — AJSLP, LSHSS, JSLHR RSS feeds
- **IJLCD** — table-of-contents RSS feed
- **Hanen Centre** — article page crawl
- **Scoring** — keyword relevance × recency
- **Deduplication** — SHA-256 hash of DOI/URL
- **Retry logic** — exponential backoff for transient HTTP failures
- **API-key support** — `NCBI_API_KEY` environment variable

Recommended weekly cron:

```cron
0 2 * * 0  cd /path/to/at-home-speech-therapy && python tools/knowledge_updater.py
```

---

## 🤝 Contributing

Contributions are welcome. Priority areas:

- Adding activities for additional phonemes or languages
- Validating the 7 test scenarios against live SLPs
- Expanding the knowledge base with new peer-reviewed sources
- Improving parent-facing readability (target: Flesch-Kincaid Grade 8 or below)

Please keep the **safety-first architecture** intact: any therapeutic guidance must flow through the mandatory safety screen and include SLP referral language.

---

## ⚖️ License

This project is released under the **MIT License**. See `LICENSE` for details.

> **Clinical disclaimer:** This project provides home practice support based on ASHA evidence-based guidelines. It does not constitute a diagnosis or replace professional speech-language pathology services. Always consult a licensed SLP and your child's physician for clinical decisions.

---

## 🙏 Acknowledgments

- American Speech-Language-Hearing Association (ASHA) for clinical guidelines
- The Hanen Centre for parent-training model resources
- The Lidcombe Programme research group for stuttering evidence
- Hodson & Paden for the Cycles Approach framework
- Open-source communities behind `requests`, `beautifulsoup4`, `feedparser`, and `lxml`

---

**Status:** ✅ All phases complete — ready for go-live and open-source release.
