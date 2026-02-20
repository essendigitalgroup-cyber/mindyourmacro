import os
import re

POSTS_DIR = "/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro/site/_posts"
REPORT_PATH = "/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro/pipeline/reports/site_images_report.md"

with_images = []
without_images = []

count_fixed = 0

for filename in sorted(os.listdir(POSTS_DIR)):
    if filename.endswith(".md"):
        filepath = os.path.join(POSTS_DIR, filename)
        with open(filepath, 'r') as f:
            content = f.read()
            
        original_content = content
        
        # specific string replacement since .webp--- is generated specifically by the script
        if ".webp---" in content:
            content = content.replace(".webp---", ".webp\n---")
            with open(filepath, 'w') as f:
                f.write(content)
            count_fixed += 1
            print(f"Fixed formatting in {filename}")

        # Extract slug
        # e.g. 2026-02-15-gold-vs-bitcoin-recession-proof-investments-compared.md
        match = re.match(r'\d{4}-\d{2}-\d{2}-(.+)\.md', filename)
        if not match:
            slug = filename.replace('.md', '')
        else:
            slug = match.group(1)
            
        url = f"https://www.mindyourmacro.com/articles/{slug}/"
        
        has_image = False
        if "image:" in content or "![" in content:
            has_image = True
            
        if has_image:
            with_images.append(url)
        else:
            without_images.append(url)

print(f"Fixed {count_fixed} files.")

report = "# Image Status Report\n\n## Articles With Images\n"
for url in with_images:
    report += f"- {url}\n"
    
report += "\n## Articles Without Images\n"
for url in without_images:
    report += f"- {url}\n"

with open(REPORT_PATH, "w") as f:
    f.write(report)
print(f"Report generated at: {REPORT_PATH}")
