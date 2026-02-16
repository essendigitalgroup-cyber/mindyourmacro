import os
import logging
import json
from swarm.shared.swarm_sdk import SwarmAgent
from swarm.shared.constants import BRIEFS_DIR

logging.basicConfig(level=logging.INFO, format='%(asctime)s - Verifier - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VerifierAgent:
    def __init__(self):
        self.agent = SwarmAgent("Fact Verifier")
        self.canonical_data = self._load_canonical_data()

    def _load_canonical_data(self):
        """Loads rules and company profiles."""
        data = ""
        try:
            base_dir = os.path.dirname(BRIEFS_DIR)
            facts_path = os.path.join(base_dir, "facts", "company_profiles.json")
            rules_path = os.path.join(base_dir, "facts", "rules.json")
            
            if os.path.exists(facts_path):
                with open(facts_path, 'r') as f:
                    facts = json.load(f)
                data += f"\nCOMPANY FACTS:\n{json.dumps(facts.get('companies', {}), indent=2)}\n"
            
            if os.path.exists(rules_path):
                with open(rules_path, 'r') as f:
                    rules = json.load(f)
                data += f"\nREGULATORY RULES:\n{json.dumps(rules, indent=2)}\n"
                
        except Exception as e:
            logger.error(f"Failed to load canonical data: {e}")
        return data

    def verify_and_correct(self, content):
        """
        Verifies claims in the content against canonical data and Auto-Corrects them.
        """
        if not self.canonical_data:
            return content

        prompt = f"""
        You are the Fact Checker.
        Your job is to VERIFY specific claims in the text against the CANONICAL SOURCE OF TRUTH.
        
        CANONICAL SOURCE OF TRUTH (TRUST THIS 100%):
        {self.canonical_data}
        
        CRITICAL CHECKS:
        1. **Regulatory Claims:** Check ALL numbers/percentages/dates against the `REGULATORY RULES` above.
           - *Example:* If text says "RMD Penalty is 50%", check the Rules. If Rules say "25%", CORRECT IT.
        2. **Fees:** Check ALL fee amounts against `COMPANY FACTS`.
           - *Example:* If text says "$50 setup", verify against the exact company profile.
        3. **Limits:** Check contribution limits against the Rules.
        
        INSTRUCTIONS:
        - Read the DRAFT CONTENT.
        - Identify any factual claims that contradict the Source of Truth.
        - REWRITE the sentences to match the Truth.
        - Do NOT change style or tone. Only facts.
        - If no errors found, return the content exactly as is.
        
        DRAFT CONTENT:
        {content}
        
        OUTPUT:
        The corrected text (Markdown).
        """
        try:
            corrected_content = self.agent.think(prompt, system_message="Fact Checker")
            
            # Sanity check length
            if len(corrected_content) < len(content) * 0.8:
                logger.warning("Verifier reduced content by >20%. Possible error. Reverting.")
                return content
                
            return self.agent.clean_markdown(corrected_content)
        except Exception as e:
            logger.error(f"Verification failed: {e}")
            return content

if __name__ == "__main__":
    # Test
    verifier = VerifierAgent()
    sample = "The RMD penalty is 50%. Augusta charges $200 for setup."
    print(verifier.verify_and_correct(sample))
