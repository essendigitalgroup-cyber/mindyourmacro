import os
import logging
import json
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.tools.unsplash_tool import UnsplashTool
from swarm.tools.viz_tools import GreatTablesBuilder, PlotlyBuilder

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
            
            enhanced_content = content
            
            # Helper for strict & fuzzy matching
            def find_and_insert(content, context_match, insertion):
                # 1. Exact Match
                target = f"## {context_match}"
                if target in content:
                    return content.replace(target, f"{target}{insertion}")
                
                # 2. Fuzzy Match (Case insensitive, ignore numbers like "1. Introduction")
                # Split content into lines to find the header
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if line.startswith("##"):
                        # Normalize header: remove params, lowercase, strip numbers
                        header_text = line.replace("#", "").strip().lower()
                        # Remove leading numbers "1. ", "2. "
                        import re
                        header_text = re.sub(r'^\d+\.\s*', '', header_text)
                        
                        match_text = context_match.lower().strip()
                        
                        if match_text in header_text:
                            logger.info(f"Fuzzy key match: '{context_match}' found in '{line}'")
                            lines[i] = f"{line}{insertion}"
                            return "\n".join(lines)
                
                # 3. Fallback: Insert after first paragraph if "Introduction" or similar
                if "intro" in context_match.lower():
                    # Find first paragraph break
                    parts = content.split('\n\n')
                    if len(parts) > 1:
                        parts.insert(1, insertion)
                        return "\n\n".join(parts)

                logger.warning(f"Could not find insert location for '{context_match}'")
                return content

            for item in plan:
                logger.info(f"🎨 Executing Visual Item: {item}")
                
                insertion_md = ""

                # 1. Unsplash
                if item['tool'] == 'unsplash':
                    res = self.unsplash.search_image(item['query'])
                    if res:
                        # Download locally
                        filename = f"{item['query'].replace(' ', '_')}.jpg"
                        local_path = self.unsplash.download_to_assets(res['url'], filename)
                        if local_path:
                            insertion_md = f"\n\n![{res['description']}]({local_path})\n*Credit: {res['credit']}*\n\n"
                
                # 2. Chart
                elif item['tool'] == 'chart':
                    path = self.chart_builder.build_price_chart(ticker=item.get('ticker', 'GC=F'), title=item.get('title'))
                    if path:
                        insertion_md = f"\n\n{{% include_relative {path.replace('/assets/', '')} %}}\n\n"

                # 3. Table
                elif item['tool'] == 'table':
                    fee_data = self._get_fee_data()
                    if fee_data:
                        html_table = self.gt_builder.build_fee_table(fee_data)
                        if html_table:
                            insertion_md = f"\n\n{html_table}\n\n"

                # Execute Insertion
                if insertion_md:
                    enhanced_content = find_and_insert(enhanced_content, item['context_match'], insertion_md)
            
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
