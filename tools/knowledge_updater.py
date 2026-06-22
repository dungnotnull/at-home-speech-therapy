#!/usr/bin/env python3
"""
knowledge_updater.py — at-home-speech-therapy (Skill #230)

Crawls PubMed, ASHA AJSLP/LSHSS/JSLHR RSS feeds, IJLCD RSS feed, and the
Hanen Centre articles page for new research on pediatric speech-language therapy.
Scores entries by recency and keyword relevance, deduplicates by DOI/URL SHA-256
hash, and appends new entries to SECOND-KNOWLEDGE-BRAIN.md.

Recommended schedule: weekly cron job (e.g., Sunday 02:00 UTC)
  0 2 * * 0  cd /path/to/skill_adv/230 && python tools/knowledge_updater.py

Requirements:
    pip install -r tools/requirements.txt

Environment variables:
    NCBI_API_KEY (optional) — increases PubMed E-utilities rate limit to 10 req/sec.
    Get a key at: https://ncbiinsights.ncbi.nlm.nih.gov/2017/11/02/new-api-keys-for-the-e-utilities-api/

Usage:
    python tools/knowledge_updater.py [--dry-run] [--max-entries 20] [--verbose]

Arguments:
    --dry-run       Print entries that would be added without writing to file
    --max-entries   Maximum new entries to add per run (default: 20)
    --verbose       Print detailed logging
"""

import argparse
import hashlib
import json
import logging
import os
import re
import sys
import time
from datetime import datetime, timezone
from typing import Optional
from urllib.parse import urlencode, urljoin

try:
    import feedparser
    import requests
    from bs4 import BeautifulSoup
except ImportError as exc:
    raise SystemExit(
        "Missing required dependency. Run: pip install -r tools/requirements.txt\n"
        f"Original error: {exc}"
    )

# ─────────────────────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────────────────────

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
KNOWLEDGE_BRAIN_PATH = os.path.join(SKILL_DIR, "SECOND-KNOWLEDGE-BRAIN.md")
CACHE_DIR = os.path.join(SCRIPT_DIR, ".cache")
SEEN_ENTRIES_PATH = os.path.join(CACHE_DIR, "seen_entries.json")

# PubMed E-utilities base URLs
PUBMED_ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
PUBMED_ESUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

# RSS feed URLs
RSS_FEEDS = {
    "ASHA_AJSLP": "https://pubs.asha.org/action/showFeed?type=etoc&feed=rss&jc=ajslp",
    "ASHA_LSHSS": "https://pubs.asha.org/action/showFeed?type=etoc&feed=rss&jc=lshss",
    "ASHA_JSLHR": "https://pubs.asha.org/action/showFeed?type=etoc&feed=rss&jc=jslhr",
    "IJLCD":      "https://www.tandfonline.com/feed/rss/rcld20",
}

# Hanen Centre articles page (HTML crawl)
HANEN_ARTICLES_URL = "https://www.hanen.org/SLP-Resources/Articles.aspx"

# PubMed search query — broad coverage of the domain
PUBMED_QUERY = (
    "(pediatric[ti] OR children[ti] OR preschool[ti] OR toddler[ti] OR school-age[ti])"
    " AND ("
    "speech therapy[ti] OR phonological intervention[ti] OR articulation disorder[ti]"
    " OR stuttering[ti] OR language delay[ti] OR speech-language pathology[ti]"
    " OR parent-implemented[ti] OR home therapy[ti] OR teletherapy[ti]"
    " OR Hanen[ti] OR Lidcombe[ti] OR PROMPT[ti] OR Cycles Approach[ti]"
    ")"
)

PUBMED_MAX_RESULTS = 20  # per run
REQUEST_DELAY = 0.4       # seconds between HTTP requests (NCBI rate limit: 3/sec without key)
NCBI_API_KEY = os.environ.get("NCBI_API_KEY", "")
if NCBI_API_KEY:
    REQUEST_DELAY = 0.11  # 10 requests/second with API key

HTTP_MAX_RETRIES = 3
HTTP_BACKOFF = 2.0

# Relevance keywords and weights
RELEVANCE_KEYWORDS = [
    ("pediatric speech therapy", 10),
    ("phonological intervention", 9),
    ("articulation disorder children", 9),
    ("speech sound disorder", 9),
    ("stuttering preschool", 8),
    ("stuttering children", 8),
    ("language delay toddler", 8),
    ("parent-implemented therapy", 8),
    ("home speech therapy", 7),
    ("hanen programme", 7),
    ("lidcombe", 7),
    ("cycles approach", 7),
    ("prompt technique", 6),
    ("phonological awareness", 6),
    ("teletherapy children", 6),
    ("late talker", 5),
    ("developmental language disorder", 5),
    ("speech intelligibility", 4),
    ("language intervention", 4),
    ("early intervention speech", 4),
]

