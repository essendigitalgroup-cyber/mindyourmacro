
import logging
from typing import List, Set, Dict

logger = logging.getLogger(__name__)

class ContentContext:
    """
    A living memory object that tracks what has been written across article sections.
    It is passed to the writer to prevent redundancy and ensuring narrative flow.
    """
    def __init__(self):
        self.sections_written: List[Dict] = []
        self.concepts_covered: Set[str] = set()
        self.metaphors_used: Set[str] = set()
        self.search_intents_addressed: Set[str] = set()
        self.mentioned_entities: Set[str] = set()
        
    def add_section(self, title: str, content: str, concepts: List[str] = None):
        """Register a written section into memory."""
        self.sections_written.append({
            "title": title,
            "preview": content[:200] + "...", # Store snippet for reference
            "full_length": len(content)
        })
        
        if concepts:
            self.concepts_covered.update([c.lower() for c in concepts])
            
        # Basic metaphor tracking (could be enhanced with NLP)
        if "hidden tax" in content.lower():
            self.metaphors_used.add("hidden_tax")
        if "monetary arson" in content.lower():
            self.metaphors_used.add("monetary_arson")
        if "ponzi" in content.lower():
            self.metaphors_used.add("ponzi")

    def get_anti_redundancy_instructions(self) -> str:
        """Returns a prompt string telling the AI what NOT to write."""
        if not self.sections_written:
            return ""
            
        previous_titles = [s['title'] for s in self.sections_written]
        instructions = [
            f"You have already written the following sections: {', '.join(previous_titles)}.",
            "DO NOT repeat definitions or concepts fully explained in these sections.",
            "Maintain narrative continuity with the previous text."
        ]
        
        if self.metaphors_used:
            cleaned_metaphors = [m.replace("_", " ") for m in self.metaphors_used]
            instructions.append(f"You have already used these metaphors: {', '.join(cleaned_metaphors)}. DO NOT use them again.")
            
        return "\n".join(instructions)

    def to_dict(self):
        """Serialize mostly for logging/debugging."""
        return {
            "sections_count": len(self.sections_written),
            "concepts": list(self.concepts_covered),
            "metaphors": list(self.metaphors_used)
        }
