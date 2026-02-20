import re
import os

filepath = "/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro/site/_posts/2026-02-14-the-ultimate-silver-ira-rollover-guide-for-2026-navigating-spot-prices-and-industrial-demand.md"

with open(filepath, "r") as f:
    content = f.read()

# 1. Fix literal newlines
content = content.replace('\\n', '\n')

# 2. Strip ALL existing images from the body to start fresh
# But keep the frontmatter intact
parts = content.split("---", 2)
if len(parts) >= 3:
    fm = parts[1]
    body = parts[2]
    
    # Remove all ![...](...) tags from body
    body = re.sub(r'!\[.*?\]\(.*?\)', '', body)
    # Remove any stray empty lines created by removals
    body = re.sub(r'\n{3,}', '\n\n', body)
    
    content = f"---{fm}---{body}"

with open(filepath, "w") as f:
    f.write(content)

print("Article body cleared of image tags.")
