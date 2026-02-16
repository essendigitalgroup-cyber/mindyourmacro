import os
import logging
from swarm.shared.swarm_sdk import SwarmAgent

logging.basicConfig(level=logging.INFO, format='%(asctime)s - Editor - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HolisticEditorAgent:
    def __init__(self):
        self.agent = SwarmAgent("Holistic Editor")

    def edit_draft(self, full_content, metadata=None):
        """
        Reads the full draft and performs a holistic edit.
        Focus: Transitions, Redundancy, Tone Consistency.
        """
        intent = metadata.get('intent', 'Informational') if metadata else 'Informational'
        voice = metadata.get('voice', 'Authoritative') if metadata else 'Authoritative'

        prompt = f"""
        You are the Editor-in-Chief.
        Your task is to polish this final draft into a world-class article.
        
        This article was written section-by-section by AI agents. It might feel "assembled" or "choppy".
        
        GOALS:
        1. **Smooth Transitions:** Ensure sections flow logically into one another. Add transitional phrases where needed.
        2. **Global Redundancy Check:** If the same specific fact (e.g. "Augusta $50 setup") appears in multiple sections, DELETE it from the later sections, leaving only the reference in the "Fee Section".
        3. **Tone Consistency:** Ensure the voice is consistently "{voice}".
        4. **Formatting:** Fix any broken markdown or weird spacing.
        
        DO NOT summarily delete large chunks of useful content. Only delete repetition.
        DO NOT remove the "Tactical Action Plan" or "TL;DR".
        
        DRAFT CONTENT:
        {full_content}
        
        OUTPUT:
        The fully edited Markdown article.
        """
        try:
            # High context window needed here.
            # Using default model (likely Gemini Pro/Flash) which has large context.
            edited_content = self.agent.think(prompt, system_message="Editor-in-Chief")
            
            # Safety check: If response is suspiciously short, fallback to original
            if len(edited_content) < len(full_content) * 0.7:
                logger.warning("Editor reduced content by >30%. Possible error. Reverting to draft.")
                return full_content
                
            return self.agent.clean_markdown(edited_content)
        except Exception as e:
            logger.error(f"Holistic edit failed: {e}")
            return full_content

if __name__ == "__main__":
    # Test
    editor = HolisticEditorAgent()
    sample = "# Title\n\nSection 1\nHello.\n\nSection 2\nAs mentioned in Section 1, Hello."
    print(editor.edit_draft(sample))
