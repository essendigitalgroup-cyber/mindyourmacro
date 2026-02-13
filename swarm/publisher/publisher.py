import os
import shutil
import logging
import subprocess
from datetime import datetime

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - Publisher - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
DRAFTS_DIR = os.path.join(REPO_ROOT, "data/shared/drafts")
POSTS_DIR = os.path.join(REPO_ROOT, "_posts")

class PublisherAgent:
    def __init__(self):
        pass

    def publish_draft(self, filename):
        """Moves a draft to _posts and commits to Git."""
        src_path = os.path.join(DRAFTS_DIR, filename)
        
        # Clean up filename for Jekyll (YYYY-MM-DD-title.md)
        # Assuming the draft already has the correct date in front matter, 
        # but Jekyll requires it in the filename too.
        date_prefix = datetime.now().strftime("%Y-%m-%d")
        # Ensure title is URL-safe
        clean_name = filename.replace("draft_", "").lower().replace(" ", "-")
        if not clean_name.startswith(date_prefix):
            final_filename = f"{date_prefix}-{clean_name}"
        else:
            final_filename = clean_name

        dest_path = os.path.join(POSTS_DIR, final_filename)

        try:
            shutil.move(src_path, dest_path)
            logger.info(f"Moved {filename} to {dest_path}")
            
            # Git Actions
            self._git_commit_push(final_filename)
            return True
        except Exception as e:
            logger.error(f"Publish failed for {filename}: {e}")
            return False

    def _git_commit_push(self, filename):
        try:
            subprocess.run(["git", "add", os.path.join(POSTS_DIR, filename)], cwd=REPO_ROOT, check=True)
            subprocess.run(["git", "commit", "-m", f"Publish: {filename}"], cwd=REPO_ROOT, check=True)
            subprocess.run(["git", "push"], cwd=REPO_ROOT, check=True)
            logger.info(f"Pushed {filename} to GitHub.")
        except Exception as e:
            logger.error(f"Git push failed: {e}")

    def run(self):
        """
        By default, this polls the drafts directory.
        In the future, this will wait for the Observer's 'GO' signal.
        """
        if not os.path.exists(DRAFTS_DIR):
            return

        drafts = [f for f in os.listdir(DRAFTS_DIR) if f.endswith(".md")]
        
        for draft in drafts:
            # For now, let's assume we publish everything in drafts 
            # (In reality, we would wait for status='approved' in some metadata)
            self.publish_draft(draft)

if __name__ == "__main__":
    pub = PublisherAgent()
    pub.run()
