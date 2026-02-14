import os
import shutil
import logging
import subprocess
from datetime import datetime

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.constants import (
    REPO_ROOT, DRAFTS_DIR, AGENT_VIEWS_DIR,
    POSTS_DIR, AGENTS_PUBLISH_DIR, slugify,
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - Publisher - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

if not os.path.exists(AGENTS_PUBLISH_DIR):
    os.makedirs(AGENTS_PUBLISH_DIR)

class PublisherAgent:
    def __init__(self):
        pass

    def publish_draft(self, filename):
        """Moves a draft to _posts and agent view to agents/, then commits."""
        src_path = os.path.join(DRAFTS_DIR, filename)
        
        # Clean up filename for Jekyll (YYYY-MM-DD-slug.md)
        date_prefix = datetime.now().strftime("%Y-%m-%d")
        
        # Remove "draft_" and extension first
        slug = filename.replace("draft_", "").replace(".md", "").lower()
        
        # URL decode (in case of %E2%80%99 etc)
        import urllib.parse
        slug = urllib.parse.unquote(slug)
        
        # Replace spaces and underscores with hyphens
        slug = slug.replace(" ", "-").replace("_", "-")
        
        # Remove all non-alphanumeric chars (except hyphens)
        import re
        slug = re.sub(r'[^a-z0-9-]', '', slug)
        
        # Collapse multiple hyphens
        slug = re.sub(r'-+', '-', slug).strip('-')
        
        clean_name = f"{slug}.md"
        
        if not clean_name.startswith(date_prefix):
            final_post_filename = f"{date_prefix}-{clean_name}"
        else:
            final_post_filename = clean_name

        dest_post_path = os.path.join(POSTS_DIR, final_post_filename)
        
        # --- Handle Agent View ---
        # Encoder saves as agent_brief_XYZ.md
        # matching draft_brief_XYZ.md
        agent_src_filename = filename.replace("draft_", "agent_")
        agent_src_path = os.path.join(AGENT_VIEWS_DIR, agent_src_filename)
        
        agent_link = None
        agent_dest_path = None
        
        if os.path.exists(agent_src_path):
            # Publish as .txt for simple agent consumption
            agent_publish_filename = final_post_filename.replace(".md", ".txt")
            agent_dest_path = os.path.join(AGENTS_PUBLISH_DIR, agent_publish_filename)
            
            try:
                # We copy/move the agent view
                shutil.move(agent_src_path, agent_dest_path)
                logger.info(f"Moved Agent View to {agent_dest_path}")
                agent_link = f"/agents/{agent_publish_filename}"
            except Exception as e:
                logger.error(f"Failed to move agent view: {e}")

        # --- Inject Link into Human Draft ---
        if agent_link:
            try:
                with open(src_path, "r") as f:
                    content = f.read()
                
                # Check if it has front matter
                if content.startswith("---"):
                    second_dash_idx = content.find("---", 3)
                    if second_dash_idx != -1:
                        header = content[:second_dash_idx]
                        body = content[second_dash_idx:]
                        
                        if "agent_view:" not in header:
                            new_header = header + f"agent_view: {agent_link}\n"
                            content = new_header + body
                            
                            with open(src_path, "w") as f:
                                f.write(content)
                            logger.info(f"Injected agent_view link into {filename}")
            except Exception as e:
                logger.error(f"Failed to inject agent link: {e}")

        # --- Move Human Draft ---
        try:
            shutil.move(src_path, dest_post_path)
            logger.info(f"Moved {filename} to {dest_post_path}")
            
            # Git Actions
            self._git_commit_push(final_post_filename, agent_dest_path)
            return True
        except Exception as e:
            logger.error(f"Publish failed for {filename}: {e}")
            return False

    def _git_commit_push(self, post_filename, agent_path=None):
        try:
            # Add the post
            subprocess.run(["git", "add", os.path.join(POSTS_DIR, post_filename)], cwd=REPO_ROOT, check=True)
            
            # Add the agent view if strictly passed (it's in the repo root/agents usually)
            if agent_path:
                subprocess.run(["git", "add", agent_path], cwd=REPO_ROOT, check=True)
                
            subprocess.run(["git", "commit", "-m", f"Publish: {post_filename}"], cwd=REPO_ROOT, check=True)
            subprocess.run(["git", "push"], cwd=REPO_ROOT, check=True)
            logger.info(f"Pushed {post_filename} to GitHub.")
        except Exception as e:
            logger.error(f"Git push failed: {e}")

    def run(self):
        if not os.path.exists(DRAFTS_DIR):
            return

        drafts = [f for f in os.listdir(DRAFTS_DIR) if f.endswith(".md")]
        
        for draft in drafts:
            # Skip agent briefs - they are internal artifacts, not posts
            if "brief" in draft:
                logger.info(f"Skipping brief: {draft}")
                continue
            
            self.publish_draft(draft)

if __name__ == "__main__":
    pub = PublisherAgent()
    pub.run()
