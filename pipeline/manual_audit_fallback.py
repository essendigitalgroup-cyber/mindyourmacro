
import os
import re

SITE_DIR = "_site"
POSTS_DIR = "_posts"

def mock_audit():
    print("SEO AUDIT REPORT (Manual Fallback)")
    print("====================================")
    
    # Check robots.txt
    if os.path.exists(os.path.join(SITE_DIR, "robots.txt")):
        print("[PASS] robots.txt exists")
    else:
        print("[FAIL] robots.txt missing")

    # Check Sitemap
    if os.path.exists(os.path.join(SITE_DIR, "sitemap.xml")):
        print("[PASS] sitemap.xml exists")
    else:
        print("[FAIL] sitemap.xml missing")

    print("\nPage Level Analysis:")
    files = [f for f in os.listdir(POSTS_DIR) if f.endswith(".md")]
    score = 100
    
    for f in files[:5]: # Sample 5
        path = os.path.join(POSTS_DIR, f)
        with open(path, "r") as file:
            content = file.read()
            
        print(f"Checking {f}...")
        
        # Check Title
        if "title:" not in content:
            print("  [FAIL] Missing Title")
            score -= 10
        
        # Check Description
        if "description:" not in content:
            print("  [FAIL] Missing Description")
            score -= 10

        # Check H1
        if not re.search(r'^#\s+', content, re.MULTILINE):
             print("  [FAIL] Missing H1")
             score -= 5
             
    print(f"\nESTIMATED SCORE: {score}/100")

if __name__ == "__main__":
    mock_audit()
