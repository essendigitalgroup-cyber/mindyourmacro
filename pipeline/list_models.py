import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

print("Listing available models with actions:")
for model in client.models.list():
    print(f"- {model.name}: {model.supported_actions}")
