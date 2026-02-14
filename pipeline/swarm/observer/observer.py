import os
import json
import logging
import requests
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.freshness.freshness_checker import FreshnessCheckerAgent

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Observer - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR, BRIEFS_DIR, RESEARCH_DIR, SEED_TOPICS_FILE, SOUL_FILE

class ObserverAgent:
    def __init__(self):
        self.agent = SwarmAgent("Observer")
        self.telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")
        self.report_path = os.path.join(SHARED_DIR, "observer_report.md")

    def _send_telegram(self, message):
        if not self.telegram_token or not self.chat_id:
            logger.info("Telegram configuration missing. Skipping...")
            return
        
        url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        payload = {"chat_id": self.chat_id, "text": message, "parse_mode": "Markdown"}
        try:
            requests.post(url, json=payload)
        except Exception as e:
            logger.error(f"Telegram failed: {e}")

    def _save_local_report(self, message):
         """Saves the report to a local markdown file for Antigravity/User review."""
         try:
             # Ensure the SHARED_DIR exists just in case
             if not os.path.exists(SHARED_DIR):
                 os.makedirs(SHARED_DIR)
                 
             with open(self.report_path, "w") as f:
                 f.write(message)
             logger.info(f"Local report saved to {self.report_path}")
         except Exception as e:
             logger.error(f"Failed to save local report: {e}")

    def generate_report(self):
        """Aggregates status from all shared files."""
        # Use Standard Markdown for the local file
        report = "# Swarm Status Report\n\n"
        
        # 1. Scout/Judge Status
        approved_path = os.path.join(SHARED_DIR, "approved_topics.json")
        if os.path.exists(approved_path):
            with open(approved_path, "r") as f:
                topics = json.load(f)
            report += f"### 🔍 Scout & Judge\n"
            report += f"- Found **{len(topics)}** approved topics.\n"
            for t in topics: # Show ALL topics
                report += f"  - {t['keyword']} (Score: {t.get('judge_score', 'N/A')})\n"
        
        # 2. Orion Status
        drafts_dir = os.path.join(SHARED_DIR, "drafts")
        if os.path.exists(drafts_dir):
            drafts = [f for f in os.listdir(drafts_dir) if f.endswith(".md")]
            report += f"\n### ✍️ Orion\n"
            report += f"- **{len(drafts)}** drafts ready for review in `data/shared/drafts/`.\n"

        # 3. Freshness Status
        freshness_path = os.path.join(SHARED_DIR, "freshness_report.md")
        if os.path.exists(freshness_path):
            with open(freshness_path, "r") as f:
                fresh_content = f.read()
            report += "\n---\n" + fresh_content
            
        report += "\n---\n**🚀 Action Required:** Reply with **GO** to finalize and publish these articles."
        return report

    def run(self):
        # Run freshness checker first
        try:
            FreshnessCheckerAgent().check_freshness()
        except Exception as e:
            logger.error(f"Freshness Checker failed: {e}")

        report = self.generate_report()
        self._save_local_report(report)
        self._send_telegram(report)
        logger.info("Observer run complete.")


if __name__ == "__main__":
    obs = ObserverAgent()
    obs.run()
