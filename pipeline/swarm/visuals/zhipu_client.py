import os
import requests
import logging
from zhipuai import ZhipuAI
from typing import Optional

logger = logging.getLogger(__name__)

class ZhipuClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get("ZHIPUAI_API_KEY")
        self.client = None
        if not self.api_key:
            logger.warning("ZHIPUAI_API_KEY not found in environment. Zhipu fallback disabled.")
        else:
            self.client = ZhipuAI(api_key=self.api_key)

    def generate_image(self, prompt: str, model: str = "cogview-4", size: str = "1024x1024") -> Optional[str]:
        """
        Generates an image via Zhipu AI.
        Returns the URL of the generated image.
        """
        if not self.api_key:
            logger.error("Cannot generate image: Missing API Key.")
            return None

        try:
            logger.info(f"Generating image with prompt: {prompt[:50]}...")
            response = self.client.images.generations.create(
                model=model,
                prompt=prompt,
                # size=size # CogView-4 might have specific size constraints, 1024x1024 is standard
            )
            image_url = response.data[0].url
            logger.info(f"Image generated: {image_url}")
            return image_url
        except Exception as e:
            logger.error(f"Zhipu AI Generation failed: {e}")
            return None

    def download_image(self, url: str, target_path: str) -> bool:
        """
        Downloads an image from a URL to a local path.
        """
        try:
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            with open(target_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            logger.info(f"Image saved to: {target_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to download image from {url}: {e}")
            return False
