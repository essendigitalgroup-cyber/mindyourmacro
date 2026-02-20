import os
import sys
import logging

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from swarm.visuals.director import VisualsDirectorAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def enhance_gold_vs_bitcoin():
    """Enhance the Gold vs Bitcoin article with visuals."""
    
    article_path = "/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro/site/_posts/2026-02-15-gold-vs-bitcoin-recession-proof-investments-compared.md"
    
    # Read the article
    with open(article_path, 'r') as f:
        content = f.read()
    
    logger.info(f"Loaded article: {len(content)} characters, {len(content.split())} words")
    
    # Create director and enhance
    director = VisualsDirectorAgent()
    slug = "gold-vs-bitcoin-recession-proof-investments-compared"
    
    logger.info("🎬 Starting visual enhancement...")
    enhanced = director.enhance_content(content, slug)
    
    # Write back
    with open(article_path, 'w') as f:
        f.write(enhanced)
    
    logger.info(f"✅ Article enhanced and saved to: {article_path}")
    
    # Count images added
    hero_added = "image:" in enhanced.split("---")[1] if "---" in enhanced else False
    inline_count = enhanced.count("![")
    
    logger.info(f"📊 RESULTS:")
    logger.info(f"   - Hero image added: {hero_added}")
    logger.info(f"   - Inline images added: {inline_count}")
    
    return article_path, hero_added, inline_count

if __name__ == "__main__":
    path, hero, inline = enhance_gold_vs_bitcoin()
    print(f"\n{'='*60}")
    print(f"ARTICLE: {path}")
    print(f"HERO IMAGE: {'YES' if hero else 'NO'}")
    print(f"INLINE IMAGES: {inline}")
    print(f"{'='*60}")
