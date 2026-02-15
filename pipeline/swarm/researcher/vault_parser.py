
import os
import re
import logging
from datetime import datetime

# Ensure swarm package is accessible
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from swarm.shared.constants import PIPELINE_ROOT

logger = logging.getLogger(__name__)

VAULT_DIR = os.path.join(PIPELINE_ROOT, "data", "vault")

class VaultParser:
    """
    Parses the Markdown Research Vault to return structured data for re-use.
    Enabled the 'Start from existing research' workflow.
    """
    def __init__(self, date=None):
        self.date = date or datetime.now().strftime("%Y-%m-%d")
        self.vault_path = os.path.join(VAULT_DIR, f"{self.date}_research_vault.md")

    def find_session(self, topic_query):
        """
        Scans today's vault for a session matching the topic query.
        Returns dict with keys: 'raw_context', 'stats', 'sources'.
        """
        if not os.path.exists(self.vault_path):
            return None

        try:
            with open(self.vault_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Split vault into sessions based on H2 headers
            # Format: ## Session: [Topic Name] (HH:MM:SS)
            sessions = re.split(r'^## Session: ', content, flags=re.MULTILINE)

            for session_block in sessions:
                if not session_block.strip():
                    continue

                # 1. Check if Topic Matches
                # The first line is the topic + timestamp
                lines = session_block.split('\n')
                header = lines[0]
                
                # Simple containment check. 
                # e.g. input "Macroeconomic Trends" matches "The Ultimate Guide — Macroeconomic Trends (12:00:00)"
                if topic_query.lower() in header.lower():
                    logger.info(f"Vault Hit: Found existing research for '{topic_query}'")
                    return self._parse_session_block(session_block)

            return None

        except Exception as e:
            logger.error(f"Error parsing vault: {e}")
            return None

    def _parse_session_block(self, block):
        """Extracts data from a specific session block."""
        data = {
            "raw_context": "",
            "stats": [],
            "sources": []
        }

        # Extract Raw Context (in <details>)
        # Regex to capture content between summary closing and details closing
        context_pattern = r'<details>[\s\S]*?<summary>.*?</summary>([\s\S]*?)</details>'
        match = re.search(context_pattern, block)
        if match:
            data['raw_context'] = match.group(1).strip()
        else:
            # If no details block, try to grab everything? No, unsafe.
            pass

        # Extract Stats
        # Look for lines under "### Key Facts & Statistics"
        lines = block.split('\n')
        in_stats = False
        in_sources = False
        
        for line in lines:
            line = line.strip()
            
            # State Management
            if "### Key Facts & Statistics" in line:
                in_stats = True
                in_sources = False
                continue
            elif "### Sources" in line:
                in_stats = False
                in_sources = True
                continue
            elif line.startswith("### "):
                in_stats = False
                in_sources = False
                continue

            # Capture Logic
            if in_stats and line.startswith("- "):
                clean_stat = line[2:].strip()
                if clean_stat and "*No specific statistics*" not in clean_stat:
                    data['stats'].append(clean_stat)
            
            if in_sources and line.startswith("- "):
                url = line[2:].strip()
                if url.startswith("http"):
                    data['sources'].append(url)

        return data
