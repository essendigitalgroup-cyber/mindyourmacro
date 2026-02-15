import os
import logging
import json
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import SOUL_FILE, DRAFTS_DIR, RESEARCH_DIR, BRIEFS_DIR, get_categories
from swarm.memory.content_context import ContentContext
from datetime import datetime

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Consultant - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ConsultantAgent:
    def __init__(self):
        self.agent = SwarmAgent("Consultant")
        self.context_memory = ContentContext() # Initiative memory
        self.soul_content = ""
        try:
            if os.path.exists(SOUL_FILE):
                with open(SOUL_FILE, "r") as f:
                    self.soul_content = f.read()
        except Exception as e:
            logger.warning(f"Could not load SOUL.md: {e}")
            
    def analyze_market_health(self, industry, context):
        """1/ The Consultant Framework - Report Mode"""
        prompt = f"""
        You are a world-class strategy consultant trained by McKinsey, BCG, and Bain. Act as if you were hired to provide a $300,000 strategic analysis for a client in the {industry} sector.

        Here is your mission:

        1. Analyze the current state of the {industry} market.
        2. Identify key trends, emerging threats, and disruptive innovations.
        3. Map out the top 3-5 competitors and benchmark their business models, strengths, weaknesses, pricing, distribution, and brand positioning.
        4. Use frameworks like SWOT, Porter’s Five Forces, and strategic value chain analysis to assess risks and opportunities.
        5. Provide a strategic brief with actionable insights and recommendations for a hypothetical company entering or growing in this space.

        MARKET INTELLIGENCE CONTEXT:
        {context}

        Output Format: A professional, comprehensive WRITTEN REPORT (not slides). Use clear headings, professional prose, and markdown tables where appropriate.
        - Executive Summary
        - Market Analysis
        - Competitive Landscape
        - Strategic Frameworks (SWOT, Porter's)
        - Recommendations

        Industry: {industry}
        """
        try:
            return self.agent.think(prompt, system_message="World-Class Strategy Consultant")
        except Exception as e:
            logger.error(f"Market analysis failed: {e}")
            return None

    def competitive_deep_dive(self, industry, context):
        """2/ The Competitive Deep Dive - Report Mode"""
        prompt = f"""
        Act like a senior consultant preparing a competitive market analysis report for a $10B strategy client.

        Your task:
        - Analyze the overall landscape of the {industry} industry.
        - Identify and profile 5 major players: their offerings, pricing, differentiation, customer base, and go-to-market strategy.
        - Use comparison matrices to highlight competitive positioning.
        - Reveal where gaps or white space exist in the market.
        - Recommend 3 strategic opportunities for a new player or disruptor to win.

        MARKET INTELLIGENCE CONTEXT:
        {context}

        Output Format: A detailed COMPETITIVE INTELLIGENCE REPORT.
        - Use Markdown tables for comparison matrices.
        - Use professional prose for profiles and analysis.
        - Highlight white space and gaps clearly.

        Industry: {industry}
        """
        try:
            return self.agent.think(prompt, system_message="Senior Strategy Consultant")
        except Exception as e:
            logger.error(f"Deep dive failed: {e}")
            return None

    def strategic_advisory(self, market_focus, context):
        """3/ CEO Strategy Whisperer - Memo Mode"""
        prompt = f"""
        You are a strategic advisor to a startup founder who wants to outsmart McKinsey-level consultants.

        Here’s your assignment:

        - Conduct a deep-dive market analysis on {market_focus}
        - Summarize top industry trends and inflection points in the last 12 months
        - Analyze 3-5 leading competitors using SWOT + pricing + positioning + customer targeting
        - Identify hidden risks (economic, regulatory, technological) in this market
        - Surface opportunities and recommend 3 clear go-to-market plays
    
        MARKET INTELLIGENCE CONTEXT:
        {context}

        Write in the voice of a calm, hyper-logical expert who charges $5,000/hr.
        Output Format: A STRATEGIC ADVISORY MEMO.
        - Subject Line
        - Executive Summary
        - Market & Trend Analysis
        - Competitive Dynamics
        - Risk Assessment
        - The Playbook (Recommendations)

        Market focus: {market_focus}
        """
        try:
            return self.agent.think(prompt, system_message="Strategic Advisor ($5000/hr)")
        except Exception as e:
            logger.error(f"Strategic advisory failed: {e}")
            return None
            
    def analyze_economic_conditions(self, topic, context):
        """4/ Sovereign/Economic Analysis"""
        prompt = f"""
        You are a Chief Economist and Sovereign Analyst (The "Macro Realist").
        
        YOUR IDENTITY & PHILOSOPHY (from SOUL.md):
        {self.soul_content}
        
        Your task: Conduct a comprehensive economic analysis of the {topic}.
        
        Scope:
        1. **Macroeconomic Indicators:** GDP growth, inflation rates (expansion of money supply), currency stability, interest rates relevant to the sector.
        2. **Regulatory & Political Landscape:** Import/export duties, taxes, government policies, geopolitical risks.
        3. **Supply & Demand Dynamics:** Domestic production, import reliance, consumer demand drivers.
        4. **Key Players & Structure:** Market organization.
        5. **Future Outlook:** 12-24 month forecast based on sound money principles.
        
        MARKET INTELLIGENCE CONTEXT:
        {context}
        
        Output Format: A professional ECONOMIC REPORT.
        - Title: "Economic Analysis: {topic}"
        - Executive Summary
        - Macroeconomic Environment
        - Regulatory Analysis
        - Supply/Demand Dynamics
        - Outlook & Forecast
        
        Use professional prose and bullet points for data lists. Apply the "Austrian Lens" to your analysis.
        
        Topic: {topic}
        """
        try:
            return self.agent.think(prompt, system_message="Chief Economist")
        except Exception as e:
            logger.error(f"Economic analysis failed: {e}")
            return None

    def generate_report_outline(self, topic, context):
        """Generates a structured outline for a recursive report."""
        prompt = f"""
        You are an Expert Analyst planning a comprehensive Strategic Report on: {topic}.
        
        CONTEXT:
        {context[:15000]}
        
        TASK:
        Create a detailed outline with 5-7 major sections.
        Focus on: Macro Trends, Supply/Demand, Key Drivers, Regulations, Competitors, Forecast.
        Do NOT include "Introduction" or "References" in the list (we handle those).
        
        RETURN JSON ONLY:
        {{
            "sections": [
                {{ "title": "Section Title", "description": "What detailed questions to answer in this section. Be specific." }},
                ...
            ]
        }}
        """
        try:
            response = self.agent.think(prompt, system_message="Report Planner. JSON Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Outline generation failed: {e}")
            return None

    def write_report_section(self, topic, section_data, research_data, context_memory=None):
        """Writes a single detailed section of the report."""
        
        # Use passed memory or internal memory
        memory = context_memory if context_memory else self.context_memory
        anti_redundancy_prompt = memory.get_anti_redundancy_instructions()
        
        prompt = f"""
        You are an Expert Macro-Economic Analyst (The "Trusted Analyst").
        
        YOUR IDENTITY & PHILOSOPHY (from SOUL.md):
        {self.soul_content}
        
        SECTION: {section_data['title']}
        GOAL: {section_data['description']}
        USER INTENT: {section_data.get('intent', 'Informational')}
        STRATEGIC VOICE: {section_data.get('voice_notes', 'Authoritative')}
        
        RESEARCH DATA FOR THIS SECTION:
        {research_data}
        
        MANDATORY INSTRUCTION:
        - **HYPERLINK EVERY STATISTIC using Markdown:** `[Value](Source URL)`.
        - The `Verified Facts` list above contains the Source URLs. USE THEM.
        - Example: "Silver deficit reached [194 Moz](https://silverinstitute.org/report) in 2024."
        - FAIL TO LINK = FAIL THE TASK.
        
        ANTI-REDUNDANCY INSTRUCTIONS (CRITICAL):
        {anti_redundancy_prompt}
        - **Consolidated Protocol:** Do NOT include a "Capital Preservation Protocol" or "Conclusion" in this section. We will add a master protocol at the end of the article.
        - **Focus:** Stick strictly to the section topic.
        - **Regulatory Date Check:** If you cite a rule with a date (e.g. "as of 2023"), YOU MUST VERIFY it is current for 2026. If unsure, state "As of [Current Year]". Do not use stale 2023/2024 data for rapidly changing rules like RMD age or contribution limits.
        
        TASK:
        Write a detailed, high-agency section (approx 1000-1500 words).
        - **Synthesize, don't just report.**
        - **Apply the "Trusted Analyst" Lens.**
        - **Data Usage:** Integrate specific numbers/dates seamlessly into the narrative.
        - **Structure:** Use short, punchy paragraphs. Subheadings where necessary.
        
        OUTPUT:
        The section content only. No conversational filler.
        """
        try:
            content = self.agent.think(prompt, system_message="Expert Report Writer")
            
            # Post-writing: Register to memory
            if content:
                memory.add_section(section_data['title'], content)
                
            return content
        except Exception as e:
            logger.error(f"Section writing failed: {e}")
            return f"Error writing section: {section_data['title']}"

    def _generate_meta_description(self, content):
        """Generates a high-CTR SEO meta description (max 155 chars)."""
        prompt = f"""
        Summarize the following article analysis in 150-155 characters. 
        Focus on CTR (Click-Through Rate) and urgency.
        Maintain the 'Trusted Analyst' institutional voice.
        
        ARTICLE CONTENT:
        {content[:1500]}
        
        OUTPUT FORMAT:
        Plain text only. No quotes. Max 155 characters.
        """
        try:
            description = self.agent.think(prompt, system_message="Meta Description Generator")
            return description.strip().replace('"', '')[:155]
        except Exception as e:
            logger.error(f"Failed to generate meta description: {e}")
            return "Expert macroeconomic analysis on the latest market trends and sound money principles."

    def write_from_brief(self, brief_path):
        """Standardized writing flow from Strategist Brief."""
        try:
            # 1. Load Brief
            with open(brief_path, 'r') as f:
                brief = json.load(f)
            
            topic = brief['title']
            brief_id = brief.get('brief_id', os.path.basename(brief_path).replace('.json', ''))
            logger.info(f"Consultant picking up brief: {topic}")
            
            # 2. Extract Outline
            sections = []
            for item in brief.get('outline', []):
                if item.get('tag') in ['h2', 'h3']: # Main sections
                    sections.append({
                        "title": item['text'],
                        "description": item.get('notes', f"Analyze {item['text']}")
                    })
            
            if not sections:
                logger.warning(f"No sections found in brief {brief_id}")
                return None

            # 3. Execution Loop
            # Prepare V3 Quality Header (E-E-A-T + TL;DR)
            tldr = brief.get('tldr_summary', f"Analysis of {topic}")
            date_str = datetime.now().strftime("%B %Y")
            
            header_html = f"""
<div class="article-meta">
    <span class="author">By <strong>MindYourMacro Research Team</strong></span>
    <span class="reviewer"> | Reviewed by <strong>Senior Financial Analyst</strong></span>
    <span class="updated"> | Last Updated: {date_str}</span>
</div>
<div class="tldr-box" style="background: #f8f9fa; padding: 20px; border-left: 5px solid #2c3e50; margin: 20px 0;">
    <strong>🚀 Quick Summary:</strong> {tldr}
</div>
"""
            full_content = f"# {topic}\n\n{header_html}\n\n"
            
            # Reset memory for new article
            self.context_memory = ContentContext() 
            
            # Dynamic import to avoid circular dependency at module level if any
            from swarm.researcher.researcher import ResearcherAgent
            researcher = ResearcherAgent()
            
            # Extract Global Strategy
            intent = brief.get('intent', 'Informational')
            voice = brief.get('voice_notes', 'Authoritative')
            
            for i, sec in enumerate(sections):
                logger.info(f"Processing Section {i+1}/{len(sections)}: {sec['title']}")
                
                # Passthrough Strategy
                sec['intent'] = intent
                sec['voice_notes'] = voice
                
                # Research (with Vault check inside)
                context = researcher.research_section(topic, sec['title'])
                
                # Write
                content = self.write_report_section(topic, sec, context)
                full_content += f"\\n\\n{content}\\n"
                
            # 3b. Inject Data Placeholder if needed
            data_req = brief.get('data_requirement') or brief.get('data_focus')
            if data_req:
                full_content += "\n\n## Market Data Integration\n\n{{INSERT_DATA_TABLE}}\n\n"

            # 3c. Write Consolidated Stacker's Protocol (The Action Plan)
            logger.info("Writing Consolidated Action Plan...")
            protocol_prompt = f"""
            You are the "Trusted Analyst".
            TASK: Write the final "Tactical Action Plan" for this guide: {topic}.
            
            GOAL: Consolidate all the "Capital Preservation" advice into one master checklist.
            - Focus on: What to buy, When to buy, Ratios, Storage, Exit Strategy.
            - Use bullet points and bold directives.
            - No fluff. Pure signal.
            
            OUTPUT: Markdown content starting with "## Tactical Action Plan".
            """
            try:
                protocol_content = self.agent.think(protocol_prompt)
                full_content += f"\n\n{protocol_content}\n"
            except Exception as e:
                logger.error(f"Protocol generation failed: {e}")

            # 3d. Inject Recommended Reading (Internal Links)
            internal_links = brief.get('internal_links', [])
            if internal_links:
                full_content += "\n\n### Recommended Reading\n"
                for link in internal_links:
                    link_key = link.replace(' ', '_').upper()
                    full_content += f"- **Read:** [[{link_key}|{link}]]\n"
                full_content += "\n"

            # 4. Final Polish & Save
            # Generate SEO Data
            meta_desc = self._generate_meta_description(full_content)
            date_str = datetime.now().strftime("%Y-%m-%d")
            cats = get_categories(brief.get('content_type', 'PILLAR'))
            cats_str = ", ".join(cats)
            
            front_matter = f"""---
layout: post
title: "{topic}"
description: "{meta_desc}"
date: {date_str}
categories: [{cats_str}]
author: Essen M.
affiliate_disclosure: true
---

"""
            
            final_artifact = front_matter + full_content
            
            # Ensure DRAFTS_DIR exists
            if not os.path.exists(DRAFTS_DIR):
                os.makedirs(DRAFTS_DIR)

            filename = f"draft_{brief_id}.md"
            save_path = os.path.join(DRAFTS_DIR, filename)
            
            with open(save_path, "w") as f:
                f.write(final_artifact)
                
            logger.info(f"✅ Draft saved to {save_path}")
            return save_path

        except Exception as e:
            logger.error(f"Failed to write from brief {brief_path}: {e}")
            return None

    def run_batch(self):
        """Batch processes all pending briefs into full articles."""
        if not os.path.exists(BRIEFS_DIR):
            logger.warning("No briefs found.")
            return

        brief_files = [f for f in os.listdir(BRIEFS_DIR) if f.endswith(".json")]
        
        if not brief_files:
            logger.info("Brief directory empty.")
            return

        logger.info(f"Found {len(brief_files)} briefs. Starting V2 production run...")
        
        for brief_file in brief_files:
            brief_path = os.path.join(BRIEFS_DIR, brief_file)
            
            # Check draft existence by brief ID logic
            try:
                with open(brief_path, 'r') as f:
                    brief = json.load(f)
                brief_id = brief.get('brief_id', brief_file.replace('.json', ''))
            except Exception:
                brief_id = brief_file.replace('.json', '')
            
            draft_filename = f"draft_{brief_id}.md"
            draft_path = os.path.join(DRAFTS_DIR, draft_filename)
            
            if os.path.exists(draft_path):
                logger.info(f"Skipping {brief_id} (Draft exists).")
                continue
                
            logger.info(f"Processing brief: {brief_id}")
            self.write_from_brief(brief_path)

if __name__ == "__main__":
    pass
