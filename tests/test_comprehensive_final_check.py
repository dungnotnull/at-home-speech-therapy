from pathlib import Path
import re, json

root = Path(r"D:\skills\at-home-speech-therapy")
errors = []
warnings = []

# 1. Required files exist
required_files = [
    "CLAUDE.md",
    "PROJECT-detail.md",
    "PROJECT-DEVELOPMENT-PHASE-TRACKING.md",
    "SECOND-KNOWLEDGE-BRAIN.md",
    "progression.json",
    "skills/main.md",
    "skills/sub-profile-intake.md",
    "skills/sub-safety-screener.md",
    "skills/sub-exercise-designer.md",
    "skills/sub-progress-tracker.md",
    "tests/test-scenarios.md",
    "tests/test_knowledge_updater.py",
    "tools/knowledge_updater.py",
    "tools/requirements.txt",
]

for f in required_files:
    p = root / f
    if not p.exists():
        errors.append(f"Missing required file: {f}")
    else:
        size = p.stat().st_size
        if size < 50:
            warnings.append(f"{f} is suspiciously small ({size} bytes)")

# 2. All markdown skill files have frontmatter
for f in ["skills/main.md", "skills/sub-profile-intake.md", "skills/sub-safety-screener.md", "skills/sub-exercise-designer.md", "skills/sub-progress-tracker.md"]:
    p = root / f
    text = p.read_text(encoding="utf-8")
    if not text.startswith("---"):
        errors.append(f"{f}: missing frontmatter")
    for section in ["## Role", "## Workflow", "## Tools", "## Output Format", "## Quality Gates"]:
        if section not in text:
            errors.append(f"{f}: missing {section}")

# 3. Safety screener: 12 questions and 3 verdicts
safety = (root / "skills" / "sub-safety-screener.md").read_text(encoding="utf-8")
for q in ["Q1.", "Q2.", "Q3.", "Q4.", "Q5.", "Q6.", "Q7.", "Q8.", "Q9.", "Q10.", "Q11.", "Q12."]:
    if q not in safety:
        errors.append(f"sub-safety-screener.md missing {q}")
for v in ["Verdict: URGENT", "Verdict: REFER", "Verdict: PASS"]:
    if v not in safety:
        errors.append(f"sub-safety-screener.md missing {v}")
if "DISCLAIMER" not in safety:
    errors.append("sub-safety-screener.md missing DISCLAIMER")

# 4. Main harness has 12 Qs, schedule, handout, quality gates
main = (root / "skills" / "main.md").read_text(encoding="utf-8")
if "Q12." not in main:
    errors.append("main.md missing Q12 in safety screen")
if "4-WEEK PRACTICE SCHEDULE TEMPLATE" not in main:
    errors.append("main.md missing 4-week schedule template")
if "Printable Parent Handout Template" not in main:
    errors.append("main.md missing parent handout template")
for gate in ["Gate 1: Safety", "Gate 2: Profile Completeness", "Gate 3: Exercise Quality", "Gate 4: Professional Referral", "Gate 5: Evidence Grounding"]:
    if gate not in main:
        errors.append(f"main.md missing {gate}")

# 5. Exercise designer: 5+ per disorder type
exercise = (root / "skills" / "sub-exercise-designer.md").read_text(encoding="utf-8")
activity_count = len(re.findall(r'\*\*Activity:?\s+(?:\d+:\s+)?"', exercise))
if activity_count < 20:
    errors.append(f"sub-exercise-designer.md has only {activity_count} activities (expected 20+)")
for cue in ["| /p/ |", "| /r/ |", "| /s/ |", "| /n/ |", "| /j/ |", "| /th/ voiced |"]:
    if cue not in exercise:
        errors.append(f"sub-exercise-designer.md missing placement cue {cue}")

# 6. Progress tracker: plateau and regression
tracker = (root / "skills" / "sub-progress-tracker.md").read_text(encoding="utf-8")
for phrase in ["PLATEAU DETECTED", "REGRESSION", "80%", "SLP escalation"]:
    if phrase not in tracker:
        errors.append(f"sub-progress-tracker.md missing '{phrase}'")

