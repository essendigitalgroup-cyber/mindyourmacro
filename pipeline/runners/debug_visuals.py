import os
from dotenv import load_dotenv
import sys

# Add pipeline root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from swarm.tools.unsplash_tool import UnsplashTool

load_dotenv()

key = os.getenv('UNSPLASH_ACCESS_KEY')
print(f"Key present: {bool(key)}")
if key:
    print(f"Key first 4 chars: {key[:4]}...")

print("Initializing Tool...")
tool = UnsplashTool()
result = tool.search_image("gold bullion")
print(f"Search Result: {result}")