MIN_RELEVANCE_SCORE = 3   # minimum score to be included
RECENCY_DECAY_YEARS = 5   # papers older than this get diminishing recency weight


# ─────────────────────────────────────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("knowledge_updater")


# ─────────────────────────────────────────────────────────────────────────────
# Deduplication helpers
# ─────────────────────────────────────────────────────────────────────────────

def load_seen_entries() -> set:
    """Load the set of SHA-256 hashes for previously seen entries."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    if not os.path.exists(SEEN_ENTRIES_PATH):
        return set()
    with open(SEEN_ENTRIES_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return set(data.get("hashes", []))


def save_seen_entries(seen: set) -> None:
    """Persist the seen-entries set to disk."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(SEEN_ENTRIES_PATH, "w", encoding="utf-8") as f:
        json.dump({"hashes": sorted(seen)}, f, indent=2)


def entry_hash(doi_or_url: str) -> str:
    """Compute SHA-256 hash of a normalized DOI or URL."""
    normalized = doi_or_url.strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# Relevance scoring
# ─────────────────────────────────────────────────────────────────────────────

def score_relevance(title: str, abstract: str = "") -> int:
    """Score an entry by keyword frequency in title + abstract."""
    text = (title + " " + abstract).lower()
    score = 0
    for keyword, weight in RELEVANCE_KEYWORDS:
        if keyword.lower() in text:
            score += weight
    return score


def score_recency(year: Optional[int]) -> float:
    """
    Return a recency multiplier between 0.3 (old) and 1.0 (current year).
    Papers from the current year or the past 2 years get a full 1.0 weight.
    Papers from RECENCY_DECAY_YEARS ago get 0.5; older get 0.3.
    """
    if year is None:
        return 0.5
    current_year = datetime.now().year
    age = current_year - year
    if age <= 2:
        return 1.0
    elif age <= RECENCY_DECAY_YEARS:
        return 1.0 - (0.5 * (age - 2) / (RECENCY_DECAY_YEARS - 2))
    else:
        return 0.3


def combined_score(title: str, abstract: str, year: Optional[int]) -> float:
    """
    Weighted combined score: 60% relevance, 40% recency.
    Returns a float; higher is better.
    """
    rel = score_relevance(title, abstract)
    rec = score_recency(year)
    return 0.6 * rel + 0.4 * rec * 10   # scale recency to comparable magnitude


# ─────────────────────────────────────────────────────────────────────────────


def _http_get(url: str, params: dict | None = None, headers: dict | None = None, timeout: int = 15) -> requests.Response:
    """Make a GET request with exponential backoff retry on transient failures."""
    attempt = 0
    while attempt < HTTP_MAX_RETRIES:
        try:
            time.sleep(REQUEST_DELAY)
            resp = requests.get(url, params=params or {}, headers=headers, timeout=timeout)
            if resp.status_code in (429, 500, 502, 503, 504):
                raise requests.exceptions.HTTPError(f"Transient {resp.status_code}", response=resp)
            resp.raise_for_status()
            return resp
        except (requests.exceptions.RequestException, requests.exceptions.HTTPError) as exc:
            attempt += 1
            if attempt >= HTTP_MAX_RETRIES:
                raise
            wait = HTTP_BACKOFF ** attempt
            logger.warning("Request failed (attempt %d/%d): %s. Retrying in %.1fs...",
                           attempt, HTTP_MAX_RETRIES, exc, wait)
            time.sleep(wait)
    raise RuntimeError("Unreachable")  # pragma: no cover

# PubMed crawler
# ─────────────────────────────────────────────────────────────────────────────

def pubmed_search(query: str, retmax: int = PUBMED_MAX_RESULTS) -> list[str]:
    """Run a PubMed esearch and return a list of PMIDs."""
    params = {
        "db": "pubmed",
        "term": query,
        "retmax": retmax,
        "sort": "pub_date",
        "retmode": "json",
    }
    if NCBI_API_KEY:
        params["api_key"] = NCBI_API_KEY
    try:
        resp = _http_get(PUBMED_ESEARCH_URL, params=params, timeout=15)
        data = resp.json()
        pmids = data.get("esearchresult", {}).get("idlist", [])
        logger.info("PubMed esearch returned %d PMIDs", len(pmids))
        return pmids
    except Exception as exc:
        logger.warning("PubMed esearch failed: %s", exc)
        return []


