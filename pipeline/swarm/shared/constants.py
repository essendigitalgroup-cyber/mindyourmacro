"""
Canonical constants for the Mind Your Macro swarm.

ALL agents should import from here instead of hardcoding values.
This is the single source of truth for taxonomy, content types,
front matter schema, and editorial constraints.
"""

# ──────────────────────────────────────────────
# Category Taxonomy
# ──────────────────────────────────────────────
# Every post gets [Macro, <SubCategory>].
# SubCategory MUST be one of these values (Title Case).

CATEGORIES = {
    "PILLAR": "Guide",
    "EDITORIAL": "Editorial",
    "DATA": "Data",
    "NEWS": "News",
}

VALID_SUBCATEGORIES = list(CATEGORIES.values())  # ["Guide", "Editorial", "Data", "News"]
PRIMARY_CATEGORY = "Macro"

# ──────────────────────────────────────────────
# Content Types (used by Strategist → Orion)
# ──────────────────────────────────────────────

CONTENT_TYPES = ["NEWS", "PILLAR", "EDITORIAL", "DATA"]

# ──────────────────────────────────────────────
# Front Matter Schema
# ──────────────────────────────────────────────
# Required fields for every post's YAML front matter.

REQUIRED_FRONT_MATTER = [
    "layout",       # Always "post"
    "title",        # Article title (quoted string)
    "description",  # 1-2 sentence summary, unique from title
    "date",         # YYYY-MM-DD
    "categories",   # [Macro, <SubCategory>]
]

OPTIONAL_FRONT_MATTER = [
    "featured",              # true/false
    "affiliate_disclosure",  # true/false
    "agent_view",            # /agents/<filename>.txt
    "tags",                  # [tag1, tag2]
    "updated",               # YYYY-MM-DD (for JSON-LD dateModified)
]

# ──────────────────────────────────────────────
# Anti-Slop: Forbidden Phrases
# ──────────────────────────────────────────────
# Orion's _clean_output should strip these patterns.

FORBIDDEN_PHRASES = [
    "In an era of",
    "In today's digital landscape",
    "Let's delve into",
    "In conclusion",
    "It is important to note",
    "Unlock the potential",
    "In the ever-evolving",
    "Without further ado",
    "It's worth noting",
    "At the end of the day",
]

# ──────────────────────────────────────────────
# Filename Convention
# ──────────────────────────────────────────────
# YYYY-MM-DD-kebab-case-slug.md
# - Strictly lowercase
# - Hyphens only (no underscores or spaces)
# - Standard ISO 8601 date

FILENAME_PATTERN = r"^\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$"

# ──────────────────────────────────────────────
# Paths (separated: site/ = public, pipeline/ = internal)
# ──────────────────────────────────────────────

import os

# pipeline/swarm/shared/constants.py → 3 levels up = repo root
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
SITE_ROOT = os.path.join(REPO_ROOT, "site")
PIPELINE_ROOT = os.path.join(REPO_ROOT, "pipeline")

# Internal pipeline directories (NEVER deployed)
DATA_DIR = os.path.join(PIPELINE_ROOT, "data")
SHARED_DIR = os.path.join(DATA_DIR, "shared")
BRIEFS_DIR = os.path.join(SHARED_DIR, "briefs")
DRAFTS_DIR = os.path.join(SHARED_DIR, "drafts")
RESEARCH_DIR = os.path.join(SHARED_DIR, "research")
VAULT_DIR = os.path.join(DATA_DIR, "vault")
AGENT_VIEWS_DIR = os.path.join(SHARED_DIR, "agent_views")
SOUL_FILE = os.path.join(PIPELINE_ROOT, "docs", "SOUL.md")
TAXONOMY_FILE = os.path.join(PIPELINE_ROOT, "docs", "CONTENT_TAXONOMY.md")
SEED_TOPICS_FILE = os.path.join(SHARED_DIR, "seed_topics.json")
REPORTS_DIR = os.path.join(PIPELINE_ROOT, "reports")

# Public site directories (deployed via Jekyll)
POSTS_DIR = os.path.join(SITE_ROOT, "_posts")
AGENTS_PUBLISH_DIR = os.path.join(SITE_ROOT, "agents")


def get_categories(content_type: str) -> list:
    """Returns the canonical [Macro, SubCategory] list for a content type."""
    sub = CATEGORIES.get(content_type.upper(), "Guide")
    return [PRIMARY_CATEGORY, sub]


def slugify(text: str) -> str:
    """Convert text to a clean kebab-case slug."""
    import re
    import urllib.parse
    text = urllib.parse.unquote(text)
    text = text.lower()
    text = text.replace(" ", "-").replace("_", "-")
    text = re.sub(r'[^a-z0-9-]', '', text)
    text = re.sub(r'-+', '-', text).strip('-')
    return text
