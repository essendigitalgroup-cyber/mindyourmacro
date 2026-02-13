import os
import json
import logging
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from tavily import TavilyClient

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Sniper - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SHARED_DIR = os.path.join(os.path.dirname(__file__), "../../data/shared")

class SniperAgent:
    def __init__(self):
        self.agent = SwarmAgent("Sniper")
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        if self.tavily_key:
            self.tavily = TavilyClient(api_key=self.tavily_key)
        else:
            self.tavily = None

    def find_targets(self, keyword):
        """Scans for Reddit/Twitter threads for a specific keyword."""
        if not self.tavily:
            return []
            
        try:
            logger.info(f"Sniper hunting for target threads: {keyword}")
            # Target social sites specifically
            query = f"site:reddit.com '{keyword}' OR site:x.com '{keyword}'"
            response = self.tavily.search(query=query, search_depth="basic", max_results=5)
            return response.get("results", [])
        except Exception as e:
            logger.error(f"Sniper search failed: {e}")
            return []

    def draft_hook(self, thread_context, keyword, url):
        """Generates a controversial but helpful 'Bait' reply."""
        prompt = f"""
        You are The Sniper. Your goal is to hijack attention on social media.
        
        Thread Context: {thread_context}
        Our Topic: {keyword}
        Our URL: {url}
        
        Instruction:
        Draft a high-impact reply to this thread. 
        - DO NOT be a bot. 
        - Summarize a controversial data point from our article.
        - Use the 'Bait' logic: "I actually broke down the data on this [LINK] - turns out 90% of people are wrong about X."
        - Be concise and aggressive but helpful.
        """
        
        try:
            hook = self.agent.think(prompt, system_message="You are a high-speed attention pirate.")
            return hook
        except Exception as e:
            logger.error(f"Hook generation failed: {e}")
            return None

    def run(self):
        # Read from published or approved topics
        approved_path = os.path.join(SHARED_DIR, "approved_topics.json")
        if not os.path.exists(approved_path):
            return

        with open(approved_path, "r") as f:
            topics = json.load(f)
            
        for topic in topics[:3]: # Limit to top 3 to avoid spam
            keyword = topic['keyword']
            targets = self.find_targets(keyword)
            
            for target in targets:
                logger.info(f"Targeting thread: {target['url']}")
                # Using a dummy URL for now since we haven't published yet
                article_url = f"https://mindyourmacro.com/articles/{keyword.replace(' ', '-').lower()}/"
                hook = self.draft_hook(target['content'], keyword, article_url)
                
                if hook:
                    logger.info(f"GENERATED HOOK for {target['url']}:\n---")
                    logger.info(hook)
                    logger.info("---\n")
                    # In production, this would hit X/Reddit API to post

if __name__ == "__main__":
    sniper = SniperAgent()
    sniper.run()
