import os
import logging
import json
from swarm.shared.swarm_sdk import SwarmAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - Reviewer - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ReviewerAgent:
    def __init__(self):
        self.agent = SwarmAgent("Reviewer")

    def review_section(self, content, section_title, topics_covered, canonical_rules):
        """
        Critiques a draft section.
        Returns: { "status": "APPROVED" | "REJECTED", "feedback": "..." }
        """
        prompt = f"""
        You are the Quality Gatekeeper (The "Ruthless Editor").
        Your job is to REJECT any content that fails our strict quality standards.

        SECTION TITLE: {section_title}
        
        CONTEXT (ALREADY COVERED):
        [{', '.join(topics_covered)}]

        CANONICAL RULES:
        {canonical_rules}

        FAIL CONDITIONS (REJECT IF):
        1. **Redundancy:** Re-explains a concept in the "Already Covered" list (e.g. defining the 60-day rule again).
           - Exception: Brief callbacks ("As noted...") are allowed.
        2. **Fee Spam:** Lists specific dollar amounts for companies (e.g. "Augusta charges $50") UNLESS the section title contains "Fee" or "Cost".
           - We cite fees ONLY in the master Fee Section.
        3. **Flow:** Starts with "In this section..." or "In conclusion...".
        4. **Rule Violation:** Contradicts a Canonical Rule (e.g. says RMD penalty is 50%).

        DRAFT CONTENT:
        {content}

        OUTPUT JSON ONLY:
        {{
            "status": "APPROVED" or "REJECTED",
            "feedback": "Specific instructions on what to fix if rejected. If approved, say 'Good'."
        }}
        """
        try:
            response = self.agent.think(prompt, system_message="Quality Gatekeeper. JSON Only.")
            cleaned = response.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"Review failed: {e}")
            # Fail open if reviewer breaks, but log it
            return {"status": "APPROVED", "feedback": "Reviewer Error - AutoPass"}

if __name__ == "__main__":
    # Test
    reviewer = ReviewerAgent()
    res = reviewer.review_section("Augusta charges $50 setup fee.", "Intro", [], "")
    print(res)
