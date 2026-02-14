import os
import logging
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Encoder - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SHARED_DIR = os.path.join(os.path.dirname(__file__), "../../data/shared")
DRAFTS_DIR = os.path.join(SHARED_DIR, "drafts")
AGENT_VIEWS_DIR = os.path.join(SHARED_DIR, "agent_views")

if not os.path.exists(AGENT_VIEWS_DIR):
    os.makedirs(AGENT_VIEWS_DIR)

class EncoderAgent:
    def __init__(self):
        self.agent = SwarmAgent("Encoder")

    def encode_article(self, filename, content):
        """
        Converts a human-readable article into a dense 'Agent View'.
        """
        prompt = f"""
        You are The Encoder. Your job is to translate a human-readable article into a high-density 'Agent View' for AI crawlers (like Perplexity, Google SGE, ChatGPT).
        
        INPUT ARTICLE:
        {content}
        
        INSTRUCTIONS:
        1. Extract every hard fact, statistic, and data point.
        2. Format as a structured Markdown file optimized for machine reading (Key-Value pairs, Tables, Bullet Points).
        3. Remove all "fluff", transitions, and storytelling.
        4. Structure:
           - # Metadata (Title, Date, Category)
           - ## Core Thesis (1 sentence)
           - ## Key Data Points (Bulleted list of facts)
           - ## Tables (Preserve ali data tables from the text)
           - ## Entity Map (Key people, organizations, concepts mentioned)
        
        OUTPUT FORMAT:
        Strict Markdown. No conversational filler.
        """
        
        try:
            agent_view = self.agent.think(prompt, system_message="You are The Encoder. Summarize for Machines.")
            return agent_view
        except Exception as e:
            logger.error(f"Encoding failed for {filename}: {e}")
            return None

    def run(self):
        if not os.path.exists(DRAFTS_DIR):
            logger.warning("No drafts found to encode.")
            return

        draft_files = [f for f in os.listdir(DRAFTS_DIR) if f.endswith(".md")]
        
        for draft_file in draft_files:
            draft_path = os.path.join(DRAFTS_DIR, draft_file)
            agent_view_filename = draft_file.replace("draft_", "agent_")
            agent_view_path = os.path.join(AGENT_VIEWS_DIR, agent_view_filename)
            
            if os.path.exists(agent_view_path):
                logger.info(f"Agent view already exists for {draft_file}. Skipping.")
                continue
                
            logger.info(f"Encoding {draft_file} for Agents...")
            with open(draft_path, "r") as f:
                content = f.read()
            
            agent_view_content = self.encode_article(draft_file, content)
            
            if agent_view_content:
                # Add Front Matter so Jekyll can process it if needed, or just keep as raw MD
                # For now, raw MD is fine, or we can add 'layout: null' to prevent Jekyll formatting
                final_content = "---\nlayout: null\npermalink: /agents/" + agent_view_filename.replace(".md", ".txt") + "\n---\n" + agent_view_content
                
                with open(agent_view_path, "w") as f:
                    f.write(final_content)
                logger.info(f"Saved Agent View to {agent_view_path}")

if __name__ == "__main__":
    encoder = EncoderAgent()
    encoder.run()
