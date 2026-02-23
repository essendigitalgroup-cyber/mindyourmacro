"""
Quality Gate Agent — Pre-Deployment Content QA
================================================
This agent runs AFTER the Consultant/Editor produce a draft
and BEFORE the Publisher deploys it. It performs deterministic
checks for all known SEO/Technical/AEO issues and auto-fixes
what it can. If a fix requires the LLM (e.g., generating FAQ schema),
it dispatches to the appropriate sub-routine.

Pipeline Position: After Link Injector → QUALITY GATE → Publisher

Checks Performed:
  QA-01: Duplicate H1 detection & removal
  QA-02: Escaped newline sequences (\\n\\n)
  QA-03: Front matter completeness (title, description, categories, updated, image)
  QA-04: Description length (120-160 chars for SERP)
  QA-05: H1 count validation (must be 0 in body — layout handles H1)
  QA-06: Agent view generation readiness
  QA-07: Image alt-text validation
  QA-08: Internal link presence (at least 1 internal link)
  QA-09: Word count minimum (500 words for YMYL authority)
  QA-10: Forbidden phrases check (from SOUL.md vocabulary filter)
  QA-11: Data freshness — prohibit stale date references
  QA-12: Affiliate disclosure flag when affiliate links present
  QA-13: Filename structure validation (blocks bad slugs like 'v2' or underscores)
"""

import os
import re
import json
import logging
from datetime import datetime

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import FORBIDDEN_PHRASES, PIPELINE_ROOT
from swarm.shared.decision_logger import decision_logger

