"""
Content Planner: Taxonomy-Aware Content Strategy Agent.

Reads CONTENT_TAXONOMY.md, scans existing published content,
cross-references with SEO gaps from scout_gaps.json,
and produces a prioritized daily content plan.

This is the "brain" that decides WHAT to write and WHY.
"""

import os
import re
import json
import logging
import glob
from datetime import datetime
from dotenv import load_dotenv

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import (
    TAXONOMY_FILE, POSTS_DIR, SHARED_DIR, REPORTS_DIR,
    VAULT_DIR, SOUL_FILE, PIPELINE_ROOT
)

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Planner - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PLANS_DIR = os.path.join(PIPELINE_ROOT, "data", "plans")
os.makedirs(PLANS_DIR, exist_ok=True)

# The 7 SEO clusters from CONTENT_TAXONOMY.md
CLUSTERS = [
    "Gold IRAs",
    "Physical Gold Buying",
    "Inflation Hedging",
    "Silver Stacking",
    "Central Bank Policy",
    "Crypto IRAs",
    "Market Commentary",
]

# Content types grouped by strategic function (from taxonomy)
CONTENT_TYPE_MAP = {
    "conversion": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    "authority": [11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22],
    "traffic_backlinks": [23, 24, 25, 26, 27, 28, 29, 30, 31, 32],
    "database_reference": [33, 34, 35, 36, 37, 38],
    "recurring": [39, 40, 41, 42, 43, 44, 45, 46, 47],
}

# Phase priorities from taxonomy (what to build first for a new site)
PHASE_PRIORITY = {
    1: [11, 12, 13, 31, 8],       # Phase 1 (months 1-3): Foundations
    2: [1, 2, 3, 6, 4],           # Phase 2 (months 3-6): Conversion
    3: [7, 23, 33, 34, 15, 43],   # Phase 3 (months 6-12): Moats
}


