import os
import requests
import logging
from typing import Optional
import base64
from io import BytesIO
from PIL import Image
import shutil
import json

from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

class GeminiClient:
    """
    Tiered Image Generation Client.
    Tier 1: Direct Google GenAI API (Imagen 3).
    Tier 2: OpenRouter API (Google Imagen 4).
    """
    
    def __init__(self, google_api_key: Optional[str] = None, or_api_key: Optional[str] = None):
        # Tier 1: Direct Gemini
        self.google_api_key = google_api_key or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
        self.genai_client = None
        if self.google_api_key:
            try:
                self.genai_client = genai.Client(api_key=self.google_api_key)
                logger.info("Direct Gemini client initialized.")
            except Exception as e:
                logger.warning(f"Failed to initialize direct Gemini client: {e}")

        # Tier 2: OpenRouter
        self.or_api_key = or_api_key or os.environ.get("OPENROUTER_API_KEY")
        self.or_base_url = "https://openrouter.ai/api/v1"
        self.or_model = "google/imagen-4"
        
        if not self.or_api_key:
            logger.warning("OPENROUTER_API_KEY not found in environment. Fallback disabled.")

    def generate_image(self, prompt: str) -> Optional[str]:
        """
        Attempts to generate an image using the tiered fallback system.
        Returns the local path of the generated image.
        """
        # Tier 1: Direct Gemini
        if self.genai_client:
            try:
                logger.info(f"🎨 [Tier 1] Attempting Direct Google Imagen: {prompt[:50]}...")
                response = self.genai_client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_modalities=['IMAGE']
                    )
                )
                
                for part in response.candidates[0].content.parts:
                    if hasattr(part, 'inline_data') and part.inline_data:
                        image_data = base64.b64decode(part.inline_data.data)
                        temp_path = f"/tmp/direct_gemini_{hash(prompt) % 10000}.png"
                        with open(temp_path, 'wb') as f:
                            f.write(image_data)
                        logger.info(f"✅ [Tier 1] Success: {temp_path}")
                        return temp_path
            except Exception as e:
                logger.warning(f"⚠️ [Tier 1] Failed: {e}")

        # Tier 2: OpenRouter
        if self.or_api_key:
            logger.info(f"🎨 [Tier 2] Falling back to OpenRouter: {prompt[:50]}...")
            return self._generate_via_openrouter(prompt)

        logger.error("All image generation tiers failed or were unconfigured.")
        return None

    def _generate_via_openrouter(self, prompt: str) -> Optional[str]:
        """Generate image using OpenRouter's endpoint with modality support."""
        headers = {
            "Authorization": f"Bearer {self.or_api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://mindyourmacro.com",
            "X-Title": "MindYourMacro Visual Director"
        }
        
        # OpenRouter multimodal format for Gemini Image
        payload = {
            "model": "google/gemini-2.5-flash-image", 
            "messages": [
                {
                    "role": "user",
                    "content": f"Generate a professional photorealistic image: {prompt}. Style: Professional corporate photography, natural lighting, sharp focus, 8K quality."
                }
            ],
            "modality": ["image"]
        }
        
        import time
        import httpx
        for attempt in range(3):
            try:
                logger.info(f"🎨 [Tier 2] Requesting OpenRouter {payload['model']} (Attempt {attempt+1})...")
                with httpx.Client(timeout=120.0) as client:
                    response = client.post(f"{self.or_base_url}/chat/completions", headers=headers, json=payload)
                
                if response.status_code == 200:
                    break
                logger.warning(f"OpenRouter attempt {attempt+1} failed ({response.status_code}): {response.text}")
                time.sleep(2)
            except Exception as e:
                logger.warning(f"OpenRouter attempt {attempt+1} encountered error: {e}")
                time.sleep(2)
        else:
            return None

        try:
            data = response.json()
            if "choices" in data and len(data["choices"]) > 0:
                message = data["choices"][0].get("message", {})
                
                # Option 1: Dedicated images array (Observed in curl)
                images = message.get("images", [])
                if images and isinstance(images, list) and len(images) > 0:
                    image_item = images[0]
                    # Structure observed in curl: {"image_url": {"url": "data:image/..."}}
                    if isinstance(image_item, dict) and "image_url" in image_item:
                        image_data = image_item["image_url"].get("url")
                    else:
                        image_data = image_item
                    
                    if image_data:
                        return self._process_image_data(image_data, prompt)
                
                content = message.get("content")
                # Option 2: Multimodal content list
                if isinstance(content, list):
                    for part in content:
                        if isinstance(part, dict) and part.get("type") == "image_url":
                            img_url_data = part.get("image_url", {}).get("url")
                            if img_url_data:
                                return self._process_image_data(img_url_data, prompt)
                
                # Option 3: Text content fallback
                if isinstance(content, str) and "data:image" in content:
                    if "," in content:
                        raw_data = content.split(",", 1)[1]
                        clean_data = raw_data.split('"')[0].split("'")[0].strip()
                        return self._process_image_data(clean_data, prompt, is_base64_only=True)
                    else:
                        base64_start = content.find(";base64,")
                        if base64_start != -1:
                            raw_data = content[base64_start+8:].strip()
                            return self._process_image_data(raw_data, prompt, is_base64_only=True)

                logger.error(f"No image data in response. Content length: {len(str(content))}")
            return None
        except Exception as e:
            logger.error(f"OpenRouter Fallback error: {e}")
            return None

    def _process_image_data(self, data, prompt: str, is_base64_only: bool = False) -> Optional[str]:
        """Handles base64 or URL data from OpenRouter."""
        if isinstance(data, dict):
            # Extract URL if nested in a dict (e.g., {'url': '...'})
            data = data.get("url", "")
            
        if not isinstance(data, str) or not data:
            return None

        temp_path = f"/tmp/or_fallback_{hash(prompt) % 10000}.png"
        
        # Handle data URL prefix
        if data.startswith("data:image"):
            if "," in data:
                data = data.split(",")[1]
            is_base64_only = True
            
        if is_base64_only or (len(data) > 1000 and " " not in data):
            try:
                with open(temp_path, 'wb') as f:
                    f.write(base64.b64decode(data))
                logger.info(f"✅ [Tier 2] Success (base64): {temp_path}")
                return temp_path
            except Exception as e:
                logger.error(f"Failed to decode base64 image: {e}")
                return None
        elif data.startswith("http"):
            return self._download_from_url(data)
        
        return None

    def _download_from_url(self, url: str) -> Optional[str]:
        """Download image from URL."""
        try:
            response = requests.get(url, stream=True, timeout=60)
            response.raise_for_status()
            temp_path = f"/tmp/or_dl_{hash(url) % 10000}.png"
            with open(temp_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            logger.info(f"✅ Image downloaded from URL: {temp_path}")
            return temp_path
        except Exception as e:
            logger.error(f"Failed to download from URL {url}: {e}")
            return None

    def download_image(self, source_path: str, target_path: str) -> bool:
        """Copies/Moves and converts temp image to target path."""
        try:
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            if target_path.endswith('.webp') and source_path.endswith('.png'):
                with Image.open(source_path) as img:
                    img = img.convert('RGB')
                    img.save(target_path, 'WEBP', quality=85)
                os.remove(source_path)
            else:
                shutil.copy(source_path, target_path)
                os.remove(source_path)
            logger.info(f"✅ Image archived to: {target_path}")
            return True
        except Exception as e:
            logger.error(f"Archival failed: {e}")
            return False

# Backwards compatibility alias
ImagenClient = GeminiClient
