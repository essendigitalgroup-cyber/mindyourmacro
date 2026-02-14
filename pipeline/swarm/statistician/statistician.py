import os
import json
import logging
import re
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from tavily import TavilyClient

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Statistician - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE
DRAFTS_DIR = os.path.join(SHARED_DIR, "drafts")
BRIEFS_DIR = os.path.join(SHARED_DIR, "briefs")

class StatisticianAgent:
    def __init__(self):
        self.agent = SwarmAgent("Statistician")
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        if self.tavily_key:
            self.tavily = TavilyClient(api_key=self.tavily_key)
        else:
            self.tavily = None

    def find_data_needs(self, draft_content, brief):
        """Checks for the placeholder and identifies what data it needs."""
        if "{{INSERT_DATA_TABLE}}" in draft_content:
            return brief.get('data_requirement', "Relevant market data comparison")
        return None

    def fetch_real_data(self, requirement):
        """Uses Tavily context feature to fetch dense, relevant numbers."""
        if not self.tavily:
            return "No data tool available. Use general estimates."
            
        try:
            logger.info(f"Injecting context for: {requirement}")
            # Use get_search_context for token-optimized relevance
            context = self.tavily.get_search_context(query=f"{requirement} statistics 2026", max_tokens=4000)
            return context
        except Exception as e:
            logger.error(f"Data context fetch failed: {e}")
            return "Search failed."

    def generate_table(self, raw_data_context, requirement):
        """Converts raw search results into a clean Markdown table."""
        prompt = f"""
        You are The Statistician. Your objective is PROOF.
        
        Requirement: {requirement}
        Raw Context from Search: {raw_data_context}
        
        Generate a professional Markdown table that proves the point. 
        - Must be concise.
        - Must use real or accurately inferred numbers based on the context.
        - Output ONLY the markdown for the table. No conversational filler.
        """
        
        try:
            table = self.agent.think(prompt, system_message="Return strictly Markdown tables.")
            return table
        except Exception as e:
            logger.error(f"Table generation failed: {e}")
            return "| Data | Error |\n|---|---|\n| Failed to load | N/A |"

    def _find_brief_by_id(self, target_id):
        """Scans all brief files to find the one with matching brief_id in content."""
        if not os.path.exists(BRIEFS_DIR):
            return None
        for f in os.listdir(BRIEFS_DIR):
            if f.endswith(".json"):
                path = os.path.join(BRIEFS_DIR, f)
                try:
                    with open(path, "r") as j:
                        data = json.load(j)
                        if data.get("brief_id") == target_id:
                            return data
                except:
                    continue
        return None

    def run(self):
        if not os.path.exists(DRAFTS_DIR):
            return

        draft_files = [f for f in os.listdir(DRAFTS_DIR) if f.endswith(".md")]
        
        for draft_file in draft_files:
            draft_path = os.path.join(DRAFTS_DIR, draft_file)
            
            # Extract ID from draft_brief_XYZ.md -> XYZ
            # Or draft_auto_XYZ.md -> auto_XYZ
            # The current drafts have draft_brief_XYZ format.
            draft_id = draft_file.replace("draft_", "").replace(".md", "")
            
            logger.info(f"Processing draft: {draft_file} (ID: {draft_id})")
            
            brief = self._find_brief_by_id(draft_id)
            
            if not brief:
                # Fallback: maybe the ID is simple?
                logger.warning(f"No brief found with ID {draft_id}. Trying filename lookup...")
                brief_path = os.path.join(BRIEFS_DIR, f"{draft_id}.json")
                if not os.path.exists(brief_path):
                     brief_path = os.path.join(BRIEFS_DIR, f"brief_{draft_id}.json")
                
                if os.path.exists(brief_path):
                    with open(brief_path, "r") as f:
                        brief = json.load(f)

            if not brief:
                logger.error(f"Failed to find brief for {draft_file}. Skipping.")
                continue

            with open(draft_path, "r") as f:
                content = f.read()
            
            # Don't re-inject if already done
            if "{{INSERT_DATA_TABLE}}" not in content:
                logger.info(f"Table already injected or placeholder missing in {draft_file}. Skipping.")
                continue

            data_req = self.find_data_needs(content, brief)
            
            if data_req:
                logger.info(f"Injecting data for {draft_file}...")
                raw_data = self.fetch_real_data(data_req)
                table_md = self.generate_table(raw_data, data_req)
                
                updated_content = content.replace("{{INSERT_DATA_TABLE}}", table_md)
                
                with open(draft_path, "w") as f:
                    f.write(updated_content)
                logger.info(f"Successfully injected table into {draft_file}")


if __name__ == "__main__":
    stat = StatisticianAgent()
    stat.run()
