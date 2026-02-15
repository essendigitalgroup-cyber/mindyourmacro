import os
import logging
from swarm.shared.swarm_sdk import SwarmAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - Repurposer - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RepurposerAgent:
    def __init__(self):
        self.agent = SwarmAgent("Social Media Manager")

    def repurpose_content(self, content, slug):
        """
        Generates social assets from the article.
        Outputs: LinkedIn Post, Twitter Thread, Email Newsletter.
        """
        logger.info(f"🔄 Repurposing content for: {slug}")
        
        # Ensure output dir
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../data/shared/social'))
        output_dir = os.path.join(base_dir, slug)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # 1. LinkedIn
        self._generate_linkedin(content, output_dir)
        
        # 2. Twitter
        self._generate_twitter(content, output_dir)
        
        # 3. Email
        self._generate_email(content, output_dir)
        
        # 4. Content Splintering (Derivative Articles)
        self.generate_derivative_posts(content, slug)

    def _generate_linkedin(self, content, output_dir):
        prompt = f"""
        You are a Senior Wealth Advisor on LinkedIn.
        Write a professional, insight-driven post based on this article.
        
        GOAL:
        - Hook the reader with a "Wealth Protection" angle.
        - Summarize 3 key constraints/risks mentioned in the text.
        - Call to action: "Read the full guide for the strategy."
        
        TONE: Professional, Authoritative, 'Restrained Austrian'.
        
        ARTICLE:
        {content[:4000]}...
        """
        response = self.agent.think(prompt, system_message="LinkedIn Expert")
        self._save_file(output_dir, "linkedin.md", response)

    def _generate_twitter(self, content, output_dir):
        prompt = f"""
        You are a Financial Twitter (FinTwit) Influencer.
        Write a VIRAL THREAD (5-7 tweets) based on this article.
        
        GOAL:
        - Tweet 1: The Hook (Fear/Urgency).
        - Tweet 2-5: The "Meat" (Data points from the text).
        - Tweet 6: The Pivot (Why this matters).
        - Tweet 7: Link to article.
        
        FORMAT:
        1/7 [Text]
        2/7 [Text]
        ...
        
        ARTICLE:
        {content[:4000]}...
        """
        response = self.agent.think(prompt, system_message="Twitter Ghostwriter")
        self._save_file(output_dir, "twitter_thread.md", response)

    def _generate_email(self, content, output_dir):
        prompt = f"""
        You are The Editor of "Mind Your Macro".
        Write a personal email to your subscribers about this new guide.
        
        GOAL:
        - Subject Line: High curiosity.
        - Body: "I just finished deep-diving into [Topic]..."
        - Explain why this matters NOW (2026 Context).
        - Link to the guide.
        
        TONE: Personal, urgent, insider-y.
        
        ARTICLE:
        {content[:4000]}...
        """
        response = self.agent.think(prompt, system_message="Newsletter Editor")
        self._save_file(output_dir, "newsletter.md", response)

    def generate_derivative_posts(self, content, original_slug):
        """
        Splinters the Pillar Article into smaller Cluster/Support articles.
        Saves to site/_posts/ with internal links back to parent.
        """
        prompt = f"""
        You are the Content Strategist.
        Your goal is to "Splinter" this Pillar Article into 2-3 specific "Cluster Articles".
        
        CRITERIA FOR SPLINTERING:
        - Identify a sub-topic (H2/H3) that has high search potential (e.g. "Gold IRA Fees 2026" or "RMD Penalty Rules").
        - Extract that section and EXPAND it into a standalone 800-word guide.
        - MUST include a "Backlink" to the original Pillar Article (slug: {original_slug}).
        
        PILLAR CONTENT:
        {content[:15000]}... (Truncated for context)
        
        OUTPUT:
        Return a JSON List of derivative articles:
        [
            {{
                "slug": "gold-ira-fees-2026",
                "title": "Gold IRA Fees Explained (2026 Guide)",
                "content": "# Gold IRA Fees Explained\\n\\n..."
            }},
            ...
        ]
        """
        try:
            response = self.agent.think(prompt, system_message="Content Splinterer. JSON Only.")
            # Clean JSON
            cleaned = response.replace("```json", "").replace("```", "").strip()
            count = 0
            
            import json
            derivatives = json.loads(cleaned)
            
            for post in derivatives:
                slug = post.get('slug')
                title = post.get('title')
                body = post.get('content')
                
                # Add Frontmatter
                full_post = f"---\ntitle: {title}\nlayout: post\npermalink: /{slug}/\n---\n\n{body}"
                
                # Save to _posts
                posts_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../site/_posts'))
                from datetime import datetime
                date_str = datetime.now().strftime("%Y-%m-%d")
                filename = f"{date_str}-{slug}.md"
                
                path = os.path.join(posts_dir, filename)
                with open(path, 'w') as f:
                    f.write(full_post)
                
                logger.info(f"✨ Created Derivative Post: {filename}")
                count += 1
                
            return count
            
        except Exception as e:
            logger.error(f"Failed to generate derivative posts: {e}")
            return 0

    def _save_file(self, folder, filename, content):
        path = os.path.join(folder, filename)
        with open(path, 'w') as f:
            f.write(content)
        logger.info(f"✅ Saved: {filename}")

if __name__ == "__main__":
    rep = RepurposerAgent()
    rep.repurpose_content("# Gold Guide\nGold is good.", "test-slug")