def pubmed_fetch_summary(pmids: list[str]) -> list[dict]:
    """Fetch article summaries for a list of PMIDs using esummary."""
    if not pmids:
        return []
    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "json",
    }
    if NCBI_API_KEY:
        params["api_key"] = NCBI_API_KEY
    try:
        resp = _http_get(PUBMED_ESUMMARY_URL, params=params, timeout=30)
        data = resp.json()
        result = data.get("result", {})
        uids = result.get("uids", [])
        entries = []
        for uid in uids:
            article = result.get(uid, {})
            authors_raw = article.get("authors", [])
            authors = ", ".join(a.get("name", "") for a in authors_raw[:3])
            if len(authors_raw) > 3:
                authors += " et al."
            pub_date = article.get("pubdate", "")
            year = _extract_year(pub_date)
            doi = _extract_doi_from_articleids(article.get("articleids", []))
            pmid_url = f"https://pubmed.ncbi.nlm.nih.gov/{uid}/"
            entries.append({
                "title": article.get("title", "").rstrip("."),
                "authors": authors,
                "year": year,
                "venue": article.get("source", ""),
                "doi": doi,
                "url": f"https://doi.org/{doi}" if doi else pmid_url,
                "pmid": uid,
                "abstract": "",   # esummary doesn't include abstract — relevance scored on title only
                "source": "PubMed",
            })
        logger.info("PubMed fetched %d article summaries", len(entries))
        return entries
    except Exception as exc:
        logger.warning("PubMed esummary failed: %s", exc)
        return []


def _extract_year(date_str: str) -> Optional[int]:
    """Extract 4-digit year from a date string."""
    match = re.search(r"(\d{4})", date_str)
    return int(match.group(1)) if match else None


def _extract_doi_from_articleids(articleids: list[dict]) -> Optional[str]:
    """Extract DOI from the articleids array in PubMed summary response."""
    for aid in articleids:
        if aid.get("idtype") == "doi":
            return aid.get("value")
    return None


# ─────────────────────────────────────────────────────────────────────────────
# RSS feed crawler
# ─────────────────────────────────────────────────────────────────────────────

def crawl_rss_feed(feed_name: str, feed_url: str) -> list[dict]:
    """Parse an RSS feed and return a list of entry dicts."""
    try:
        resp = _http_get(feed_url, timeout=20)
        parsed = feedparser.parse(resp.content)
        entries = []
        for item in parsed.entries:
            title = item.get("title", "")
            link = item.get("link", "")
            published = item.get("published", item.get("updated", ""))
            year = _extract_year(published)
            # Try to extract DOI from link or id
            doi = _extract_doi_from_url(link)
            entries.append({
                "title": title,
                "authors": _extract_rss_authors(item),
                "year": year,
                "venue": feed_name,
                "doi": doi,
                "url": f"https://doi.org/{doi}" if doi else link,
                "abstract": item.get("summary", ""),
                "source": feed_name,
            })
        logger.info("RSS %s returned %d entries", feed_name, len(entries))
        return entries
    except Exception as exc:
        logger.warning("RSS feed %s failed: %s", feed_name, exc)
        return []


def _extract_doi_from_url(url: str) -> Optional[str]:
    """Extract DOI from a DOI URL or doi.org link."""
    match = re.search(r"10\.\d{4,}/[^\s&\"'>]+", url)
    return match.group(0).rstrip(".,;)") if match else None


def _extract_rss_authors(item: dict) -> str:
    """Extract authors from an RSS feedparser entry."""
    # Try dc_creator first, then author
    if hasattr(item, "dc_creator"):
        return item.dc_creator
    if hasattr(item, "author"):
        return item.author
    if hasattr(item, "authors") and item.authors:
        return ", ".join(a.get("name", "") for a in item.authors[:3])
    return "Unknown"


# ─────────────────────────────────────────────────────────────────────────────
# Hanen Centre HTML crawler
# ─────────────────────────────────────────────────────────────────────────────

