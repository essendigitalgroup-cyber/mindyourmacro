import os
import sys
import logging
import re
import time
from dotenv import load_dotenv

# Add pipeline root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from swarm.visuals.director import VisualsDirectorAgent

# Load environment variables
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../.env')))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - BatchVisualUpdate - %(levelname)s - %(message)s')
logger = logging.getLogger("BatchVisualUpdate")

POSTS_DIR = "/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro/site/_posts"

def batch_update():
    # 1. List all posts and sort by name (which starts with YYYY-MM-DD)
    files = sorted([f for f in os.listdir(POSTS_DIR) if f.endswith(".md")])
    
    # 2. Skip the first five
    to_process = files[5:]
    
    logger.info(f"Found {len(files)} total posts. Skipping the first 5. Articles to process: {len(to_process)}")
    
    director = VisualsDirectorAgent()
    
    for filename in to_process:
        filepath = os.path.join(POSTS_DIR, filename)
        
        # Extract slug: remove date (YYYY-MM-DD-) and .md
        # Filename example: 2026-02-15-breaking-emergency-gold-update-expert-insights-and-market-analysis.md
        match = re.match(r'\d{4}-\d{2}-\d{2}-(.+)\.md', filename)
        if not match:
            logger.warning(f"Skipping {filename}: Does not match expected format.")
            continue
            
        slug = match.group(1)
        logger.info(f"🎬 Processing: {filename} (Slug: {slug})")
        
        try:
            with open(filepath, 'r') as f:
                content = f.read()
            
            # Check if it already has images (optional, but good for idempotency)
            if "![" in content and "image:" in content:
                logger.info(f"⏭️ Skipping {filename}: Already appears to have visuals.")
                continue

            # Run enhancement
            enhanced_content = director.enhance_content(content, slug)
            
            # Save back
            with open(filepath, 'w') as f:
                f.write(enhanced_content)
            
            logger.info(f"✅ Successfully updated {filename}")
            
            # Extra buffer between articles
            time.sleep(5)
            
        except Exception as e:
            logger.error(f"❌ Failed to process {filename}: {e}")

if __name__ == "__main__":
    batch_update()
