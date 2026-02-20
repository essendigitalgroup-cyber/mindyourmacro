import os
import sys
import logging

# Add pipeline root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from swarm.visuals.gemini_client import GeminiClient
from dotenv import load_dotenv

# Explicitly load .env
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../.env')))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TieredTest")

def test_tiered():
    client = GeminiClient()
    prompt = "A high-end professional photo of a silver bullion coin on a reflective surface, 8k, sharp focus."
    
    print(f"🎬 Testing Tiered Image Generation...")
    result_path = client.generate_image(prompt)
    
    if result_path and os.path.exists(result_path):
        print(f"✅ SUCCESS: Image generated at {result_path}")
    else:
        print(f"❌ FAILED: All tiers exhausted.")

if __name__ == "__main__":
    test_tiered()
