import os
import argparse
import sys
import logging
import json
import re
from datetime import datetime

# Adjust path to find swarm package
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from swarm.researcher.researcher import ResearcherAgent
from swarm.consultant.consultant import ConsultantAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - StrategicDeepDive - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

REPORTS_DIR = os.path.join(os.path.dirname(__file__), '../reports')

def run_deep_dive(topic, analysis_type='market'):
    logger.info(f"Initiating {analysis_type.title()} Deep Dive for: {topic}")
    
    researcher = ResearcherAgent()
    consultant = ConsultantAgent()
    
    # ---------------------------------------------------------
    # Phase 1: Initial Broad Research (for Outline)
    # ---------------------------------------------------------
    logger.info("Phase 1: Initial Broad Research...")
    research_data = researcher.conduct_market_research(topic)
    if not research_data:
        logger.error("Initial research failed. Aborting.")
        return
    
    initial_context = research_data['raw_context']
    logger.info(f"Initial context gathered: {len(initial_context)} chars")

    all_sources = set(research_data.get('sources', []))

    # ---------------------------------------------------------
    # Phase 2: Outline Generation
    # ---------------------------------------------------------
    logger.info("Phase 2: Generating Report Outline...")
    outline = consultant.generate_report_outline(topic, initial_context)
    
    # Fallback logic
    if not outline or 'sections' not in outline:
        logger.error("Failed to generate outline. Falling back to single-shot analysis.")
        if analysis_type == 'economic':
            content = consultant.analyze_economic_conditions(topic, initial_context)
        else:
            content = consultant.analyze_market_health(topic, initial_context)
        save_report(topic, analysis_type, content, list(all_sources), recursive=False)
        return

    logger.info(f"Outline generated with {len(outline['sections'])} sections.")

    # ---------------------------------------------------------
    # Phase 3: Recursive Research & Writing
    # ---------------------------------------------------------
    logger.info("Phase 3: Recursive Research & Writing...")
    
    full_report_content = "" 
    
    for section in outline['sections']:
        section_title = section['title']
        # section_desc = section.get('description', '') # Unused variable
        
        logger.info(f"Processing Section: {section_title}")
        
        # 3a. Targeted Research
        section_context = researcher.research_section(topic, section_title)
        
        # Extract sources from context
        found_urls = re.findall(r"SOURCE: (https?://[^\s]+)", section_context)
        all_sources.update(found_urls)
        
        # 3b. Write Section
        section_content = consultant.write_report_section(topic, section, section_context)
        
        if section_content:
            full_report_content += f"\n\n{section_content}\n"
        else:
            logger.warning(f"Failed to generate content for {section_title}")

    # ---------------------------------------------------------
    # Phase 4: Compilation & Saving
    # ---------------------------------------------------------
    logger.info("Phase 4: Compiling Report...")
    
    # Add Intro/Outro wrappers
    final_output = f"# Strategic Report: {topic}\n"
    final_output += f"Date: {datetime.now().strftime('%Y-%m-%d')}\n"
    final_output += f"Type: {analysis_type.title()} Recursive Deep Dive\n\n"
    final_output += "## Executive Summary\n"
    final_output += f"(Generated via recursive analysis of {len(outline['sections'])} strategic vectors.)\n"
    final_output += full_report_content
    final_output += "\n\n---\n## Conclusion\n"
    final_output += "This report was generated using a multi-step recursive AI agent workflow, aggregating data from multiple targeted searches to provide depth beyond standard summaries.\n"
    
    save_report(topic, analysis_type, final_output, list(all_sources), recursive=True)

def save_report(topic, analysis_type, content, sources, recursive=True):
    if not os.path.exists(REPORTS_DIR):
        os.makedirs(REPORTS_DIR)
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    clean_topic = topic.replace(" ", "_").lower()
    prefix = "recursive_" if recursive else ""
    filename = f"{prefix}{analysis_type}_report_{clean_topic}_{timestamp}.md"
    filepath = os.path.join(REPORTS_DIR, filename)
    
    with open(filepath, "w") as f:
        f.write(content)
        f.write("\n\n---\n## Key Sources\n")
        if sources:
            for url in sorted(sources):
                f.write(f"- {url}\n")
            
    logger.info(f"Report saved to: {filepath}")
    print(f"Report generated: {filepath}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Run a Strategic Deep Dive Analysis')
    parser.add_argument('topic', help='The market, industry, or company to analyze (e.g. "Gold IRA Companies")')
    parser.add_argument('--type', choices=['market', 'economic', 'advisory', 'competitive'], default='market', help='Type of analysis to perform')
    args = parser.parse_args()
    
    run_deep_dive(args.topic, args.type)
