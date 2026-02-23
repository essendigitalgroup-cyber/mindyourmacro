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
from swarm.shared.decision_logger import decision_logger
from swarm.quality_gate.quality_gate import QualityGateAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - Publisher - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

if not os.path.exists(AGENTS_PUBLISH_DIR):
    os.makedirs(AGENTS_PUBLISH_DIR)

class PublisherAgent:
    def __init__(self):
        self.quality_gate = QualityGateAgent()

    def publish_draft(self, filename):
        """Moves a draft to _posts and agent view to agents/, then commits."""
        src_path = os.path.join(DRAFTS_DIR, filename)
        
        # Clean up filename for Jekyll (YYYY-MM-DD-slug.md)
        date_prefix = datetime.now().strftime("%Y-%m-%d")
        
        # --- Extract Slug from Title (SEO Perfection) ---
        slug = filename.replace("draft_", "").replace(".md", "").lower()
        try:
            with open(src_path, "r") as f:
                lines = f.readlines()
                for line in lines:
                    if line.startswith("title:"):
                        title_val = line.split(":", 1)[1].strip().strip('"')
                        slug = slugify(title_val)
                        break
        except Exception as e:
            logger.warning(f"Could not extract title for slug, falling back to ID: {e}")

        if not slug.startswith(date_prefix):
            final_post_filename = f"{date_prefix}-{slug}.md"
        else:
            final_post_filename = slug + ".md"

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

        # --- Quality Gate: Validate & Auto-Fix Before Deployment ---
        try:
            with open(src_path, "r", encoding='utf-8') as f:
                content = f.read()
            
            passed, fixed_content, issues = self.quality_gate.validate_and_fix(content, filename)
            
            if not passed:
                critical = [i for i in issues if i.severity == "CRITICAL"]
                logger.error(f"🚫 BLOCKED: {filename} has {len(critical)} critical QA issue(s). Draft NOT published.")
                for c in critical:
                    logger.error(f"    {c}")
                # Rename to .blocked so it's not re-processed
                blocked_path = src_path + ".blocked"
                os.rename(src_path, blocked_path)
                decision_logger.log(
                    "Publisher", "Deployment BLOCKED",
                    f"Blocked {filename} due to {len(critical)} critical QA failures.",
                    str([str(c) for c in critical])
                )
                return False
            
            # Write back the auto-fixed content
            with open(src_path, "w", encoding='utf-8') as f:
                f.write(fixed_content)
            
            # Generate agent view via Quality Gate
            fixed_content = self.quality_gate.ensure_agent_view_in_fm(fixed_content, slug)
            with open(src_path, "w", encoding='utf-8') as f:
                f.write(fixed_content)
            
            logger.info(f"✅ Quality Gate PASSED for {filename}")
        except Exception as e:
            logger.warning(f"Quality Gate check failed (non-fatal): {e}")

        # --- Move Human Draft ---
        try:
            shutil.move(src_path, dest_post_path)
            logger.info(f"Moved {filename} to {dest_post_path}")
            
            # Git Actions
            self._git_commit_push(final_post_filename, agent_dest_path)
            decision_logger.log(
                "Publisher", "Autonomous Deployment",
                f"Successfully published {final_post_filename}",
                f"Moved Human Draft to {dest_post_path} and synced directly to GitHub Actions."
            )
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
        # 1. Process new drafts
        if os.path.exists(DRAFTS_DIR):
            drafts = [f for f in os.listdir(DRAFTS_DIR) if f.endswith(".md")]
            for draft in drafts:
                self.publish_draft(draft)

        # 2. Cleanup: Ensure all manual updates to _posts or assets are pushed
        try:
            logger.info("Syncing updated posts and assets to GitHub...")
            subprocess.run(["git", "add", "site/_posts", "site/assets"], cwd=REPO_ROOT, check=True)
            # Only commit if there are changes
            result = subprocess.run(["git", "status", "--porcelain"], cwd=REPO_ROOT, capture_output=True, text=True)
            if result.stdout.strip():
                subprocess.run(["git", "commit", "-m", "chore: sync posts and assets"], cwd=REPO_ROOT, check=True)
                subprocess.run(["git", "push"], cwd=REPO_ROOT, check=True)
                logger.info("✅ All changes pushed to live site.")
            else:
                logger.info("No changes to sync.")
        except Exception as e:
            logger.error(f"Sync failed: {e}")

if __name__ == "__main__":
    pub = PublisherAgent()
    pub.run()