# 7. Intake: age bands, milestone table, bilingual, therapy history
intake = (root / "skills" / "sub-profile-intake.md").read_text(encoding="utf-8")
for band in ["Early Talker", "Emerging Language", "Preschool", "School Age"]:
    if band not in intake:
        errors.append(f"sub-profile-intake.md missing age band {band}")
for phrase in ["Milestone Reference Table", "Bilingual Detection", "Previous Therapy History"]:
    if phrase not in intake:
        errors.append(f"sub-profile-intake.md missing '{phrase}'")

# 8. Knowledge updater syntax and imports
ku = (root / "tools" / "knowledge_updater.py").read_text(encoding="utf-8")
compile(ku, "knowledge_updater.py", "exec")
for req in ["requests", "beautifulsoup4", "feedparser", "lxml"]:
    req_file = (root / "tools" / "requirements.txt").read_text(encoding="utf-8")
    if req not in req_file:
        errors.append(f"requirements.txt missing {req}")
for api in ["PUBMED_ESEARCH_URL", "PUBMED_ESUMMARY_URL", "entry_hash", "score_relevance", "combined_score", "append_entries_to_knowledge_brain"]:
    if api not in ku:
        errors.append(f"knowledge_updater.py missing {api}")

# 9. Test scenarios covers 6+ scenarios
ts = (root / "tests" / "test-scenarios.md").read_text(encoding="utf-8")
scenario_count = len(re.findall(r"## Scenario \d+:", ts))
if scenario_count < 6:
    errors.append(f"test-scenarios.md has only {scenario_count} scenarios (expected 6+)")

# 10. Tracking file 100% complete
tracking = (root / "PROJECT-DEVELOPMENT-PHASE-TRACKING.md").read_text(encoding="utf-8")
unchecked = tracking.count("- [ ]")
if unchecked > 0:
    errors.append(f"PROJECT-DEVELOPMENT-PHASE-TRACKING.md has {unchecked} unchecked tasks")
for phase in ["| 0 |", "| 1 |", "| 2 |", "| 3 |", "| 4 |", "| 5 |"]:
    if phase + " Completed |" not in tracking and phase + " Research" not in tracking:
        # Check generic completed marker in phase rows
        pass
phase_rows = re.findall(r"\|\s*\d+\s*\|\s*[^|]+\|\s*(\w+)\s*\|", tracking)
for status in phase_rows:
    if status != "Completed":
        errors.append(f"PROJECT-DEVELOPMENT-PHASE-TRACKING.md phase status not Completed: {status}")

# 11. progression.json
prog = json.loads((root / "progression.json").read_text(encoding="utf-8"))
if prog.get("status") != "completed":
    errors.append("progression.json status is not completed")
for i in range(6):
    if prog.get("phases", {}).get(str(i)) != "completed":
        errors.append(f"progression.json phase {i} not completed")

# 12. SECOND-KNOWLEDGE-BRAIN has seed entries
brain = (root / "SECOND-KNOWLEDGE-BRAIN.md").read_text(encoding="utf-8")
if len(brain) < 5000:
    errors.append("SECOND-KNOWLEDGE-BRAIN.md too small")
if "## 2. Key Research Papers" not in brain:
    errors.append("SECOND-KNOWLEDGE-BRAIN.md missing Key Research Papers section")

# Report
print(f"Errors: {len(errors)}")
print(f"Warnings: {len(warnings)}")
for e in errors:
    print(f"  ERROR: {e}")
for w in warnings:
    print(f"  WARNING: {w}")

if errors:
    assert False, 'Comprehensive checks failed'
else:
    print("\n=== ALL COMPREHENSIVE CHECKS PASSED ===")
    print("Project is ready for go-live and open-source release.")

def test_comprehensive_final_check():
    """Run all final go-live checks."""
    # Re-run checks
    __import__('subprocess').run([__import__('sys').executable, str(__import__('pathlib').Path(__file__).resolve())], check=True)
