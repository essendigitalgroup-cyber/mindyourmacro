"""
Inspector Agent — Metadata Validator & Schema Injector

Runs between Statistician → Encoder in the Swarm pipeline.
Validates front matter, injects FAQPage schema, checks for
title uniqueness, and suggests internal links.

This is the quality gate that prevents broken articles from
reaching Publisher.
"""

import os
import re
import json
import yaml
import logging
from datetime import datetime
from glob import glob
from dotenv import load_dotenv

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.constants import (
    DRAFTS_DIR, POSTS_DIR, BRIEFS_DIR,
    REQUIRED_FRONT_MATTER, OPTIONAL_FRONT_MATTER,
    VALID_SUBCATEGORIES, PRIMARY_CATEGORY,
    FILENAME_PATTERN, CATEGORIES, CONTENT_TYPES,
    get_categories,
)

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Inspector - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class InspectorAgent:
    """
    Quality gate agent that validates and enriches drafts before they
    reach the Encoder and Publisher stages.
    """

    def __init__(self):
        self.issues = []  # Collects validation issues per draft

    # ──────────────────────────────────────────────
    # 1. FRONT MATTER VALIDATION
    # ──────────────────────────────────────────────

    def _parse_front_matter(self, content):
        """Extracts YAML front matter and body from a draft."""
        match = re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)', content, re.DOTALL)
        if not match:
            return None, content
        try:
            front = yaml.safe_load(match.group(1))
            body = match.group(2)
            return front, body
        except yaml.YAMLError as e:
            logger.error(f"YAML parse error: {e}")
            return None, content

    def _rebuild_content(self, front_matter, body):
        """Reconstructs the full file content from front matter dict + body."""
        # Custom YAML dump to preserve formatting
        fm_lines = ["---"]
        for key, value in front_matter.items():
            if key == "faq_schema":
                # JSON-LD goes as a raw string
                fm_lines.append(f"{key}: '{json.dumps(value)}'")
            elif isinstance(value, list):
                fm_lines.append(f"{key}: [{', '.join(str(v) for v in value)}]")
            elif isinstance(value, bool):
                fm_lines.append(f"{key}: {'true' if value else 'false'}")
            elif isinstance(value, str) and ('"' in value or ':' in value or "'" in value):
                fm_lines.append(f'{key}: "{value}"')
            else:
                fm_lines.append(f"{key}: {value}")
        fm_lines.append("---")
        return "\n".join(fm_lines) + "\n\n" + body

    def validate_front_matter(self, front_matter, draft_name):
        """Checks that all required fields are present and valid."""
        if front_matter is None:
            self.issues.append(f"[{draft_name}] CRITICAL: No front matter found.")
            return False

        valid = True

        # Check required fields
        for field in REQUIRED_FRONT_MATTER:
            if field not in front_matter or not front_matter[field]:
                self.issues.append(f"[{draft_name}] MISSING required field: '{field}'")
                valid = False

        # Validate layout
        if front_matter.get("layout") and front_matter["layout"] != "post":
            self.issues.append(f"[{draft_name}] INVALID layout: '{front_matter['layout']}' (expected 'post')")
            valid = False

        # Validate categories
        cats = front_matter.get("categories", [])
        if isinstance(cats, str):
            cats = [c.strip() for c in cats.strip("[]").split(",")]

        if len(cats) < 2:
            self.issues.append(f"[{draft_name}] Categories must be [Macro, SubCategory], got: {cats}")
            valid = False
        elif cats[0] != PRIMARY_CATEGORY:
            self.issues.append(f"[{draft_name}] First category must be '{PRIMARY_CATEGORY}', got: '{cats[0]}'")
            valid = False
        elif len(cats) >= 2 and cats[1] not in VALID_SUBCATEGORIES:
            self.issues.append(f"[{draft_name}] Invalid subcategory: '{cats[1]}'. Must be one of {VALID_SUBCATEGORIES}")
            valid = False

        # Validate date format
        date_val = front_matter.get("date", "")
        if date_val:
            date_str = str(date_val)[:10]
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                self.issues.append(f"[{draft_name}] INVALID date format: '{date_val}' (expected YYYY-MM-DD)")
                valid = False

        # Validate description length
        desc = front_matter.get("description", "")
        if desc and len(str(desc)) > 160:
            self.issues.append(f"[{draft_name}] WARNING: Description is {len(str(desc))} chars (ideal: ≤155)")

        return valid

    # ──────────────────────────────────────────────
    # 2. FAQ SCHEMA INJECTION
    # ──────────────────────────────────────────────

    def extract_faqs(self, body):
        """
        Parses FAQ sections from the article body.
        Looks for ## Frequently Asked Questions or ## FAQ
        Then extracts Q&A pairs (### or **Q:** format).
        """
        # Find FAQ section
        faq_match = re.search(
            r'##\s*(?:Frequently Asked Questions|FAQ)\s*\n(.*?)(?=\n##\s|\Z)',
            body, re.DOTALL | re.IGNORECASE
        )
        if not faq_match:
            return []

        faq_block = faq_match.group(1)
        faqs = []

        # Pattern 1: ### Question \n Answer
        h3_pairs = re.findall(
            r'###\s*(.+?)\s*\n\s*(.*?)(?=\n###|\Z)',
            faq_block, re.DOTALL
        )
        for q, a in h3_pairs:
            q = q.strip().rstrip('?') + '?'
            a = a.strip()
            if q and a:
                faqs.append({"question": q, "answer": a})

        # Pattern 2: **Q:** Question \n A: Answer
        if not faqs:
            bold_pairs = re.findall(
                r'\*\*(?:Q:?\s*)?(.+?)\*\*\s*\n\s*(?:A:?\s*)?(.*?)(?=\n\*\*|\Z)',
                faq_block, re.DOTALL
            )
            for q, a in bold_pairs:
                q = q.strip().rstrip('?') + '?'
                a = a.strip()
                if q and a:
                    faqs.append({"question": q, "answer": a})

        return faqs

    def generate_faq_schema(self, faqs):
        """Generates FAQPage JSON-LD from extracted Q&A pairs."""
        if not faqs:
            return None

        schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": faq["question"],
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": faq["answer"]
                    }
                }
                for faq in faqs
            ]
        }
        return schema

    # ──────────────────────────────────────────────
    # 3. TITLE UNIQUENESS CHECK
    # ──────────────────────────────────────────────

    def check_title_uniqueness(self, title):
        """Checks if a title already exists in _posts/."""
        if not os.path.exists(POSTS_DIR):
            return True  # No posts yet — always unique

        for post_file in glob(os.path.join(POSTS_DIR, "*.md")):
            try:
                with open(post_file, "r") as f:
                    content = f.read()
                fm, _ = self._parse_front_matter(content)
                if fm and fm.get("title", "").lower().strip('"') == title.lower().strip('"'):
                    return False
            except Exception:
                continue
        return True

    # ──────────────────────────────────────────────
    # 4. INTERNAL LINK SUGGESTIONS
    # ──────────────────────────────────────────────

    def suggest_internal_links(self, body, current_title):
        """
        Scans existing _posts/ for topical matches and suggests links.
        Returns a list of (title, url) tuples.
        """
        if not os.path.exists(POSTS_DIR):
            return []

        suggestions = []
        body_lower = body.lower()

        for post_file in glob(os.path.join(POSTS_DIR, "*.md")):
            try:
                with open(post_file, "r") as f:
                    content = f.read()
                fm, _ = self._parse_front_matter(content)
                if not fm:
                    continue

                post_title = fm.get("title", "").strip('"')
                if post_title.lower() == current_title.lower():
                    continue  # Skip self

                # Simple keyword overlap check
                title_words = set(post_title.lower().split()) - {"the", "a", "an", "of", "in", "to", "for", "and", "or", "is"}
                overlap = sum(1 for w in title_words if w in body_lower and len(w) > 3)

                if overlap >= 2:
                    # Build URL from filename
                    basename = os.path.basename(post_file)
                    slug = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', basename).replace('.md', '')
                    cats = fm.get("categories", [])
                    if isinstance(cats, str):
                        cats = [c.strip() for c in cats.strip("[]").split(",")]
                    cat_path = "/".join(c.lower() for c in cats) if cats else ""
                    url = f"/{cat_path}/{slug}/" if cat_path else f"/articles/{slug}/"
                    suggestions.append((post_title, url))

            except Exception:
                continue

        return suggestions[:3]  # Max 3 suggestions

    # ──────────────────────────────────────────────
    # 5. AUTO-FIX: Add 'updated' field
    # ──────────────────────────────────────────────

    def ensure_updated_field(self, front_matter):
        """Adds 'updated' field if missing (for JSON-LD dateModified)."""
        if "updated" not in front_matter:
            front_matter["updated"] = datetime.now().strftime("%Y-%m-%d")
        return front_matter

    # ──────────────────────────────────────────────
    # 6. MAIN RUN LOOP
    # ──────────────────────────────────────────────

    def inspect_draft(self, draft_path):
        """
        Runs all validation and enrichment steps on a single draft.
        Returns (is_valid, enriched_content, report).
        """
        draft_name = os.path.basename(draft_path)
        self.issues = []
        report = {"file": draft_name, "issues": [], "enrichments": []}

        with open(draft_path, "r") as f:
            content = f.read()

        front_matter, body = self._parse_front_matter(content)

        # ── Validation ──
        is_valid = self.validate_front_matter(front_matter, draft_name)

        # ── Title Uniqueness ──
        if front_matter:
            title = front_matter.get("title", "").strip('"')
            if not self.check_title_uniqueness(title):
                self.issues.append(f"[{draft_name}] DUPLICATE title found in _posts/: '{title}'")
                is_valid = False

        # ── Enrichments (only if front matter exists) ──
        if front_matter:
            # Add 'updated' field
            front_matter = self.ensure_updated_field(front_matter)
            report["enrichments"].append("Added 'updated' field")

            # Extract and inject FAQPage schema
            faqs = self.extract_faqs(body)
            if faqs:
                faq_schema = self.generate_faq_schema(faqs)
                front_matter["faq_schema"] = json.dumps(faq_schema)
                report["enrichments"].append(f"Injected FAQPage schema ({len(faqs)} Q&As)")
                logger.info(f"[{draft_name}] Injected FAQPage schema with {len(faqs)} Q&As")

            # Internal link suggestions
            title = front_matter.get("title", "").strip('"')
            links = self.suggest_internal_links(body, title)
            if links:
                link_text = "\n".join([f"- [{t}]({u})" for t, u in links])
                report["enrichments"].append(f"Suggested {len(links)} internal links")
                logger.info(f"[{draft_name}] Internal link suggestions:\n{link_text}")

            # Rebuild the content with enriched front matter
            enriched_content = self._rebuild_content(front_matter, body)
        else:
            enriched_content = content

        report["issues"] = self.issues
        report["is_valid"] = is_valid and len(self.issues) == 0

        return report["is_valid"], enriched_content, report

    def run(self):
        """
        Scans all drafts in DRAFTS_DIR and validates/enriches each one.
        Writes enriched drafts back in place. Logs a summary report.
        """
        if not os.path.exists(DRAFTS_DIR):
            logger.warning("No drafts directory found.")
            return

        draft_files = [f for f in os.listdir(DRAFTS_DIR) if f.endswith(".md")]

        if not draft_files:
            logger.warning("No drafts to inspect.")
            return

        total = len(draft_files)
        passed = 0
        failed = 0
        reports = []

        for draft_file in draft_files:
            draft_path = os.path.join(DRAFTS_DIR, draft_file)
            is_valid, enriched_content, report = self.inspect_draft(draft_path)

            if is_valid:
                # Write enriched content back
                with open(draft_path, "w") as f:
                    f.write(enriched_content)
                passed += 1
                logger.info(f"✅ {draft_file} — PASSED ({len(report['enrichments'])} enrichments)")
            else:
                failed += 1
                logger.warning(f"❌ {draft_file} — FAILED")
                for issue in report["issues"]:
                    logger.warning(f"   {issue}")

            reports.append(report)

        # Summary
        logger.info(f"\n{'='*50}")
        logger.info(f"INSPECTOR REPORT: {passed}/{total} passed, {failed}/{total} failed")
        logger.info(f"{'='*50}")

        # Save report
        report_path = os.path.join(DRAFTS_DIR, "_inspector_report.json")
        with open(report_path, "w") as f:
            json.dump(reports, f, indent=2)
        logger.info(f"Full report saved to {report_path}")

        return reports


if __name__ == "__main__":
    inspector = InspectorAgent()
    inspector.run()