class ContentPlanner:
    """Taxonomy-aware content planning agent."""

    def __init__(self):
        self.agent = SwarmAgent("Content Planner")
        self.taxonomy_content = self._load_taxonomy()
        self.soul_content = self._load_file(SOUL_FILE)

    def _load_file(self, path):
        """Load a text file safely."""
        try:
            if os.path.exists(path):
                with open(path, "r") as f:
                    return f.read()
        except Exception as e:
            logger.warning(f"Could not load {path}: {e}")
        return ""

    def _load_taxonomy(self):
        """Load CONTENT_TAXONOMY.md."""
        content = self._load_file(TAXONOMY_FILE)
        if not content:
            logger.error("CONTENT_TAXONOMY.md not found! Planner cannot function.")
        return content

    def scan_published_content(self):
        """
        Scan _posts/ and categorize existing content by cluster and type.
        Returns a dict of what we already have.
        """
        inventory = {
            "total_posts": 0,
            "posts": [],
            "clusters_covered": set(),
            "estimated_types": [],
        }

        if not os.path.exists(POSTS_DIR):
            return inventory

        for filename in sorted(os.listdir(POSTS_DIR)):
            if not filename.endswith(".md"):
                continue

            filepath = os.path.join(POSTS_DIR, filename)
            with open(filepath, "r") as f:
                content = f.read()

            # Extract frontmatter
            title = ""
            categories = []
            fm_match = re.search(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
            if fm_match:
                fm = fm_match.group(1)
                title_match = re.search(r'title:\s*["\']?(.+?)["\']?\s*$', fm, re.MULTILINE)
                if title_match:
                    title = title_match.group(1)
                cat_match = re.search(r'categories:\s*\[(.+?)\]', fm)
                if cat_match:
                    categories = [c.strip() for c in cat_match.group(1).split(',')]

            # Word count
            body = content.split('---', 2)[-1] if '---' in content else content
            word_count = len(body.split())

            inventory["posts"].append({
                "filename": filename,
                "title": title,
                "categories": categories,
                "word_count": word_count,
            })
            inventory["total_posts"] += 1

        return inventory

    def load_seo_gaps(self):
        """Load SEO gaps from scout_gaps.json."""
        gaps_file = os.path.join(SHARED_DIR, "scout_gaps.json")
        if os.path.exists(gaps_file):
            with open(gaps_file, "r") as f:
                return json.load(f)
        return []

    def check_vault_availability(self):
        """Check what research data is available in the vault."""
        if not os.path.exists(VAULT_DIR):
            return {"dates": [], "sessions": []}

        vault_dates = []
        all_sessions = []
        for f in sorted(os.listdir(VAULT_DIR)):
            if f.endswith("_research_vault.md"):
                date = f.replace("_research_vault.md", "")
                vault_dates.append(date)

                # Extract session topics
                vault_path = os.path.join(VAULT_DIR, f)
                with open(vault_path, "r") as vf:
                    for line in vf:
                        if line.startswith("## Session:"):
                            match = re.match(r'## Session: (.+?) \(\d{2}:\d{2}:\d{2}\)', line)
                            if match:
                                all_sessions.append({
                                    "date": date,
                                    "topic": match.group(1)
                                })

        return {"dates": vault_dates, "sessions": all_sessions}

    def generate_content_plan(self, num_articles=5, phase=1):
        """
        Generate a prioritized daily content plan using the LLM.
        
        The Planner reads:
        1. CONTENT_TAXONOMY.md (47 content types)
        2. Published posts inventory
        3. SEO gaps from Scout
        4. Vault data availability
        
        And produces a ranked list of articles to write.
        """
        # Gather all inputs
        inventory = self.scan_published_content()
        seo_gaps = self.load_seo_gaps()
        vault_info = self.check_vault_availability()

        # Build the prompt
        published_summary = json.dumps(inventory["posts"], indent=2) if inventory["posts"] else "No articles published yet."
        gap_keywords = [g.get("keyword", "") for g in seo_gaps[:20]]  # Top 20 gaps
        vault_sessions = json.dumps(vault_info["sessions"], indent=2) if vault_info["sessions"] else "No vault data yet."

        prompt = f"""You are the Content Planner for MindYourMacro.com, a precious metals & macro economics site.

YOUR MISSION: Produce a prioritized content plan for {num_articles} articles.

CONTENT TAXONOMY (47 formats across 7 clusters):
{self.taxonomy_content[:8000]}

CURRENT PHASE: Phase {phase} ({"Foundations — pillar guides, explainers, FAQ, tutorials" if phase == 1 else "Conversion — rankings, comparisons, reviews, fee audits" if phase == 2 else "Moats — calculators, data reports, databases, trackers"})

EXISTING PUBLISHED CONTENT:
{published_summary}

SEO GAPS (keywords where Reddit/forums currently rank — opportunities):
{json.dumps(gap_keywords, indent=2)}

RESEARCH VAULT (available data we can reuse):
{vault_sessions}

RULES:
1. Every article MUST map to a specific content type number (#1-47 from taxonomy).
2. Prioritize Phase {phase} content types first: {PHASE_PRIORITY.get(phase, PHASE_PRIORITY[1])}.
3. Ensure cluster diversity (don't write 5 Gold IRA articles — spread across clusters).
4. If vault data exists for a topic, flag it as "research_available: true" — saves API calls.
5. Match SEO gaps to content types where possible.
6. Include expected word count range from the taxonomy.
7. For each article, specify the strategic function: conversion, authority, traffic, or backlinks.

RETURN JSON ONLY:
{{
    "date": "{datetime.now().strftime('%Y-%m-%d')}",
    "phase": {phase},
    "gap_analysis": {{
        "total_published": {inventory['total_posts']},
        "clusters_missing": ["list clusters with zero coverage"],
        "priority_content_types_missing": ["list Phase {phase} types not yet published"]
    }},
    "plan": [
        {{
            "priority": 1,
            "content_type_number": 11,
            "content_type_name": "Ultimate Pillar Guide",
            "cluster": "Silver Stacking",
            "title": "The Ultimate Silver Stacking Guide for 2026",
            "word_count_range": "4000-7000",
            "strategic_function": "authority",
            "seo_gap_match": ["stacking silver or gold"],
            "research_available": true,
            "vault_session": "Silver Price Dynamics",
            "rationale": "Why this article matters RIGHT NOW for the site"
        }}
    ]
}}"""

        try:
            response = self.agent.think(prompt, system_message="Content Strategy Director. JSON Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            plan = json.loads(cleaned)

            # Save the plan
            plan_file = os.path.join(PLANS_DIR, f"content_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
            with open(plan_file, "w") as f:
                json.dump(plan, f, indent=2)
            logger.info(f"Content plan saved to {plan_file}")

            return plan

        except Exception as e:
            logger.error(f"Content plan generation failed: {e}")
            return None

    def generate_gap_matrix(self):
        """
        Build a coverage matrix: clusters × content types.
        Shows what we have and what we're missing.
        """
        inventory = self.scan_published_content()

        prompt = f"""You are a Content Audit Specialist.

Analyze the following published content and classify each article by:
1. Which of the 7 clusters it belongs to: {json.dumps(CLUSTERS)}
2. Which content type (#1-47) it most closely matches

PUBLISHED ARTICLES:
{json.dumps(inventory['posts'], indent=2)}

CONTENT TAXONOMY REFERENCE (first 47 types):
{self.taxonomy_content[:6000]}

RETURN JSON:
{{
    "matrix": {{
        "Gold IRAs": {{"published": [list of content type numbers], "missing_priority": [types needed]}},
        "Physical Gold Buying": {{"published": [], "missing_priority": []}},
        ... for all 7 clusters
    }},
    "coverage_score": "X/47 content types covered",
    "biggest_gaps": ["Top 5 most impactful missing content types with reasoning"]
}}"""

        try:
            response = self.agent.think(prompt, system_message="Content Audit Specialist. JSON Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Gap matrix generation failed: {e}")
            return None


def run_planner(num_articles=5, phase=1):
    """CLI entry point for the Content Planner."""
    planner = ContentPlanner()

    logger.info("=" * 60)
    logger.info(f"CONTENT PLANNER — Phase {phase} — {num_articles} articles")
    logger.info("=" * 60)

    # Step 1: Generate gap matrix
    logger.info("Step 1: Generating gap matrix...")
    matrix = planner.generate_gap_matrix()
    if matrix:
        matrix_file = os.path.join(PLANS_DIR, f"gap_matrix_{datetime.now().strftime('%Y%m%d')}.json")
        with open(matrix_file, "w") as f:
            json.dump(matrix, f, indent=2)
        logger.info(f"Gap matrix saved: {matrix_file}")

    # Step 2: Generate content plan
    logger.info("Step 2: Generating content plan...")
    plan = planner.generate_content_plan(num_articles=num_articles, phase=phase)
    if plan:
        logger.info(f"Plan generated: {len(plan.get('plan', []))} articles queued.")
        for item in plan.get("plan", []):
            logger.info(f"  #{item['priority']}: [{item.get('content_type_name', '?')}] {item.get('title', '?')}")

    return plan


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Content Planner — Taxonomy-Aware Strategy")
    parser.add_argument("--articles", type=int, default=5, help="Number of articles to plan")
    parser.add_argument("--phase", type=int, default=1, choices=[1, 2, 3], help="Site phase (1=Foundation, 2=Conversion, 3=Moats)")
    args = parser.parse_args()

    run_planner(num_articles=args.articles, phase=args.phase)
