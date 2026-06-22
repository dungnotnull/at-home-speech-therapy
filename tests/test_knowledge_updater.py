import json, os, sys, tempfile
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

import knowledge_updater as ku

def test_entry_hash():
    h1 = ku.entry_hash("https://doi.org/10.1234/example")
    h2 = ku.entry_hash("https://doi.org/10.1234/Example")
    assert h1 == h2, "Hash should be case-insensitive"

def test_score_relevance():
    high = ku.score_relevance("Pediatric speech therapy for phonological intervention")
    low = ku.score_relevance("Quantum physics and black holes")
    assert high >= ku.MIN_RELEVANCE_SCORE, f"High relevance scored {high}"
    assert low < ku.MIN_RELEVANCE_SCORE, f"Low relevance scored {low}"

def test_score_recency():
    assert ku.score_recency(2026) == 1.0
    assert ku.score_recency(2010) == 0.3

def test_find_next_table_index():
    content = "## 2. Key Research Papers\n| # | Title |\n| 1 | A |\n| 2 | B |\n## 3. State-of-the-Art\n| 99 | Log |"
    idx = ku.find_next_table_index(content)
    assert idx == 3, f"Expected 3, got {idx}"

def test_append_deduplication():
    with tempfile.TemporaryDirectory() as tmpdir:
        brain = Path(tmpdir) / "SECOND-KNOWLEDGE-BRAIN.md"
        ku.CACHE_DIR = os.path.join(tmpdir, ".cache")
        ku.SEEN_ENTRIES_PATH = os.path.join(ku.CACHE_DIR, "seen_entries.json")
        ku.KNOWLEDGE_BRAIN_PATH = str(brain)
        brain.write_text("""# Brain\n\n## 2. Key Research Papers\n| # | Title | Authors | Year | Venue | DOI/URL | Relevance |\n|---|---|---|---|---|---|---|\n| 1 | Seed | A | 2020 | J | https://x | seed |\n\n## 3. State-of-the-Art\n\n## 7. Knowledge Update Log\n| Date | Source | New Entries | Skipped (Duplicates) | Notes |\n|---|---|---|---|---|\n\n""", encoding="utf-8")
        entries = [
            {"title": "Pediatric speech therapy intervention", "authors": "Smith", "year": 2025, "venue": "AJSLP", "doi": "10.1234/a", "url": "", "source": "PubMed", "abstract": ""},
            {"title": "Phonological intervention for speech sound disorders", "authors": "Doe", "year": 2024, "venue": "JSLHR", "doi": "10.1234/b", "url": "", "source": "PubMed", "abstract": ""},
        ]
        added1, skipped1 = ku.append_entries_to_knowledge_brain(entries)
        added2, skipped2 = ku.append_entries_to_knowledge_brain(entries)
        assert added1 == 2, f"First run added {added1}"
        assert added2 == 0, f"Second run added {added2}"
        assert skipped2 == 2, f"Second run skipped {skipped2}"
        text = brain.read_text(encoding="utf-8")
        assert "| 2 |" in text and "| 3 |" in text

if __name__ == "__main__":
    test_entry_hash()
    test_score_relevance()
    test_score_recency()
    test_find_next_table_index()
    test_append_deduplication()
    print("All knowledge_updater unit tests passed")