def crawl_hanen_articles() -> list[dict]:
    """Scrape the Hanen Centre SLP Resources articles page for new entries."""
    headers = {"User-Agent": "Mozilla/5.0 (research crawler; academic use; contact: lexuannghia143@gmail.com)"}
    try:
        resp = _http_get(HANEN_ARTICLES_URL, headers=headers, timeout=20)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        entries = []
        # Hanen articles are typically in .article-listing or similar containers
        # Fall back to any <a> tags containing article-like text
        links = soup.select("a[href*='/SLP-Resources/Articles/']")
        if not links:
            links = soup.find_all("a", href=re.compile(r"/SLP-Resources/Articles/"))
        for link in links[:20]:
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if href.startswith("/"):
                href = urljoin("https://www.hanen.org", href)
            if not title or len(title) < 10:
                continue
            entries.append({
                "title": title,
                "authors": "Hanen Centre",
                "year": datetime.now().year,
                "venue": "Hanen Centre",
                "doi": None,
                "url": href,
                "abstract": "",
                "source": "Hanen_Articles",
            })
        logger.info("Hanen Centre returned %d article links", len(entries))
        return entries
    except Exception as exc:
        logger.warning("Hanen Centre crawl failed: %s", exc)
        return []


# ─────────────────────────────────────────────────────────────────────────────
# Markdown append logic
# ─────────────────────────────────────────────────────────────────────────────

def load_knowledge_brain() -> str:
    """Load the current SECOND-KNOWLEDGE-BRAIN.md content."""
    if not os.path.exists(KNOWLEDGE_BRAIN_PATH):
        raise FileNotFoundError(f"SECOND-KNOWLEDGE-BRAIN.md not found at {KNOWLEDGE_BRAIN_PATH}")
    with open(KNOWLEDGE_BRAIN_PATH, "r", encoding="utf-8") as f:
        return f.read()


def find_next_table_index(content: str) -> int:
    """Find the highest numbered row index in the Key Research Papers table (Section 2)."""
    section_2_start = content.find("## 2. Key Research Papers")
    section_3_start = content.find("## 3. State-of-the-Art")
    search_area = content
    if section_2_start != -1 and section_3_start != -1:
        search_area = content[section_2_start:section_3_start]
    elif section_2_start != -1:
        search_area = content[section_2_start:]
    # Match rows like: | 15 | Title | ...
    matches = re.findall(r"^\|\s*(\d+)\s*\|", search_area, re.MULTILINE)
    if not matches:
        return 1
    return max(int(m) for m in matches) + 1


def format_table_row(index: int, entry: dict) -> str:
    """Format a single entry as a Markdown table row."""
    title = entry.get("title", "Unknown title")[:120]
    authors = entry.get("authors", "Unknown")[:80]
    year = entry.get("year") or "n.d."
    venue = entry.get("venue", "Unknown")[:60]
    url = entry.get("url", "")
    doi = entry.get("doi")
    if doi:
        link = f"https://doi.org/{doi}"
    else:
        link = url
    relevance = _auto_relevance_note(entry)
    return f"| {index} | {title} | {authors} | {year} | {venue} | {link} | {relevance} |"


def _auto_relevance_note(entry: dict) -> str:
    """Generate a short relevance note based on which keywords matched."""
    text = (entry.get("title", "") + " " + entry.get("abstract", "")).lower()
    matched = [kw for kw, _ in RELEVANCE_KEYWORDS if kw.lower() in text]
    if not matched:
        return "Domain-relevant"
    primary = matched[0].title()
    return f"{primary} — crawled from {entry.get('source', 'unknown')}"


