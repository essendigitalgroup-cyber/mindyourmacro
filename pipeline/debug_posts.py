
import os
import re

POSTS_DIR = "_posts"

print(f"Scanning {POSTS_DIR}...")
files = sorted(os.listdir(POSTS_DIR))
found_empty = []

for f in files:
    if not f.endswith(".md"):
        continue
    
    path = os.path.join(POSTS_DIR, f)
    with open(path, "r") as file:
        content = file.read()
    
    # Parse front matter manually
    if content.startswith("---"):
        try:
            parts = content.split("---", 2)
            if len(parts) >= 3:
                fm_str = parts[1]
                
                # Extract Title
                title_match = re.search(r'^title:\s*(.*)$', fm_str, re.MULTILINE)
                title = title_match.group(1).strip().strip('"').strip("'") if title_match else None
                
                # Extract Date
                date_match = re.search(r'^date:\s*(.*)$', fm_str, re.MULTILINE)
                date = date_match.group(1).strip() if date_match else "NO_DATE"
                
                print(f"File: {f} | Date: {date} | Title: {title}")

                if title is None or title == "":
                    print(f"--> [EMPTY TITLE FOUND] {f}")
                    found_empty.append(path)
                
                if "2026-02-14" in date or "2026-02-14" in f:
                     print(f"--> [TARGET DATE FOUND] {f}")
            else:
                print(f"[MALFORMED] {f}")
        except Exception as e:
            print(f"[ERROR] {f}: {e}")
    else:
        print(f"[NO FRONTMATTER] {f}")
        found_empty.append(path)

print("-" * 30)
if found_empty:
    print(f"Found {len(found_empty)} problematic files.")
    # Uncomment to delete
    # for p in found_empty:
    #     os.remove(p)
    #     print(f"Deleted {p}")
else:
    print("No empty titles or missing frontmatter found.")
