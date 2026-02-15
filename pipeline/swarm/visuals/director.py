import os
import logging
import json
from swarm.shared.swarm_sdk import SwarmAgent
from pipeline.swarm.tools.unsplash_tool import UnsplashTool
from pipeline.swarm.tools.viz_tools import GreatTablesBuilder, PlotlyBuilder

logging.basicConfig(level=logging.INFO, format='%(asctime)s - Visuals Director - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VisualsDirectorAgent:
    def __init__(self):
        self.agent = SwarmAgent("Visuals Director")
        self.unsplash = UnsplashTool()
        self.gt_builder = GreatTablesBuilder()
        self.chart_builder = PlotlyBuilder()

    def enhance_content(self, content, metadata=None):
        """
        Scans content and inserts visuals (Images, Charts, Tables).
        """
        prompt = f"""
        You are the Art Director.
        Your job is to enhance this text-heavy article with visuals.
        
        AVAILABLE TOOLS:
        1. **Stock Photo:** Use for conceptual topics (inflation, retirement, gold bars).
        2. **Price Chart:** Use ONLY if the text explicitly mentions "price history" or "trend" of Gold/Silver.
        3. **Fee Table:** Use ONLY if the text contains a "Fee Comparison" section with company data.
        
        INSTRUCTIONS:
        - Identify 3-5 best locations for visuals.
        - Prioritize H2 headers.
        - Do NOT over-stuff. One visual per 500 words.
        
        CONTENT PREVIEW (First 2000 chars):
        {content[:2000]}...
        
        OUTPUT JSON PLAN:
        [
            {{ "tool": "unsplash", "query": "gold coins stack", "context_match": "Introduction" }},
            {{ "tool": "chart", "ticker": "GC=F", "title": "Gold Price (5Y)", "context_match": "Price History" }},
            {{ "tool": "table", "data_source": "extracted_fees", "context_match": "Fee Comparison" }}
        ]
        """
        try:
            plan_str = self.agent.think(prompt, system_message="Art Director. JSON Only.")
            plan_str = plan_str.replace("```json", "").replace("```", "").strip()
            plan = json.loads(plan_str)
            
            enhanced_content = content
            
            for item in plan:
                logger.info(f"🎨 Executing Visual Item: {item}")
                
                # 1. Unsplash
                if item['tool'] == 'unsplash':
                    res = self.unsplash.search_image(item['query'])
                    if res:
                        # Download locally
                        filename = f"{item['query'].replace(' ', '_')}.jpg"
                        local_path = self.unsplash.download_to_assets(res['url'], filename)
                        if local_path:
                            # Insert Markdown
                            img_md = f"\n\n![{res['description']}]({local_path})\n*Credit: {res['credit']}*\n\n"
                            # Simple insertion strategy: Append to section match?
                            # For simplicity: We will just log it for now, or append to specific H2?
                            # Complex insertion logic is hard with just string replace.
                            # Better strategy: Replace the H2 header with "H2 + Image".
                            target = f"## {item['context_match']}"
                            if target in enhanced_content:
                                enhanced_content = enhanced_content.replace(target, f"{target}{img_md}")
                
                # 2. Chart
                elif item['tool'] == 'chart':
                    path = self.chart_builder.build_price_chart(ticker=item.get('ticker', 'GC=F'), title=item.get('title'))
                    if path:
                        # Insert HTML/Image ref
                        # Since it's HTML, we might need a Jekyll include or iframe.
                        # For now, let's assume raw HTML include or link.
                        # Actually Plotly exports HTML. Jekyll can include it.
                        chart_md = f"\n\n{{% include_relative {path.replace('/assets/', '')} %}}\n\n"
                        target = f"## {item['context_match']}"
                        if target in enhanced_content:
                            enhanced_content = enhanced_content.replace(target, f"{target}{chart_md}")

                # 3. Table
                elif item['tool'] == 'table':
                    # Extract fees from Canonical Data
                    fee_data = self._get_fee_data()
                    if fee_data:
                        html_table = self.gt_builder.build_fee_table(fee_data)
                        if html_table:
                             # Insert HTML
                            table_md = f"\n\n{html_table}\n\n"
                            target = f"## {item['context_match']}"
                            if target in enhanced_content:
                                enhanced_content = enhanced_content.replace(target, f"{target}{table_md}")
            
            return enhanced_content

        except Exception as e:
            logger.error(f"Visual enhancement failed: {e}")
            return content

    def _load_company_data(self):
        """Loads company profiles for fee extraction."""
        try:
            # Construct path relative to this file
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../data/shared/facts'))
            path = os.path.join(base_dir, "company_profiles.json")
            
            if os.path.exists(path):
                with open(path, 'r') as f:
                    return json.load(f).get("companies", {})
            return {}
        except Exception:
            return {}

    def _get_fee_data(self):
        """Formats company data for the Great Table builder."""
        companies = self._load_company_data()
        data = []
        for name, details in companies.items():
            fees = details.get("fees", {})
            data.append({
                "Company": name,
                "Setup Fee": fees.get("setup_fee", "Contact"),
                "Annual Fees": fees.get("annual_fee", "Contact"),
                "Storage Fees": fees.get("storage_fee", "Contact")
            })
        return data

if __name__ == "__main__":
    director = VisualsDirectorAgent()
    print(director.enhance_content("## Fee Comparison\nHere are the fees."))