def append_entries_to_knowledge_brain(
    new_entries: list[dict],
    dry_run: bool = False,
) -> tuple[int, int]:
    """
    Append new entries to the Key Research Papers table in SECOND-KNOWLEDGE-BRAIN.md.
    Also writes a log entry to the Knowledge Update Log section.

    Returns: (entries_added, entries_skipped)
    """
    seen = load_seen_entries()
    content = load_knowledge_brain()

    added = 0
    skipped = 0
    rows_to_append = []
    next_index = find_next_table_index(content)

    for entry in new_entries:
        key = entry.get("doi") or entry.get("url", "")
        if not key:
            skipped += 1
            continue
        h = entry_hash(key)
        if h in seen:
            skipped += 1
            logger.debug("Duplicate skipped: %s", entry.get("title", ""))
            continue
        rel_score = score_relevance(entry.get("title", ""), entry.get("abstract", ""))
        if rel_score < MIN_RELEVANCE_SCORE:
            skipped += 1
            logger.debug("Low relevance (%d) skipped: %s", rel_score, entry.get("title", ""))
            continue
        row = format_table_row(next_index, entry)
        rows_to_append.append((h, row))
        next_index += 1
        added += 1

    if dry_run:
        logger.info("[DRY RUN] Would add %d entries, skip %d", added, skipped)
        for _, row in rows_to_append:
            print(row)
        return added, skipped

    if not rows_to_append:
        logger.info("No new entries to add (all duplicates or low relevance)")
        return 0, skipped

    # Find the end of the Key Research Papers table
    table_marker = "## 3. State-of-the-Art"
    insertion_point = content.find(table_marker)
    if insertion_point == -1:
        # Fallback: append before the last section
        insertion_point = len(content)

    # Find the last table row before the insertion point
    section_content = content[:insertion_point]
    last_row_match = None
    for m in re.finditer(r"^\|.*\|$", section_content, re.MULTILINE):
        last_row_match = m
    if last_row_match:
        insert_at = last_row_match.end()
        new_rows_text = "\n" + "\n".join(row for _, row in rows_to_append)
        content = content[:insert_at] + new_rows_text + content[insert_at:]
    else:
        # No existing table rows found — append before marker
        new_rows_text = "\n" + "\n".join(row for _, row in rows_to_append) + "\n"
        content = content[:insertion_point] + new_rows_text + content[insertion_point:]

    # Update Knowledge Update Log
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sources_used = ", ".join(sorted({e.get("source", "unknown") for e in new_entries}))
    log_row = f"| {today} | {sources_used} | {added} | {skipped} | Automated crawl run |"
    log_marker = "## 7. Knowledge Update Log"
    log_section = content.find(log_marker)
    if log_section != -1:
        # Find the table header row in the log section
        after_log = content[log_section:]
        header_match = re.search(r"\| Date \|.*\n\|[-| ]+\|\n", after_log)
        if header_match:
            insert_pos = log_section + header_match.end()
            content = content[:insert_pos] + log_row + "\n" + content[insert_pos:]
        else:
            # Just append before next section
            next_section = re.search(r"\n## ", content[log_section + len(log_marker):])
            if next_section:
                abs_pos = log_section + len(log_marker) + next_section.start()
                content = content[:abs_pos] + "\n" + log_row + content[abs_pos:]
            else:
                content += "\n" + log_row + "\n"

    with open(KNOWLEDGE_BRAIN_PATH, "w", encoding="utf-8") as f:
        f.write(content)

    # Update seen entries cache
    for h, _ in rows_to_append:
        seen.add(h)
    save_seen_entries(seen)

    logger.info("Added %d new entries, skipped %d", added, skipped)
    return added, skipped


# ─────────────────────────────────────────────────────────────────────────────
# Main orchestration
# ─────────────────────────────────────────────────────────────────────────────

def run(dry_run: bool = False, max_entries: int = 20, verbose: bool = False) -> None:
    if verbose:
        logger.setLevel(logging.DEBUG)

    logger.info("=== at-home-speech-therapy knowledge_updater.py starting ===")
    logger.info("Target file: %s", KNOWLEDGE_BRAIN_PATH)

    all_entries: list[dict] = []

    # 1. PubMed
    logger.info("Crawling PubMed...")
    pmids = pubmed_search(PUBMED_QUERY, retmax=PUBMED_MAX_RESULTS)
    if pmids:
        time.sleep(REQUEST_DELAY)
        pubmed_entries = pubmed_fetch_summary(pmids)
        all_entries.extend(pubmed_entries)

    # 2. ASHA and IJLCD RSS feeds
    for feed_name, feed_url in RSS_FEEDS.items():
        logger.info("Crawling RSS: %s", feed_name)
        rss_entries = crawl_rss_feed(feed_name, feed_url)
        all_entries.extend(rss_entries)

    # 3. Hanen Centre HTML
    logger.info("Crawling Hanen Centre articles...")
    hanen_entries = crawl_hanen_articles()
    all_entries.extend(hanen_entries)

    logger.info("Total raw entries collected: %d", len(all_entries))

    # Sort by combined score descending
    scored = sorted(
        all_entries,
        key=lambda e: combined_score(
            e.get("title", ""),
            e.get("abstract", ""),
            e.get("year"),
        ),
        reverse=True,
    )

    # Limit to max_entries
    top_entries = scored[:max_entries]
    logger.info("Top %d entries selected for deduplication and append", len(top_entries))

    # Append to SECOND-KNOWLEDGE-BRAIN.md
    added, skipped = append_entries_to_knowledge_brain(top_entries, dry_run=dry_run)
    logger.info("Run complete — added: %d, skipped: %d", added, skipped)
    logger.info("=== knowledge_updater.py finished ===")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Update SECOND-KNOWLEDGE-BRAIN.md with new pediatric speech therapy research"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print entries that would be added without writing to file",
    )
    parser.add_argument(
        "--max-entries",
        type=int,
        default=20,
        help="Maximum new entries to add per run (default: 20)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug-level logging",
    )
    args = parser.parse_args()
    run(dry_run=args.dry_run, max_entries=args.max_entries, verbose=args.verbose)


if __name__ == "__main__":
    main()
