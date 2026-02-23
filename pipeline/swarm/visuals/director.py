import os
import logging
import json
import re
import time
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.tools.unsplash_tool import UnsplashTool
from swarm.tools.viz_tools import GreatTablesBuilder, PlotlyBuilder
from swarm.visuals.gemini_client import GeminiClient
from swarm.visuals.zhipu_client import ZhipuClient
from swarm.memory.image_graph import ImageKnowledgeGraph, ImageNode
from swarm.shared.constants import SITE_ROOT
from swarm.shared.decision_logger import decision_logger

logging.basicConfig(level=logging.INFO, format='%(asctime)s - Visuals Director - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VisualsDirectorAgent:
    def __init__(self):
        self.agent = SwarmAgent("Visuals Director")
        self.gemini = GeminiClient()  # Primary: Gemini with Imagen 3
        self.zhipu = ZhipuClient()    # Fallback: Zhipu CogView
        self.unsplash = UnsplashTool()
        self.gt_builder = GreatTablesBuilder()
        self.chart_builder = PlotlyBuilder()
        self.assets_dir = os.path.join(SITE_ROOT, "assets", "images", "posts")
        self.vault_dir = os.path.join(SITE_ROOT, "assets", "images", "vault")
        self.ikg = ImageKnowledgeGraph()

    def enhance_content(self, content, slug, metadata=None):
        logger.info(f"Enhancing article: {slug}")
        word_count = len(content.split())
        num_inline = max(1, word_count // 450)
        
        headers = [line for line in content.split('\n') if line.strip().startswith('#')]
        headers_str = "\n".join(headers)
        
        prompt = f"""
        You are the Art Director for MindYourMacro.
        Generate a Visual Injection Plan for this article following the VAP (Visual Automation Protocol).
        
        CONSTRAINTS:
        - Target: 1 Hero Image (Mandatory) + {num_inline} Inline Visuals.
        - Spacing: Inline visuals should be distributed across the headers provided.
        
        AVAILABLE TOOLS:
        1. **AI Image (Gemini):** Primary tool for photorealistic professional photography.
        2. **Price Chart:** Use ONLY if price trends/history are mentioned.
        3. **Fee Table:** Use ONLY for "Fee Comparison" sections.
        
        ARTICLE HEADERS:
        {headers_str}
        
        CONTENT PREVIEW:
        {content[:2000]}
        
        OUTPUT JSON PLAN:
        {{
            "hero": {{
                "tool": "gemini",
                "v_prompt": "A professional photo of...",
                "alt": "Descriptive alt text connecting to topic",
                "filename": "{slug}-hero.webp"
            }},
            "inline": [
                {{
                    "tool": "gemini",
                    "v_prompt": "A clean photography shot of...",
                    "alt": "Inline image alt text",
                    "filename": "{slug}-security.webp",
                    "context_match": "EXACT HEADER TEXT"
                }}
            ]
        }}
        """
        
        try:
            plan_raw = self.agent.think(prompt, system_message="Art Director. Output JSON ONLY.")
            plan_str = self.agent.clean_markdown(plan_raw)
            json_match = re.search(r'(\{.*\})', plan_str, re.DOTALL)
            if json_match:
                plan_str = json_match.group(1)
            
            plan = json.loads(plan_str)
            logger.info(f"📦 Visual Plan Received.")
            
            enhanced_content = content
            
            # 1. Tier 1: Hero Image (No Reuse)
            hero = plan.get('hero')
            if hero:
                logger.info(f"🎬 Generating Hero Image for {slug} (Tier 1: NEVER REUSE)")
                vap_prompt = f"{hero['v_prompt']} professional photography, corporate style."
                image_url_or_path = self.gemini.generate_image(vap_prompt)
                
                if image_url_or_path:
                    local_filename = hero['filename']
                    local_path = os.path.join(self.assets_dir, local_filename)
                    if self.gemini.download_image(image_url_or_path, local_path):
                        if "---" in enhanced_content:
                            parts = enhanced_content.split("---", 2)
                            if len(parts) >= 3:
                                frontmatter = parts[1]
                                content_body = parts[2]
                                lines = frontmatter.split('\n')
                                new_fm_lines = []
                                image_found = False
                                for line in lines:
                                    if line.strip().startswith("image:"):
                                        if not image_found:
                                            new_fm_lines.append(f"image: /assets/images/posts/{local_filename}")
                                            image_found = True
                                        continue
                                    new_fm_lines.append(line)
                                if not image_found:
                                    new_fm_lines.append(f"image: /assets/images/posts/{local_filename}")
                                updated_fm = "\n".join(new_fm_lines)
                                enhanced_content = f"---{updated_fm}\n---{content_body}"
                                logger.info(f"✅ Hero image updated: {local_filename}")
                                decision_logger.log(
                                    "Visuals Director", "Hero Image Selection (Tier 1)", 
                                    f"Generated new unique hero image {local_filename}", 
                                    f"Prompt: {vap_prompt}"
                                )
            
            # 2. Process Inline Visuals (Tiers 2, 3, 4)
            for item in plan.get('inline', []):
                context_match = item.get('context_match')
                logger.info(f"🎨 Processing Inline Visual for: {context_match}")
                insertion_md = ""
                
                tool_type = item.get('tool', '').lower()
                if any(x in tool_type for x in ['image', 'gemini', 'cogview', 'ai image']):
                    v_prompt = item['v_prompt']
                    
                    # Dedup check
                    if f"{item['filename']}" in enhanced_content:
                        continue

                    # Tier 2: Vector Search in IKG
                    query_text = f"{v_prompt} {context_match}"
                    vault_match = self.ikg.query_vault(query_text, threshold=0.85, max_usage=5)
                    
                    if vault_match:
                        logger.info(f"♻️ [Tier 2] Reusing Vault Image: {vault_match['asset_id']}")
                        local_fn = os.path.basename(vault_match['file_path'])
                        self.ikg.increment_usage(vault_match['asset_id'], slug)
                        insertion_md = f"\n\n![{vault_match.get('alt_text', item.get('alt'))}](/assets/images/vault/{local_fn})\n\n"
                        decision_logger.log(
                            "Visuals Director", "Inline Image (Tier 2)", 
                            f"Reused vault image: {local_fn}", 
                            f"Context matched strongly. Prompt: {query_text[:50]}"
                        )
                    else:
                        abstract_terms = ['emotion', 'abstract', 'economy', 'concept', 'inflation', 'chart', 'loss', 'down downturn']
                        is_abstract = any(t in query_text.lower() for t in abstract_terms)
                        
                        if is_abstract and self.unsplash.enabled:
                            logger.info(f"📷 [Tier 3] Fetching Stock Image for Abstract Concept: {v_prompt}")
                            stock_res = self.unsplash.search_image(v_prompt)
                            if stock_res and stock_res.get('url'):
                                dl_path = self.unsplash.download_to_assets(stock_res['url'], item['filename'])
                                if dl_path:
                                    # Register to IKG
                                    node_data = {
                                        "asset_id": item['filename'].replace('.webp', '').replace('.jpg', ''),
                                        "file_path": dl_path,
                                        "alt_text": item.get('alt', v_prompt),
                                        "semantic_description": v_prompt,
                                        "topics": [metadata.get('intent', 'general')] if metadata else [],
                                        "source": 'unsplash',
                                        "usage_count": 1,
                                        "used_in": [slug]
                                    }
                                    node = ImageNode(**node_data)
                                    self.ikg.register_image(node)
                                    # Path logic - unsplash downloads to /assets/images/visuals/
                                    insertion_md = f"\n\n![{item.get('alt', v_prompt)}]({dl_path})\n\n"
                                    decision_logger.log(
                                        "Visuals Director", "Inline Image (Tier 3)", 
                                        "Downloaded Free Stock Image", 
                                        f"Abstract concept detected ({v_prompt[:30]}). Downgraded request to free Unsplash API."
                                    )
                        else:
                            logger.info(f"✨ [Tier 4] Generating Proprietary Image: {v_prompt}")
                            vap_prompt = f"{v_prompt} professional photography."
                            url_or_path = self.gemini.generate_image(vap_prompt)
                            if url_or_path:
                                local_fn = item['filename']
                                local_p = os.path.join(self.vault_dir, local_fn)
                                if self.gemini.download_image(url_or_path, local_p):
                                    # Register node to IKG
                                    asset_id = local_fn.replace('.webp', '')
                                    node = ImageNode(
                                        asset_id=asset_id,
                                        file_path=f"/assets/images/vault/{local_fn}",
                                        alt_text=item.get('alt', v_prompt),
                                        semantic_description=vap_prompt,
                                        topics=[metadata.get('intent', 'general')] if metadata else [],
                                        source='gemini',
                                        usage_count=1,
                                        used_in=[slug]
                                    )
                                    self.ikg.register_image(node)
                                    insertion_md = f"\n\n![{item.get('alt')}](/assets/images/vault/{local_fn})\n\n"
                                    decision_logger.log(
                                        "Visuals Director", "Inline Image (Tier 4)", 
                                        f"Generated New Proprietary Image {local_fn}", 
                                        f"No vault match, domain specific request. Prompt: {vap_prompt}"
                                    )
                                    time.sleep(10) # API respect
                    
                elif item['tool'] == 'chart':
                    path = self.chart_builder.build_price_chart(title=item.get('alt'))
                    if path:
                        insertion_md = f"\n\n{{% include_relative {path.replace('/assets/', '')} %}}\n\n"

                elif item['tool'] == 'table':
                    fee_data = self._get_fee_data()
                    if fee_data:
                        html_table = self.gt_builder.build_fee_table(fee_data)
                        if html_table:
                            insertion_md = f"\n\n{html_table}\n\n"

                if insertion_md:
                    enhanced_content = self._find_and_insert(enhanced_content, context_match, insertion_md)

            return enhanced_content

        except Exception as e:
            logger.error(f"Visual enhancement failed for {slug}: {e}")
            import traceback
            traceback.print_exc()
            return content

    def _find_and_insert(self, content, context_match, insertion):
        if not context_match: return content
        context_match = context_match.lower().replace('#', '').replace('*', '').strip()
        lines = content.split('\n')
        best_match_idx = -1
        
        for i, line in enumerate(lines):
            clean_line = line.replace('\\n', '\n').strip()
            if clean_line.startswith("#"):
                header_text = clean_line.replace("#", "").replace("*", "").strip().lower()
                header_text = re.sub(r'^\d+\.\s*', '', header_text)
                if context_match in header_text or header_text in context_match:
                    best_match_idx = i
                    break
        
        if best_match_idx != -1:
            lines[best_match_idx] = f"{lines[best_match_idx]}{insertion}"
            return "\n".join(lines)
        return content

    def _load_company_data(self):
        try:
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../data/shared/facts'))
            path = os.path.join(base_dir, "company_profiles.json")
            if os.path.exists(path):
                with open(path, 'r') as f:
                    return json.load(f).get("companies", {})
            return {}
        except Exception: return {}

    def _get_fee_data(self):
        companies = self._load_company_data()
        data = []
        for n, d in companies.items():
            fees = d.get("fees", {})
            data.append({
                "Company": n, "Setup Fee": fees.get("setup_fee", "Contact"),
                "Annual Fees": fees.get("annual_fee", "Contact"),
                "Storage Fees": fees.get("storage_fee", "Contact")
            })
        return data

if __name__ == "__main__":
    pass
