import os
import sys
import logging

# Add pipeline root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from swarm.visuals.director import VisualsDirectorAgent
from dotenv import load_dotenv

# Explicitly load .env from scratch root
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../.env')))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VerificationRun")

POST_PATH = "/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro/site/_posts/2026-02-14-the-ultimate-silver-ira-rollover-guide-for-2026-navigating-spot-prices-and-industrial-demand.md"
SLUG = "the-ultimate-silver-ira-rollover-guide-for-2026"

import re

def run_verification():
    if not os.path.exists(POST_PATH):
        logger.error(f"Post not found: {POST_PATH}")
        return

    with open(POST_PATH, 'r') as f:
        content = f.read()

    print("🧹 Cleaning article of previous broken tags...")
    parts = content.split("---", 2)
    if len(parts) >= 3:
        fm = parts[1]
        body = parts[2]
        body = re.sub(r'!\[.*?\]\(.*?\)', '', body)
        content = f"---{fm}---{body}"
        
    director = VisualsDirectorAgent()
    
    print(f"🎬 Starting Visual Enhancement for Pillar Content: {SLUG}")
    enhanced_content = director.enhance_content(content, SLUG)
    
    # Save back to the file
    with open(POST_PATH, 'w') as f:
        f.write(enhanced_content)
    
    print(f"✅ SUCCESS: Pillar content updated with visuals.")
    print(f"📍 File: {POST_PATH}")
    # Construct a local preview URL (assuming standard Jekyll/Hugo structure)
    print(f"🔗 Preview URL: /articles/the-ultimate-silver-ira-rollover-guide-for-2026-navigating-spot-prices-and-industrial-demand/")

if __name__ == "__main__":
    run_verification()
