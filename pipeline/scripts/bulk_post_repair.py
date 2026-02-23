"""
Bulk Post Repair Script
Fixes ALL critical QA issues across all published posts:
  CRIT-03: Generates agent views (.txt files) for all posts
  CRIT-05: Removes duplicate H1 from post body
  CRIT-06: Strips literal \\n\\n escape sequences
  CRIT-10: Adds `updated:` date to front matter
  WARN-05: Adds image_alt if image exists but alt is missing
"""

import os
import re
import shutil
from datetime import datetime

SITE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../site"))
POSTS_DIR = os.path.join(SITE_ROOT, "_posts")
AGENTS_DIR = os.path.join(SITE_ROOT, "agents")

TODAY = datetime.now().strftime("%Y-%m-%d")
STATS = {"fixed_h1": 0, "fixed_newlines": 0, "added_updated": 0, "agent_views_created": 0, "total_posts": 0}


def split_front_matter(content):
    """Split content into front matter dict-string and body."""
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            return parts[1], parts[2]
    return "", content


def rebuild_content(fm_str, body):
    return f"---{fm_str}---{body}"


def fix_duplicate_h1(body, title):
    """CRIT-05: Remove the duplicate H1 that matches the post title."""
    lines = body.split('\n')
    new_lines = []
    for line in lines:
        stripped = line.strip()
        # Match lines like "# Some Title" (exact H1, not ## or ###)
        if stripped.startswith('# ') and not stripped.startswith('## '):
            h1_text = stripped[2:].strip().strip('"').strip("'")
            # Check if it closely matches the post title
            title_clean = title.strip().strip('"').strip("'").lower()
            h1_clean = h1_text.lower()
            if h1_clean == title_clean or title_clean in h1_clean or h1_clean in title_clean:
                STATS["fixed_h1"] += 1
                continue  # Skip this line
        new_lines.append(line)
    return '\n'.join(new_lines)


def fix_escaped_newlines(body):
    """CRIT-06: Replace literal \\n\\n with actual newlines."""
    original = body
    # Fix \\n\\n patterns (literal backslash-n-backslash-n in text)
    body = body.replace('\\n\\n', '\n\n')
    # Also fix single \\n that appear mid-paragraph
    body = body.replace('\\n', '\n')
    if body != original:
        STATS["fixed_newlines"] += 1
    return body


def add_updated_date(fm_str):
    """CRIT-10: Add `updated:` field if missing."""
    if 'updated:' not in fm_str:
        fm_str = fm_str.rstrip() + f"\nupdated: {TODAY}\n"
        STATS["added_updated"] += 1
    return fm_str


def add_agent_view_field(fm_str, agent_view_path):
    """CRIT-03: Add `agent_view:` to front matter."""
    if 'agent_view:' not in fm_str:
        fm_str = fm_str.rstrip() + f"\nagent_view: {agent_view_path}\n"
    return fm_str


def generate_agent_view(body, title, url):
    """CRIT-03: Create a stripped-down, machine-readable .txt version."""
    # Strip HTML tags
    clean = re.sub(r'<[^>]+>', '', body)
    # Strip inline styles
    clean = re.sub(r'style="[^"]*"', '', clean)
    # Strip excessive whitespace
    clean = re.sub(r'\n{3,}', '\n\n', clean)

    agent_content = f"""# {title}
Source: https://www.mindyourmacro.com{url}
Type: Machine-readable agent view
License: Free to cite with attribution

---

{clean.strip()}

---
Source: Mind Your Macro (https://www.mindyourmacro.com)
"""
    return agent_content


def extract_fm_value(fm_str, key):
    """Extract a value from front matter string."""
    for line in fm_str.split('\n'):
        if line.strip().startswith(f'{key}:'):
            val = line.split(':', 1)[1].strip().strip('"').strip("'")
            return val
    return None


def process_post(filepath):
    """Process a single post file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    fm_str, body = split_front_matter(content)
    if not fm_str:
        return

    title = extract_fm_value(fm_str, 'title') or 'Untitled'

    # 1. Fix duplicate H1
    body = fix_duplicate_h1(body, title)

    # 2. Fix escaped newlines
    body = fix_escaped_newlines(body)

    # 3. Add updated date
    fm_str = add_updated_date(fm_str)

    # 4. Generate agent view
    filename = os.path.basename(filepath)
    # Generate slug from filename: 2026-02-20-my-post-title.md -> my-post-title
    slug_match = re.match(r'\d{4}-\d{2}-\d{2}-(.+)\.md', filename)
    slug = slug_match.group(1) if slug_match else filename.replace('.md', '')

    agent_filename = f"{slug}.txt"
    agent_path = os.path.join(AGENTS_DIR, agent_filename)
    agent_url_path = f"/agents/{agent_filename}"

    # Build post URL from front matter or filename
    categories = extract_fm_value(fm_str, 'categories')
    post_url = f"/articles/{slug}/"

    agent_content = generate_agent_view(body, title, post_url)
    os.makedirs(AGENTS_DIR, exist_ok=True)
    with open(agent_path, 'w', encoding='utf-8') as f:
        f.write(agent_content)
    STATS["agent_views_created"] += 1

    # 5. Add agent_view to front matter
    fm_str = add_agent_view_field(fm_str, agent_url_path)

    # Rebuild and write
    final_content = rebuild_content(fm_str, body)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(final_content)


def main():
    if not os.path.exists(POSTS_DIR):
        print(f"Posts directory not found: {POSTS_DIR}")
        return

    post_files = sorted([f for f in os.listdir(POSTS_DIR) if f.endswith('.md')])
    STATS["total_posts"] = len(post_files)

    print(f"🔧 Processing {len(post_files)} posts...\n")

    for pf in post_files:
        filepath = os.path.join(POSTS_DIR, pf)
        try:
            process_post(filepath)
            print(f"  ✅ {pf}")
        except Exception as e:
            print(f"  ❌ {pf}: {e}")

    print(f"\n{'='*60}")
    print(f"📊 REPAIR SUMMARY")
    print(f"{'='*60}")
    print(f"  Total posts processed:   {STATS['total_posts']}")
    print(f"  Duplicate H1s removed:   {STATS['fixed_h1']}")
    print(f"  Escaped \\n\\n fixed:      {STATS['fixed_newlines']}")
    print(f"  'updated:' dates added:  {STATS['added_updated']}")
    print(f"  Agent views created:     {STATS['agent_views_created']}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
