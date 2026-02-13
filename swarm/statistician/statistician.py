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

SHARED_DIR = os.path.join(os.path.dirname(__file__), "../../data/shared")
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
        """Uses Tavily to fetch specific numbers/specs."""
        if not self.tavily:
            return "No data tool available. Use general estimates."
            
        try:
            logger.info(f"Scraping data for: {requirement}")
            # Search for specific tables/data
            response = self.tavily.search(query=f"{requirement} data table 2026", search_depth="advanced")
            return str(response.get("results", []))
        except Exception as e:
            logger.error(f"Data fetch failed: {e}")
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

    def run(self):
        if not os.path.exists(DRAFTS_DIR):
            return

        draft_files = [f for f in os.listdir(DRAFTS_DIR) if f.endswith(".md")]
        
        for draft_file in draft_files:
            draft_path = os.path.join(DRAFTS_DIR, draft_file)
            
            # Find the corresponding brief
            brief_id = draft_file.replace("draft_", "").replace(".md", "")
            brief_path = os.path.join(BRIEFS_DIR, f"{brief_id}.json")
            # If not found, try without brief_ prefix if it was added
            if not os.path.exists(brief_path):
                 brief_path = os.path.join(BRIEFS_DIR, f"brief_{brief_id}.json")

            if not os.path.exists(brief_path):
                logger.warning(f"No brief found for draft {draft_file}")
                continue

            with open(draft_path, "r") as f:
                content = f.read()
            
            with open(brief_path, "r") as f:
                brief = json.load(f)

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
