import os
import sys
import logging
import json

# Add pipeline root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from swarm.visuals.gemini_client import GeminiClient
from dotenv import load_dotenv

load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../.env')))

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("DebugViz")

def debug_viz():
    import httpx
    import base64
    
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "google/gemini-2.5-flash-image",
        "messages": [{"role": "user", "content": "A landscape."}],
        "modality": ["image"]
    }
    
    print(f"🎬 Sending isolation request to {payload['model']}...")
    with httpx.Client(timeout=120.0) as client:
        response = client.post(url, headers=headers, json=payload)
    
    print(f"DEBUG: Status {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"DEBUG: Data Keys: {list(data.keys())}")
        message = data["choices"][0]["message"]
        print(f"DEBUG: Message Keys: {list(message.keys())}")
        
        # Imagen-3 often returns images in a separate array or as a URL
        images = message.get("images", [])
        content = message.get("content", "")
        
        if images:
            print(f"✅ SUCCESS: Found image in 'images' array (len: {len(images)})")
            b64_data = images[0]
            with open("/tmp/debug_viz_test.png", "wb") as f:
                f.write(base64.b64decode(b64_data))
        elif "data:image" in content:
            print(f"✅ SUCCESS: Found image in 'content' string")
            b64_data = content.split(",", 1)[1].split('"')[0].strip()
            with open("/tmp/debug_viz_test.png", "wb") as f:
                f.write(base64.b64decode(b64_data))
        else:
            print(f"❌ FAILED: No image found. Content: {content[:100]}")

if __name__ == "__main__":
    debug_viz()
