"""
Repurposer Agent: Content Atomization from Research Vault.

After the main article is written, this agent mines the Research Vault
for spin-off content opportunities. It cross-references discovered data
with CONTENT_TAXONOMY.md to identify viable shorter articles.

Produces: suggestions list + optional auto-drafted articles.
"""

import os
import re
import json
import logging
from datetime import datetime
from dotenv import load_dotenv

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import (
    TAXONOMY_FILE, SOUL_FILE, VAULT_DIR, DRAFTS_DIR, PIPELINE_ROOT
)

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Repurposer - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SPINOFF_DIR = os.path.join(PIPELINE_ROOT, "data", "spinoffs")
os.makedirs(SPINOFF_DIR, exist_ok=True)

# Content types ideal for repurposing (shorter, data-driven formats)
SPINOFF_TYPES = {
    6: {"name": "Fee Audit / Hidden Cost Exposé", "words": "2000-3500", "function": "conversion"},
    12: {"name": "What Is Explainer", "words": "1200-2500", "function": "authority"},
    17: {"name": "Myth-Busting Article", "words": "1500-2500", "function": "authority"},
    21: {"name": "Gold vs X Comparison", "words": "2000-3500", "function": "authority"},
    24: {"name": "Statistics Roundup", "words": "3000-6000", "function": "backlinks"},
    26: {"name": "Historical Analysis", "words": "2500-5000", "function": "backlinks"},
    28: {"name": "Scenario / What-If Analysis", "words": "2000-4000", "function": "authority"},
    31: {"name": "FAQ Hub Page", "words": "2000-5000", "function": "traffic"},
}


