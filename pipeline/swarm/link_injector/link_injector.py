
import os
import json
import logging
import re

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from swarm.shared.constants import SHARED_DIR, POSTS_DIR, DRAFTS_DIR

logging.basicConfig(level=logging.INFO, format='%(asctime)s - LinkInjector - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

MONETIZATION_FILE = os.path.join(SHARED_DIR, "monetization.json")

class LinkInjector:
    def __init__(self):
        self.links = self._load_links()

    def _load_links(self):
        if os.path.exists(MONETIZATION_FILE):
            with open(MONETIZATION_FILE, "r") as f:
                return json.load(f)
        logger.warning("Monetization file not found.")
        return {}

    def inject_links(self, content):
        """Replaces [[KEY]] with the corresponding URL and injects disclosure."""
        links_injected = False

        for key, url in self.links.items():
            # Support both [[KEY]] and [[KEY|Label]] formats
            # Simple label conversion: AUGUSTA_PRECIOUS_METALS -> Augusta Precious Metals
            default_label = key.replace("_", " ").title()
            
            # Pattern for [[KEY|Optional Label]]
            pattern = r'\[\[' + re.escape(key) + r'(?:\|([^\]]+))?\]\]'
            
            def replace_match(match):
                nonlocal links_injected
                label = match.group(1) if match.group(1) else default_label
                if url.startswith("[["): # Skip if still a placeholder
                    return label
                links_injected = True
                return f"[{label}]({url})"

            content = re.sub(pattern, replace_match, content)
        
        # Inject Disclosure if links were added and it's not present
        if links_injected and '<div class="affiliate-disclosure">' not in content:
            disclosure = (
                '\n<div class="affiliate-disclosure">\n'
                '    <p><strong>Transparency Disclosure:</strong> Mind Your Macro is reader-supported. When you buy through links on our site, we may earn an affiliate commission at no cost to you. <a href="/affiliate-disclosure/">Learn more</a>.</p>\n'
                '</div>\n\n'
            )
            
            # Try to inject after frontmatter
            match = re.search(r'^---\s*\n.*?\n---\s*\n', content, re.DOTALL)
            if match:
                end_pos = match.end()
                content = content[:end_pos] + disclosure + content[end_pos:]
            else:
                # Fallback: Top of file
                content = disclosure + content
                
        return content

    def run(self):
        if not self.links:
            return

        # Scan both Drafts and Posts
        directories = [POSTS_DIR, DRAFTS_DIR]
        
        for directory in directories:
            if not os.path.exists(directory):
                continue
            
            posts = [f for f in os.listdir(directory) if f.endswith(".md")]
            for post in posts:
                path = os.path.join(directory, post)
                with open(path, "r") as f:
                    content = f.read()

                new_content = self.inject_links(content)
                
                if content != new_content:
                    with open(path, "w") as f:
                        f.write(new_content)
                    logger.info(f"Injected links into {post} (Location: {os.path.basename(directory)})")

if __name__ == "__main__":
    injector = LinkInjector()
    injector.run()
