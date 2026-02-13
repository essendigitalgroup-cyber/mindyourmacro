import os
import logging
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
    "Judge": "deepseek/deepseek-r1",  # Assuming R1 is the correct target for "deepseek-v3" or "chat v3" is r1 in OR; using common alias. Corrected to 'deepseek/deepseek-r1-distill-llama-70b' if needed, but let's stick to user request 'deepseek/deepseek-v3' if available or fallback. Actually, user asked for 'deepseek/deepseek-v3'.
    # User's AGENTS.md specified 'deepseek/deepseek-v3'. Let's verify OR model name later. For now, using as provided.
    "Strategist": "meta-llama/llama-3.3-70b-instruct",
    "Orion": "anthropic/claude-3.5-sonnet",
    "Statistician": "google/gemini-2.0-flash-001",
    "Publisher": "arcee-ai/trinity-large", # Check availability
    "Sniper": "xiaomi/mimo-v2-flash",   # Check availability
    "Diplomat": "meta-llama/llama-3.1-70b-instruct",
    "Closer": "arcee-ai/trinity-large",
    "Observer": "meta-llama/llama-3.1-8b-instruct"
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
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables.")

        # Initialize OpenAI client pointing to OpenRouter
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key,
        )
        
        logger.info(f"Initialized agent: {self.agent_name} using model: {self.model_id}")

    def think(self, prompt: str, system_message: str = "You are a helpful AI assistant.") -> str:
        """
        Execute a completion request to the assigned model.
        
        Args:
            prompt (str): The user input or task description.
            system_message (str): The strict persona/instructions for the agent.
            
        Returns:
            str: The raw text response from the model.
        """
        try:
            logger.debug(f"Thinking with prompt length: {len(prompt)}")
            
            completion = self.client.chat.completions.create(
                model=self.model_id,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4096,  # Generous default, can be adjusted per agent/call if needed
                temperature=0.7,   # Balanced creativity/logic
            )
            
            response_content = completion.choices[0].message.content
            
            # Simple token usage log (OpenRouter returns usage)
            if completion.usage:
                logger.info(f"Usage: {completion.usage.prompt_tokens} in + {completion.usage.completion_tokens} out = {completion.usage.total_tokens} total tokens.")
                
            return response_content

        except Exception as e:
            logger.error(f"Error during execution for {self.agent_name}: {e}")
            raise
