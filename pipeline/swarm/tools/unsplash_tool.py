import os
import logging
import requests
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class UnsplashTool:
    def __init__(self):
        self.access_key = os.getenv('UNSPLASH_ACCESS_KEY')
        self.enabled = bool(self.access_key)
        self.rate_limit_file = os.path.join(os.path.dirname(__file__), '../../../data/unsplash_rate_limit.json')
        if not self.enabled:
            logger.warning("UNSPLASH_ACCESS_KEY not found. Using Placeholder Mode.")
        else:
            from unsplash.api import Api
            from unsplash.auth import Auth
            try:
                self.auth = Auth(self.access_key, '', '') # Client ID only needed for public endpoints
                self.api = Api(self.auth)
            except Exception as e:
                logger.error(f"Failed to init Unsplash API: {e}")
                self.enabled = False

    def _check_rate_limit(self):
        """Ensures we don't exceed 50 requests per hour."""
        import json, time
        os.makedirs(os.path.dirname(self.rate_limit_file), exist_ok=True)
        
        history = []
        if os.path.exists(self.rate_limit_file):
            try:
                with open(self.rate_limit_file, 'r') as f:
                    history = json.load(f)
            except:
                pass
                
        now = time.time()
        # Keep only timestamps from the last 3600 seconds (1 hour)
        history = [ts for ts in history if now - ts < 3600]
        
        if len(history) >= 50:
            oldest = min(history)
            wait_time = 3600 - (now - oldest)
            if wait_time > 0:
                logger.warning(f"⏳ Unsplash API limit reached (50 req/hr). Sleeping for {int(wait_time)} seconds...")
                time.sleep(wait_time + 5) # add 5 seconds buffer
                now = time.time()
                history = [ts for ts in history if now - ts < 3600]
                
        history.append(now)
        with open(self.rate_limit_file, 'w') as f:
            json.dump(history, f)

    def search_image(self, query, orientation='landscape'):
        """
        Searches for an image.
        Returns: { "url": "...", "credit": "...", "description": "..." }
        """
        if not self.enabled:
            # Placeholder Mode
            clean_query = query.replace(" ", "+")
            return {
                "url": f"https://dummyimage.com/1200x800/2c3e50/ffffff&text={clean_query}",
                "credit": "Placeholder",
                "description": f"Placeholder for {query}"
            }

        self._check_rate_limit()

        try:
            # Search API
            photos = self.api.search.photos(query, page=1, per_page=1)
            if photos and photos['results']:
                photo = photos['results'][0]
                return {
                    "url": photo.urls.regular,
                    "download_url": photo.links.download_location, # Track download
                    "credit": f"Photo by {photo.user.name} on Unsplash",
                    "description": photo.alt_description or query
                }
            return None
        except Exception as e:
            logger.error(f"Unsplash search failed: {e}")
            return None

    def download_to_assets(self, image_url, filename, download_tracking_url=None):
        """
        Downloads image to site/assets/images/ and returns local path.
        """
        try:
            # Trigger download event for Unsplash compliance if tracking url provided
            if self.enabled and download_tracking_url:
                try:
                    self.api.photo.download(download_tracking_url)
                except:
                    pass

            response = requests.get(image_url, stream=True)
            if response.status_code == 200:
                # Ensure directory exists
                assets_dir = os.path.join(os.getcwd(), "site", "assets", "images", "visuals")
                if not os.path.exists(assets_dir):
                    os.makedirs(assets_dir)
                
                filepath = os.path.join(assets_dir, filename)
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(1024):
                        f.write(chunk)
                
                return f"/assets/images/visuals/{filename}"
            else:
                logger.error(f"Failed to download image: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Download exception: {e}")
            return None

if __name__ == "__main__":
    tool = UnsplashTool()
    res = tool.search_image("gold bullion")
    print(res)
    if res and res.get('url'):
        local_path = tool.download_to_assets(res['url'], "test_unsplash_download.jpg", res.get('download_url'))
        print(f"Downloaded to: {local_path}")