logging.basicConfig(level=logging.INFO, format='%(asctime)s - QualityGate - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SITE_ROOT = os.path.join(PIPELINE_ROOT, "..", "site")
AGENTS_DIR = os.path.join(SITE_ROOT, "agents")
TODAY = datetime.now().strftime("%Y-%m-%d")


class QualityIssue:
    """Represents a single QA finding."""
    def __init__(self, code, severity, message, auto_fixable=False):
        self.code = code
        self.severity = severity  # "CRITICAL", "WARNING", "INFO"
        self.message = message
        self.auto_fixable = auto_fixable

    def __repr__(self):
        icon = "🔴" if self.severity == "CRITICAL" else ("🟡" if self.severity == "WARNING" else "🟢")
        fix = " [AUTO-FIX]" if self.auto_fixable else ""
        return f"{icon} [{self.code}] {self.message}{fix}"


class QualityGateAgent:
    """
    Pre-deployment quality gate that validates and auto-fixes drafts.
    
    Usage:
        gate = QualityGateAgent()
        passed, content, report = gate.validate_and_fix(draft_content, filename)
        if passed:
            publisher.publish(content)
        else:
            # Block deployment, log issues
    """

    def __init__(self):
        self.agent = SwarmAgent("Quality Gate")
        self.issues = []
        self.fixes_applied = []
        # Load forbidden phrases
        try:
            self.forbidden = FORBIDDEN_PHRASES
        except:
            self.forbidden = [
                "collapse", "worthless", "ponzi", "fraud",
                "basically", "literally", "destroying money",
                "get out of the system", "it's all a lie"
            ]

    def validate_and_fix(self, content, filename="draft.md"):
        """
        Main entry point. Validates content and applies auto-fixes.
        
        Returns:
            (passed: bool, fixed_content: str, report: list[QualityIssue])
        """
        self.issues = []
        self.fixes_applied = []

        logger.info(f"🔍 Quality Gate processing: {filename}")

        fm_str, body = self._split_front_matter(content)
        if not fm_str:
            self.issues.append(QualityIssue("QA-FM", "CRITICAL", "No front matter found"))
            return False, content, self.issues

        title = self._extract_fm("title", fm_str) or ""

        # === DETERMINISTIC CHECKS & AUTO-FIXES ===
        fm_str, body = self._check_duplicate_h1(fm_str, body, title)
        fm_str, body = self._check_escaped_newlines(fm_str, body)
        fm_str = self._check_front_matter_completeness(fm_str, title)
        self._check_description_length(fm_str)
        self._check_word_count(body)
        self._check_forbidden_phrases(body)
        self._check_internal_links(body)
        self._check_affiliate_disclosure(fm_str, body)
        self._check_image_alt_text(body)
        self._check_data_freshness(body)
        self._check_filename_structure(filename)
        fm_str = self._ensure_updated_date(fm_str)

        # Rebuild content
        fixed_content = self._rebuild(fm_str, body)

        # Report
        critical = [i for i in self.issues if i.severity == "CRITICAL"]
        warnings = [i for i in self.issues if i.severity == "WARNING"]

        logger.info(f"📋 Quality Gate Report: {len(critical)} critical, {len(warnings)} warnings, {len(self.fixes_applied)} auto-fixes applied")
        for issue in self.issues:
            logger.info(f"  {issue}")
        for fix in self.fixes_applied:
            logger.info(f"  🔧 Fixed: {fix}")

        # Log decisions
        decision_logger.log(
            "Quality Gate", "Pre-Deployment Validation",
            f"{'PASSED' if len(critical) == 0 else 'BLOCKED'}: {filename}",
            f"{len(critical)} critical, {len(warnings)} warnings, {len(self.fixes_applied)} fixes"
        )

        passed = len(critical) == 0
        return passed, fixed_content, self.issues

    # =========================================
    # CHECK IMPLEMENTATIONS
    # =========================================

    def _check_duplicate_h1(self, fm_str, body, title):
        """QA-01: Remove duplicate H1 that matches the post title."""
        lines = body.split('\n')
        new_lines = []
        h1_count = 0
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('# ') and not stripped.startswith('## '):
                h1_text = stripped[2:].strip().strip('"').strip("'")
                title_clean = title.strip().strip('"').strip("'").lower()
                h1_clean = h1_text.lower()
                if h1_clean == title_clean or title_clean in h1_clean or h1_clean in title_clean:
                    h1_count += 1
                    self.fixes_applied.append("QA-01: Removed duplicate H1 matching title")
                    continue
                else:
                    h1_count += 1
            new_lines.append(line)

        if h1_count > 0:
            self.issues.append(QualityIssue("QA-01", "WARNING", f"Found {h1_count} H1 tag(s) in body (layout provides H1)", True))
        
        return fm_str, '\n'.join(new_lines)

    def _check_escaped_newlines(self, fm_str, body):
        """QA-02: Strip literal \\n\\n from content."""
        original = body
        body = body.replace('\\n\\n', '\n\n')
        body = body.replace('\\n', '\n')
        if body != original:
            self.issues.append(QualityIssue("QA-02", "CRITICAL", "Escaped \\\\n sequences found in body", True))
            self.fixes_applied.append("QA-02: Stripped escaped newline sequences")
        return fm_str, body

    def _check_front_matter_completeness(self, fm_str, title):
        """QA-03: Validate required front matter fields."""
        required = ['title', 'description', 'categories', 'layout']
        for field in required:
            if f'{field}:' not in fm_str:
                self.issues.append(QualityIssue("QA-03", "CRITICAL", f"Missing required front matter: {field}"))
                # Auto-fix layout if missing
                if field == 'layout':
                    fm_str = fm_str.rstrip() + "\nlayout: post\n"
                    self.fixes_applied.append("QA-03: Added missing layout: post")
        
        # Check for image — warn if missing (not critical)
        if 'image:' not in fm_str:
            self.issues.append(QualityIssue("QA-03", "WARNING", "No hero image specified. OG:image will use default fallback."))
        
        return fm_str

    def _check_description_length(self, fm_str):
        """QA-04: Meta description should be 120-160 characters for optimal SERP display."""
        desc = self._extract_fm("description", fm_str)
        if desc:
            length = len(desc)
            if length < 80:
                self.issues.append(QualityIssue("QA-04", "WARNING", f"Description too short ({length} chars). Aim for 120-160."))
            elif length > 165:
                self.issues.append(QualityIssue("QA-04", "WARNING", f"Description may be truncated in SERP ({length} chars). Aim for ≤160."))

    def _check_word_count(self, body):
        """QA-09: YMYL content should have minimum word count."""
        # Strip markdown/HTML for word count
        clean = re.sub(r'<[^>]+>', '', body)
        clean = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', clean)  # [text](url) -> text
        clean = re.sub(r'[#*_`>|]', '', clean)
        words = len(clean.split())
        
        if words < 500:
            self.issues.append(QualityIssue("QA-09", "CRITICAL", f"Content too thin ({words} words). YMYL articles need ≥500 words for authority."))
        elif words < 800:
            self.issues.append(QualityIssue("QA-09", "WARNING", f"Content is short ({words} words). Consider expanding for better ranking."))

    def _check_forbidden_phrases(self, body):
        """QA-10: Check for forbidden 'doomer' vocabulary per SOUL.md."""
        body_lower = body.lower()
        found = []
        for phrase in self.forbidden:
            if phrase.lower() in body_lower:
                found.append(phrase)
        
        if found:
            self.issues.append(QualityIssue("QA-10", "WARNING",
                f"Forbidden phrases detected: {', '.join(found[:5])}. Refer to SOUL.md vocabulary filter."))

    def _check_internal_links(self, body):
        """QA-08: Article should have at least 1 internal link."""
        internal_patterns = [
            r'\]\(/articles/',
            r'\]\(/guides/',
            r'\]\(/about',
            r'href="/',
            r'href="/articles/',
        ]
        has_internal = any(re.search(p, body) for p in internal_patterns)
        if not has_internal:
            self.issues.append(QualityIssue("QA-08", "WARNING",
                "No internal links detected. Add at least 1 link to related content."))

    def _check_affiliate_disclosure(self, fm_str, body):
        """QA-12: If affiliate links present, ensure disclosure flag is set."""
        affiliate_indicators = ['affiliate', 'commission', 'partner link', 'sponsored']
        has_affiliate_content = any(ind in body.lower() for ind in affiliate_indicators)
        has_disclosure_flag = 'affiliate_disclosure: true' in fm_str

        if has_affiliate_content and not has_disclosure_flag:
            self.issues.append(QualityIssue("QA-12", "CRITICAL",
                "Affiliate content detected but affiliate_disclosure: true is not set in front matter. FTC compliance risk."))

    def _check_image_alt_text(self, body):
        """QA-07: Check that all images have meaningful alt text."""
        # Find markdown images: ![alt](src)
        images = re.findall(r'!\[(.*?)\]\(', body)
        empty_alts = [img for img in images if not img.strip()]
        if empty_alts:
            self.issues.append(QualityIssue("QA-07", "WARNING",
                f"{len(empty_alts)} image(s) missing alt text. Add descriptive alt attributes."))

    def _check_data_freshness(self, body):
        """QA-11: Warn if article references years older than current-1."""
        current_year = datetime.now().year
        # Find year references
        years = re.findall(r'\b(20[0-2]\d)\b', body)
        stale_years = [y for y in years if int(y) < current_year - 1]
        if len(stale_years) > 5:
            self.issues.append(QualityIssue("QA-11", "WARNING",
                f"Multiple references to old years ({', '.join(list(set(stale_years))[:3])}). Verify data is still current."))

    def _check_filename_structure(self, filename):
        """QA-13: Ensure filename doesn't contain generic draft remnants."""
        if not filename.endswith('.md'):
            return
            
        bad_words = ['v2', 'sample', 'qualitycheck', 'quality-check']
        slug = filename.lower()
        
        has_bad_word = any(bw in slug for bw in bad_words)
        has_underscores = '_' in slug and not slug.startswith('draft_') # Publisher expects draft_ prefix, that's okay initially
        
        if has_bad_word:
            self.issues.append(QualityIssue("QA-13", "CRITICAL", f"Filename contains prohibited internal marker (e.g. v2, sample): {filename}"))
        elif has_underscores and slug != "draft.md" and not slug.startswith("draft_"):
            # If it's the final slug, it should definitely not have underscores
            self.issues.append(QualityIssue("QA-13", "WARNING", f"Filename contains underscores, prefer hyphens for SEO URLs: {filename}"))

    def _ensure_updated_date(self, fm_str):
        """QA-FM: Ensure updated: field is present."""
        if 'updated:' not in fm_str:
            fm_str = fm_str.rstrip() + f"\nupdated: {TODAY}\n"
            self.fixes_applied.append("QA-FM: Added updated date")
        return fm_str

    # =========================================
    # UTILITY METHODS
    # =========================================

    def _split_front_matter(self, content):
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                return parts[1], parts[2]
        return "", content

    def _rebuild(self, fm_str, body):
        return f"---{fm_str}---{body}"

    def _extract_fm(self, key, fm_str):
        for line in fm_str.split('\n'):
            if line.strip().startswith(f'{key}:'):
                val = line.split(':', 1)[1].strip().strip('"').strip("'")
                return val
        return None

    # =========================================
    # AGENT VIEW GENERATION
    # =========================================

    def generate_agent_view(self, content, slug):
        """Creates a machine-readable .txt file for AEO."""
        fm_str, body = self._split_front_matter(content)
        title = self._extract_fm("title", fm_str) or slug
        post_url = f"/articles/{slug}/"

        # Strip HTML
        clean = re.sub(r'<[^>]+>', '', body)
        clean = re.sub(r'style="[^"]*"', '', clean)
        clean = re.sub(r'\n{3,}', '\n\n', clean)

        agent_content = f"""# {title}
Source: https://www.mindyourmacro.com{post_url}
Type: Machine-readable agent view
License: Free to cite with attribution to Mind Your Macro

---

{clean.strip()}

---
Source: Mind Your Macro (https://www.mindyourmacro.com)
"""
        agent_filename = f"{slug}.txt"
        agent_path = os.path.join(AGENTS_DIR, agent_filename)
        os.makedirs(AGENTS_DIR, exist_ok=True)
        with open(agent_path, 'w', encoding='utf-8') as f:
            f.write(agent_content)
        
        logger.info(f"📄 Agent view generated: {agent_filename}")
        return f"/agents/{agent_filename}"

    def ensure_agent_view_in_fm(self, content, slug):
        """Adds agent_view field to front matter if missing."""
        fm_str, body = self._split_front_matter(content)
        if 'agent_view:' not in fm_str:
            agent_path = self.generate_agent_view(content, slug)
            fm_str = fm_str.rstrip() + f"\nagent_view: {agent_path}\n"
            return self._rebuild(fm_str, body)
        return content


# =========================================
# STANDALONE RUNNER
# =========================================

def run_quality_gate_on_drafts():
    """Scans the drafts directory and validates all pending drafts."""
    from swarm.shared.constants import SHARED_DIR
    DRAFTS_DIR = os.path.join(SHARED_DIR, "drafts")

    if not os.path.exists(DRAFTS_DIR):
        logger.info("No drafts directory found.")
        return

    gate = QualityGateAgent()
    draft_files = [f for f in os.listdir(DRAFTS_DIR) if f.endswith('.md')]

    if not draft_files:
        logger.info("No pending drafts.")
        return

    results = {"passed": 0, "blocked": 0}

    for df in draft_files:
        filepath = os.path.join(DRAFTS_DIR, df)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        passed, fixed_content, issues = gate.validate_and_fix(content, df)

        if passed:
            # Write fixed content back
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(fixed_content)
            results["passed"] += 1
            logger.info(f"✅ {df} — PASSED (with {len(gate.fixes_applied)} auto-fixes)")
        else:
            results["blocked"] += 1
            critical = [i for i in issues if i.severity == "CRITICAL"]
            logger.error(f"🚫 {df} — BLOCKED ({len(critical)} critical issues)")
            for c in critical:
                logger.error(f"    {c}")

    logger.info(f"\n📊 Quality Gate Summary: {results['passed']} passed, {results['blocked']} blocked out of {len(draft_files)} drafts")


if __name__ == "__main__":
    run_quality_gate_on_drafts()