class RepurposerAgent:
    """Mines vault data for spin-off content opportunities."""

    def __init__(self):
        self.agent = SwarmAgent("Repurposer")
        self.taxonomy_content = self._load_file(TAXONOMY_FILE)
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

    def load_vault(self, date=None):
        """Load a vault file for a specific date (defaults to today)."""
        target_date = date or datetime.now().strftime("%Y-%m-%d")
        vault_path = os.path.join(VAULT_DIR, f"{target_date}_research_vault.md")

        if not os.path.exists(vault_path):
            logger.warning(f"No vault file found for {target_date}")
            return None

        with open(vault_path, "r") as f:
            return f.read()

    def suggest_spinoffs(self, vault_content, main_article_title="", num_suggestions=7):
        """
        Analyze vault data and suggest spin-off articles.
        
        Args:
            vault_content: Full text of the vault file
            main_article_title: Title of the main article (to avoid cannibalization)
            num_suggestions: How many spin-offs to suggest
        
        Returns:
            List of spin-off suggestions with metadata
        """
        spinoff_types_desc = json.dumps(SPINOFF_TYPES, indent=2)

        prompt = f"""You are the Content Repurposer for MindYourMacro.com.

YOUR MISSION: Mine the following research vault data and identify {num_suggestions} spin-off articles 
that can be written WITHOUT additional research — using only the data already collected.

RESEARCH VAULT DATA:
{vault_content[:15000]}

MAIN ARTICLE ALREADY WRITTEN: "{main_article_title}"
(Do NOT suggest articles that directly compete with this title's keywords)

VIABLE SPIN-OFF CONTENT TYPES:
{spinoff_types_desc}

CONTENT TAXONOMY CONTEXT:
{self.taxonomy_content[:4000]}

RULES:
1. Each spin-off must map to a specific content type from SPINOFF_TYPES.
2. Every suggestion must cite SPECIFIC facts/stats from the vault that would be used.
3. No suggestion should cannibalize the main article's primary keyword.
4. Prioritize content types with high AI Overview potential (explainers, FAQ, stats).
5. Include at least one statistics roundup (#24) if enough data points exist.
6. Include at least one "What Is" explainer (#12) for SEO breadth.

RETURN JSON ONLY:
{{
    "main_article": "{main_article_title}",
    "vault_date": "date from vault",
    "spinoffs": [
        {{
            "priority": 1,
            "content_type_number": 12,
            "content_type_name": "What Is Explainer",
            "title": "What Drives Silver Prices? 7 Key Factors Explained",
            "cluster": "Silver Stacking",
            "word_count_range": "1200-2500",
            "strategic_function": "authority",
            "key_data_from_vault": [
                "59% industrial demand stat",
                "JPM $81/oz forecast",
                "China export restriction data"
            ],
            "target_keywords": ["what drives silver prices", "silver price factors"],
            "rationale": "Why this spin-off is valuable and differentiated from the main article"
        }}
    ]
}}"""

        try:
            response = self.agent.think(prompt, system_message="Content Repurposer. JSON Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            suggestions = json.loads(cleaned)

            # Save suggestions
            suggestions_file = os.path.join(
                SPINOFF_DIR,
                f"spinoffs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            )
            with open(suggestions_file, "w") as f:
                json.dump(suggestions, f, indent=2)
            logger.info(f"Spin-off suggestions saved: {suggestions_file}")

            return suggestions

        except Exception as e:
            logger.error(f"Spin-off suggestion failed: {e}")
            return None

    def draft_spinoff(self, spinoff_data, vault_content):
        """
        Auto-draft a spin-off article using vault data.
        
        Args:
            spinoff_data: One item from the spinoffs list
            vault_content: Full vault text for context
        
        Returns:
            Draft markdown content
        """
        title = spinoff_data.get("title", "Untitled")
        content_type = spinoff_data.get("content_type_name", "Article")
        key_data = spinoff_data.get("key_data_from_vault", [])
        word_range = spinoff_data.get("word_count_range", "1500-2500")

        prompt = f"""You are the Macro Realist writer for MindYourMacro.com.

YOUR IDENTITY & PHILOSOPHY:
{self.soul_content}

TASK: Write a complete "{content_type}" article.

TITLE: {title}
TARGET WORD COUNT: {word_range}

KEY DATA POINTS TO USE:
{json.dumps(key_data, indent=2)}

FULL RESEARCH CONTEXT (from vault):
{vault_content[:12000]}

REQUIREMENTS:
- Apply the Austrian Lens (sound money, hidden taxes, capital misallocation)
- Synthesize data — don't just list facts
- Use specific numbers, dates, and sources from the research
- Structure with clear H2/H3 headings
- Include a 2-4 sentence "Key Takeaway" summary at the top (for AI Overview optimization)
- For "What Is" (#12): Start with a concise 2-4 sentence definition
- For FAQ (#31): Keep individual answers 40-60 words, with expandable details
- For Stats Roundup (#24): Number each statistic, cite source inline
- For Myth-Buster (#17): Use clear Myth/Reality pairs

OUTPUT: Complete article in markdown format. No conversational filler."""

        try:
            draft = self.agent.think(prompt, system_message="Expert Financial Writer — The Macro Realist")

            # Save draft
            from swarm.shared.constants import slugify
            slug = slugify(title)[:60]
            date_str = datetime.now().strftime("%Y-%m-%d")
            draft_filename = f"{date_str}-spinoff-{slug}.md"
            draft_path = os.path.join(SPINOFF_DIR, draft_filename)

            # Add frontmatter
            full_draft = f"""---
layout: post
title: "{title}"
description: "Auto-generated spin-off from Research Vault data"
date: {date_str}
categories: [Macro]
spinoff_type: "{content_type}"
---

{draft}
"""
            with open(draft_path, "w") as f:
                f.write(full_draft)
            logger.info(f"Spin-off draft saved: {draft_path}")

            return {"path": draft_path, "content": full_draft}

        except Exception as e:
            logger.error(f"Spin-off drafting failed for '{title}': {e}")
            return None


def run_repurposer(date=None, main_article="", num_suggestions=7, auto_draft=False):
    """CLI entry point for the Repurposer Agent."""
    repurposer = RepurposerAgent()

    logger.info("=" * 60)
    logger.info("REPURPOSER AGENT — Mining Research Vault")
    logger.info("=" * 60)

    # Load vault
    vault = repurposer.load_vault(date=date)
    if not vault:
        logger.error("No vault data found. Run research first.")
        return

    logger.info(f"Vault loaded: {len(vault)} characters")

    # Generate suggestions
    suggestions = repurposer.suggest_spinoffs(
        vault_content=vault,
        main_article_title=main_article,
        num_suggestions=num_suggestions
    )

    if not suggestions:
        logger.error("Failed to generate suggestions.")
        return

    spinoffs = suggestions.get("spinoffs", [])
    logger.info(f"\n{'='*60}")
    logger.info(f"SPIN-OFF SUGGESTIONS ({len(spinoffs)} articles)")
    logger.info(f"{'='*60}")

    for item in spinoffs:
        logger.info(f"  #{item.get('priority', '?')}: [{item.get('content_type_name', '?')}] {item.get('title', '?')}")
        logger.info(f"      Words: {item.get('word_count_range', '?')} | Function: {item.get('strategic_function', '?')}")

    # Auto-draft if requested
    if auto_draft and spinoffs:
        logger.info(f"\nAuto-drafting top {min(3, len(spinoffs))} spin-offs...")
        for item in spinoffs[:3]:  # Draft top 3
            logger.info(f"  Drafting: {item.get('title', '?')}...")
            result = repurposer.draft_spinoff(item, vault)
            if result:
                logger.info(f"  ✓ Saved: {result['path']}")

    return suggestions


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Repurposer — Mine Vault for Spin-off Content")
    parser.add_argument("--date", type=str, default=None, help="Vault date (YYYY-MM-DD, default=today)")
    parser.add_argument("--main-article", type=str, default="", help="Title of main article (avoid cannibalization)")
    parser.add_argument("--suggestions", type=int, default=7, help="Number of spin-offs to suggest")
    parser.add_argument("--auto-draft", action="store_true", help="Auto-draft top 3 spin-offs")
    args = parser.parse_args()

    run_repurposer(
        date=args.date,
        main_article=args.main_article,
        num_suggestions=args.suggestions,
        auto_draft=args.auto_draft
    )
