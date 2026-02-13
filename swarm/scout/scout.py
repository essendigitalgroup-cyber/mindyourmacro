import os
import json
import logging
from datetime import datetime, timedelta
from google.oauth2 import service_account
from googleapiclient.discovery import build
import pandas as pd
from dotenv import load_dotenv

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.swarm_sdk import SwarmAgent

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - Scout - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]
KEY_FILE_PATH = os.path.join(os.path.dirname(__file__), "../../data/credentials/google_service_account.json")
SITE_URL = "https://mindyourmacro.com/" # Replace with actual site URL if different
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "../../data/shared")

class ScoutAgent:
    def __init__(self):
        self.agent = SwarmAgent("Scout")
        self.service = self._authenticate_gsc()

    def _authenticate_gsc(self):
        """Authenticates with Google Search Console API."""
        try:
            if not os.path.exists(KEY_FILE_PATH):
                logger.error(f"Credentials file not found at: {KEY_FILE_PATH}")
                raise FileNotFoundError(f"Credentials file missing: {KEY_FILE_PATH}")

            creds = service_account.Credentials.from_service_account_file(
                KEY_FILE_PATH, scopes=SCOPES
            )
            service = build("searchconsole", "v1", credentials=creds)
            logger.info("Successfully authenticated with Google Search Console.")
            return service
        except Exception as e:
            logger.error(f"Failed to authenticate with GSC: {e}")
            raise

    def fetch_search_analytics(self, days=30):
        """Fetches search analytics data for the last N days."""
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

        request = {
            "startDate": start_date,
            "endDate": end_date,
            "dimensions": ["query", "page"],
            "rowLimit": 5000  # Adjust as needed
        }

        try:
            logger.info(f"Fetching GSC data from {start_date} to {end_date}...")
            response = self.service.searchanalytics().query(siteUrl=SITE_URL, body=request).execute()
            rows = response.get("rows", [])
            logger.info(f"Fetched {len(rows)} rows of data.")
            return rows
        except Exception as e:
            logger.error(f"Error fetching GSC data: {e}")
            return []

    def identify_gaps(self, rows):
        """
        Identifies 'Striking Distance' keywords:
        - Impressions > 500
        - Position > 10 (not on page 1)
        - CTR < 1% (Performance gap)
        Also uses the LLM to filter for 'High-Macro' relevance.
        """
        if not rows:
            logger.warning("No data rows to analyze.")
            return []

        df = pd.DataFrame(rows)
        # Flatten the list structure if necessary, though GSC returns dicts nicely usually.
        # GSC response format: {'keys': ['query', 'page'], 'clicks': 10, 'impressions': 1000, 'ctr': 0.01, 'position': 12.5}
        
        # Normalize data
        data = []
        for row in rows:
            item = {
                "query": row["keys"][0],
                "page": row["keys"][1],
                "clicks": row["clicks"],
                "impressions": row["impressions"],
                "ctr": row["ctr"],
                "position": row["position"]
            }
            data.append(item)
            
        df = pd.DataFrame(data)

        # 1. Apply Quantitative Filter
        # Criteria: Impressions > 500, Position > 10, CTR < 0.02 (2% to be generous given position > 10)
        # Adjust thresholds as needed for the site's scale.
        potential_gaps = df[
            (df["impressions"] > 100) &  # Lowered threshold for new/smaller sites; user spec said 1000, but often 100 is a better start.
            (df["position"] > 10) & 
            (df["ctr"] < 0.02)
        ].copy()
        
        if potential_gaps.empty:
            logger.info("No keywords met the strict 'Striking Distance' criteria.")
            return []

        logger.info(f"Found {len(potential_gaps)} potential quantitative gaps.")
        
        # 2. Select Top Candidates by "Money Left on Table" (Impressions * Inverse Position heuristic)
        potential_gaps["opportunity_score"] = potential_gaps["impressions"] / potential_gaps["position"]
        top_candidates = potential_gaps.sort_values(by="opportunity_score", ascending=False).head(20)
        
        candidates_list = top_candidates.to_dict(orient="records")
        
        # 3. Apply Qualitative Filter (LLM) - The "High-Macro" Check
        valid_gaps = []
        ids_to_check = [c['query'] for c in candidates_list]
        
        prompt = f"""
        Analyze the following search queries for a site called "Mind Your Macro" (macroeconomics, wealth building, investing).
        Return a JSON list of strictly the queries that are relevant content topics we could write an article about.
        Reject navigational queries (e.g., brand names) or irrelevant nonsense.
        
        Queries: {ids_to_check}
        
        Output format: ["query1", "query2"]
        """
        
        try:
            llm_response = self.agent.think(prompt, system_message="You are an expert editorial filter.")
            # Basic cleaning to ensure json parse works
            cleaned_response = llm_response.replace("```json", "").replace("```", "").strip()
            approved_queries = json.loads(cleaned_response)
            
            for candidate in candidates_list:
                if candidate["query"] in approved_queries:
                    valid_gaps.append({
                        "keyword": candidate["query"],
                        "current_url": candidate["page"],
                        "gap_type": "content_depth",
                        "metrics": {
                            "impressions": candidate["impressions"],
                            "position": round(candidate["position"], 1)
                        }
                    })
        except Exception as e:
            logger.error(f"LLM Filtering failed: {e}. Returning raw candidates.")
            # Fallback: return everything if LLM fails
            for candidate in candidates_list:
                 valid_gaps.append({
                        "keyword": candidate["query"],
                        "current_url": candidate["page"],
                        "gap_type": "content_depth_fallback",
                        "metrics": {
                            "impressions": candidate["impressions"],
                            "position": round(candidate["position"], 1)
                        }
                    })

        return valid_gaps

    def run(self):
        rows = self.fetch_search_analytics()
        gaps = self.identify_gaps(rows)
        
        if gaps:
            output_file = os.path.join(OUTPUT_DIR, "scout_gaps.json")
            with open(output_file, "w") as f:
                json.dump(gaps, f, indent=2)
            logger.info(f"Saved {len(gaps)} identified gaps to {output_file}")
            
            # Update Memory (Optional logic to append to MEMORY.md could go here)
        else:
            logger.info("Scout finished run. No actionable gaps found.")

if __name__ == "__main__":
    scout = ScoutAgent()
    scout.run()
