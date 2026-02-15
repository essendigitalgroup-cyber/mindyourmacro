"""
Full Content Pipeline Audit
Runs every agent in sequence and captures outputs to a single markdown report.
"""

import os
import sys
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from dotenv import load_dotenv
load_dotenv()

from swarm.shared.constants import PIPELINE_ROOT, VAULT_DIR, TAXONOMY_FILE, POSTS_DIR, SHARED_DIR
from swarm.planner.content_planner import ContentPlanner
from swarm.researcher.researcher import ResearcherAgent
from swarm.consultant.consultant import ConsultantAgent
from swarm.repurposer.repurposer import RepurposerAgent
from swarm.researcher.research_vault import ResearchVault

AUDIT_DIR = os.path.join(PIPELINE_ROOT, "reports")
os.makedirs(AUDIT_DIR, exist_ok=True)

sections = []

def log_section(title, content):
    """Add a section to the audit report."""
    sections.append({"title": title, "content": content})
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    # Print first 200 chars as preview
    preview = str(content)[:200]
    print(preview + ("..." if len(str(content)) > 200 else ""))

def build_report():
    """Assemble all sections into the final markdown audit."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# Content Pipeline Audit Report",
        f"**Generated:** {ts}",
        f"",
        f"This report documents a full end-to-end run of the MindYourMacro content pipeline,",
        f"capturing every agent's output at each stage.",
        f"",
        f"---",
        f"",
    ]

    for i, sec in enumerate(sections, 1):
        lines.append(f"## Stage {i}: {sec['title']}")
        lines.append("")
        content = sec["content"]
        if isinstance(content, dict) or isinstance(content, list):
            lines.append("```json")
            lines.append(json.dumps(content, indent=2, default=str))
            lines.append("```")
        else:
            lines.append(str(content))
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)


# ──────────────────────────────────────────────
# STAGE 1: Content Planner — Gap Matrix
# ──────────────────────────────────────────────
print("\n🔍 STAGE 1: Content Planner — Gap Analysis")
planner = ContentPlanner()

# Quick inventory first
inventory = planner.scan_published_content()
log_section("Content Inventory (Published Posts)", {
    "total_posts": inventory["total_posts"],
    "posts": inventory["posts"]
})

# Gap Matrix
gap_matrix = planner.generate_gap_matrix()
log_section("Gap Matrix (Cluster × Content Type Coverage)", gap_matrix)

# ──────────────────────────────────────────────
# STAGE 2: Content Planner — Daily Plan
# ──────────────────────────────────────────────
print("\n📋 STAGE 2: Content Planner — Daily Content Plan")
content_plan = planner.generate_content_plan(num_articles=5, phase=1)
log_section("Daily Content Plan (Phase 1 — 5 Articles)", content_plan)

# Pick the #1 priority article for the rest of the pipeline
if content_plan and content_plan.get("plan"):
    chosen = content_plan["plan"][0]
    chosen_topic = chosen.get("title", "Silver Investment: What Drives Prices")
    chosen_type = chosen.get("content_type_name", "Pillar Guide")
else:
    chosen_topic = "What Drives Silver Prices: A Macro Analysis"
    chosen_type = "Explainer (#12)"
    chosen = {"title": chosen_topic, "content_type_name": chosen_type}

log_section("Selected Article for Pipeline Run", {
    "title": chosen_topic,
    "content_type": chosen_type,
    "selection_reason": "Highest priority from Content Planner"
})

# ──────────────────────────────────────────────
# STAGE 3: Researcher — Gather Data + Vault
# ──────────────────────────────────────────────
print("\n🔬 STAGE 3: Researcher — Market Research + Vault Storage")
researcher = ResearcherAgent()
research_data = researcher.conduct_market_research(chosen_topic)

if research_data:
    log_section("Researcher Output", {
        "topic": research_data.get("topic"),
        "sources_found": len(research_data.get("sources", [])),
        "sources": research_data.get("sources", []),
        "context_length": len(research_data.get("raw_context", "")),
        "search_result_count": len(research_data.get("search_results", [])),
        "search_titles": [r.get("title", "") for r in research_data.get("search_results", [])]
    })
else:
    log_section("Researcher Output", "ERROR: Research failed")

# ──────────────────────────────────────────────
# STAGE 4: Research Vault — Verify Storage
# ──────────────────────────────────────────────
print("\n🗄️ STAGE 4: Research Vault — Verifying Persistent Storage")
vault = ResearchVault()
vault_content = vault.get_today_vault()
vault_sessions = vault.get_vault_sessions()

# Show vault stats (not the raw multi-thousand char dump)
vault_preview = vault_content[:3000] if vault_content else "EMPTY — vault not populated"
log_section("Research Vault Status", {
    "vault_file": vault.vault_file,
    "total_characters": len(vault_content),
    "sessions_today": vault_sessions,
    "preview": "See below"
})

# Add the actual vault content preview separately
log_section("Research Vault Content (Preview)", vault_preview)

# ──────────────────────────────────────────────
# STAGE 5: Consultant — Generate Outline
# ──────────────────────────────────────────────
print("\n✍️ STAGE 5: Consultant — Report Outline")
consultant = ConsultantAgent()
raw_context = research_data.get("raw_context", "") if research_data else ""
outline = consultant.generate_report_outline(chosen_topic, raw_context)
log_section("Consultant: Report Outline", outline)

# ──────────────────────────────────────────────
# STAGE 6: Recursive Research + Writing (2 sections)
# ──────────────────────────────────────────────
print("\n📝 STAGE 6: Recursive Research & Writing")

if outline and outline.get("sections"):
    # Write first 2 sections to demonstrate the loop (saves time/tokens)
    demo_sections = outline["sections"][:2]
    written_sections = []

    for i, sec in enumerate(demo_sections):
        print(f"  → Section {i+1}: {sec['title']}")
        
        # Research for this section
        section_context = researcher.research_section(chosen_topic, sec["title"])
        
        # Write the section
        section_content = consultant.write_report_section(chosen_topic, sec, section_context)
        
        written_sections.append({
            "title": sec["title"],
            "description": sec["description"],
            "research_context_length": len(section_context),
            "written_content": section_content
        })

    log_section("Written Sections (2 of " + str(len(outline['sections'])) + " — demo)", written_sections)
else:
    log_section("Written Sections", "ERROR: No outline generated")
    written_sections = []

# ──────────────────────────────────────────────
# STAGE 7: Compile Final Article
# ──────────────────────────────────────────────
print("\n📄 STAGE 7: Final Article Compilation")

article_parts = [f"# {chosen_topic}\n"]
article_parts.append(f"*Content Type: {chosen_type}*\n")
article_parts.append("---\n")

if written_sections:
    for ws in written_sections:
        article_parts.append(f"\n## {ws['title']}\n")
        article_parts.append(ws.get("written_content", ""))
        article_parts.append("\n")

    # Note about remaining sections
    if outline and len(outline.get("sections", [])) > 2:
        remaining = len(outline["sections"]) - 2
        article_parts.append(f"\n---\n*[{remaining} additional sections would be written in a full run]*\n")

final_article = "\n".join(article_parts)
log_section("Final Compiled Article", final_article)

# ──────────────────────────────────────────────
# STAGE 8: Repurposer — Spin-off Suggestions
# ──────────────────────────────────────────────
print("\n♻️ STAGE 8: Repurposer — Derivative Article Suggestions")
repurposer = RepurposerAgent()

# Reload vault (now has section research too)
vault_content_updated = vault.get_today_vault()

spinoff_suggestions = repurposer.suggest_spinoffs(
    vault_content=vault_content_updated,
    main_article_title=chosen_topic,
    num_suggestions=7
)
log_section("Repurposer: Derivative Article Suggestions", spinoff_suggestions)

# ──────────────────────────────────────────────
# BUILD AND SAVE THE AUDIT REPORT
# ──────────────────────────────────────────────
print("\n📊 Building final audit report...")
report = build_report()

audit_file = os.path.join(AUDIT_DIR, f"pipeline_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md")
with open(audit_file, "w") as f:
    f.write(report)

print(f"\n✅ AUDIT COMPLETE")
print(f"📄 Report saved: {audit_file}")
print(f"📊 Total stages: {len(sections)}")
print(f"📝 Report size: {len(report):,} characters")
