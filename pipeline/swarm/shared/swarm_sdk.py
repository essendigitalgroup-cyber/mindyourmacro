import os
import logging
import re
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Model Registry
# Note: These values must be consistent with AGENTS.md
MODELS = {
    "Scout": "google/gemini-2.0-flash-001",
    "Judge": "deepseek/deepseek-r1",
    "Strategist": "meta-llama/llama-3.3-70b-instruct",
    "Orion": "google/gemini-2.0-flash-001", # Gemini 2.0 Flash (Narrative)
    "Statistician": "google/gemini-2.0-flash-001",
    "Encoder": "google/gemini-2.0-flash-001", # New Agent for dense summaries
    "Publisher": "arcee-ai/trinity-large",
    "Sniper": "xiaomi/mimo-v2-flash",
    "Diplomat": "meta-llama/llama-3.1-70b-instruct",
    "Closer": "arcee-ai/trinity-large",
    "Observer": "meta-llama/llama-3.1-8b-instruct",
    "Inspector": "google/gemini-2.0-flash-001",  # Metadata validation + schema injection
    "Visuals Director": "google/gemini-2.0-flash-001",
    "Consultant": "anthropic/claude-3.5-sonnet",
    "Holistic Editor": "anthropic/claude-3.5-sonnet",
    "Expert Report Writer": "anthropic/claude-3.5-sonnet",
    "Reviewer": "anthropic/claude-3.5-sonnet"
}

class SwarmAgent:
    """
    A lightweight wrapper for OpenRouter API calls, handling model selection and cost-effective execution.
    """
    def __init__(self, agent_name: str):
        """
        Initialize the agent with its assigned model.
        
        Args:
            agent_name (str): The name of the agent (e.g., 'Scout', 'Orion').
        """
        self.agent_name = agent_name
        self.model_id = MODELS.get(agent_name)
        
        if not self.model_id:
            logger.warning(f"Agent '{agent_name}' not found in registry. Defaulting to 'google/gemini-2.0-flash-001'.")
            self.model_id = "google/gemini-2.0-flash-001"
            
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.mock_mode = False
        
        if not self.api_key:
            logger.warning("OPENROUTER_API_KEY not found. Switching to MOCK MODE for testing.")
            self.mock_mode = True
            self.client = None
        else:
            # Initialize OpenAI client pointing to OpenRouter
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=self.api_key,
            )
            logger.info(f"Initialized agent: {self.agent_name} using model: {self.model_id}")

    def clean_markdown(self, text: str) -> str:
        """
        Strips triple backtick wrappers (e.g., ```markdown ... ```) from LLM responses.
        """
        if not text:
            return text
            
        # Remove ```markdown and ``` tags
        cleaned = re.sub(r'^```markdown\s*', '', text, flags=re.IGNORECASE)
        cleaned = re.sub(r'^```\w*\s*', '', cleaned)
        cleaned = re.sub(r'\s*```$', '', cleaned)
        
        return cleaned.strip()

    def think(self, prompt: str, system_message: str = "You are a helpful AI assistant.", temperature: float = 0.7) -> str:
        """
        Execute a completion request to the assigned model or return mock data.
        """
        if self.mock_mode:
            logger.info(f"[MOCK] Agent {self.agent_name} is processing a request...")
            # Return plausible mock data depending on the agent
            if self.agent_name == "Scout":
                return '["gold vs bitcoin reddit", "best inflation hedges 2026", "how to buy physical gold anonymous"]'
            elif self.agent_name == "Judge":
                return '{"scores": {"contrarian": 8, "monetization": 9, "viral": 9}, "total_score": 26, "verdict": "APPROVED", "critique": "High viral potential."}'
            elif self.agent_name == "Strategist":
                return json.dumps({
                    "keyword": "mock keyword",
                    "brief_id": "mock_id",
                    "title": "Mock Title",
                    "intent": "Informational",
                    "lsi_keywords": ["LSI 1", "LSI 2"],
                    "outline": [{"tag": "h2", "text": "Mock Header", "notes": "Notes"}],
                    "data_requirement": "Mock Data Table",
                    "voice_notes": "No fluff."
                })
            elif self.agent_name == "Orion":
                return "# Mock Article\n\nThis is a mock article generated for pipeline testing. {{INSERT_DATA_TABLE}}\n\nMore mock content here."
            elif self.agent_name == "Statistician":
                return "| Mock Data | Value |\n|---|---|\n| 1 | 2 |"
            else:
                return "Mock response for " + self.agent_name

        try:
            logger.debug(f"Thinking with prompt length: {len(prompt)}")
            
            import time
            import openai
            for attempt in range(3):
                try:
                    print(f"DEBUG: [SDK] Requesting completion for {self.model_id} (Attempt {attempt+1})...")
                    completion = self.client.chat.completions.create(
                        model=self.model_id,
                        messages=[
                            {"role": "system", "content": system_message},
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=8192,
                        temperature=temperature,
                    )
                    print("DEBUG: [SDK] Completion received.")
                    break
                except openai.APIConnectionError as e:
                    logger.warning(f"Connection error on attempt {attempt+1}: {e}")
                    time.sleep(5)
                except Exception as e:
                    logger.error(f"Error during execution for {self.agent_name}: {e}")
                    raise
            else:
                raise Exception("Failed to connect to OpenRouter after 3 attempts.")

            response_content = completion.choices[0].message.content
            print(f"DEBUG: [SDK] Response extracted (len: {len(response_content) if response_content else 0})")
            
            if completion.usage:
                logger.info(f"Usage: {completion.usage.prompt_tokens} in + {completion.usage.completion_tokens} out = {completion.usage.total_tokens} total tokens.")
                
            return response_content
        except Exception as e:
            logger.error(f"Error during execution for {self.agent_name}: {e}")
            raise
            raise

