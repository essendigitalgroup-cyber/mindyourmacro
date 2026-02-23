import os
import re
import string

SITE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../site"))
POSTS_DIR = os.path.join(SITE_ROOT, "_posts")
AGENTS_DIR = os.path.join(SITE_ROOT, "agents")

def slugify(text):
    """Generate a clean slug from text."""
    text = text.lower().strip()
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    text = re.sub(r'[\s-]+', '-', text)
    return text.strip('-')

def extract_fm_value(fm_str, key):
    for line in fm_str.split('\n'):
        if line.strip().startswith(f'{key}:'):
            val = line.split(':', 1)[1].strip().strip('"').strip("'")
            return val
    return None

def main():
    if not os.path.exists(POSTS_DIR):
        print("No _posts dir found.")
        return

    post_files = sorted([f for f in os.listdir(POSTS_DIR) if f.endswith('.md')])
    print(f"Checking {len(post_files)} posts for bad slugs...")
    
    renamed_count = 0

    for filename in post_files:
        filepath = os.path.join(POSTS_DIR, filename)
        
        # Parse date and slug
        match = re.match(r'^(\d{4}-\d{2}-\d{2})-(.+)\.md$', filename)
        if not match:
            print(f"Skipping badly formatted file: {filename}")
            continue
            
        date_prefix = match.group(1)
        current_slug = match.group(2)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        if not content.startswith("---"):
            continue
            
        parts = content.split("---", 2)
        if len(parts) < 3:
            continue
            
        fm_str = parts[1]
        body = parts[2]
        
        title = extract_fm_value(fm_str, 'title')
        if not title:
            continue
            
        expected_slug = slugify(title)
        
        # Check bad words
        bad_words = ['v2', 'sample', 'qualitycheck', 'preview', 'quality-check']
        has_bad_word = any(bw in current_slug.replace('_', '-').lower() for bw in bad_words)
        has_underscores = '_' in current_slug
        
        # We also trigger a rename if the current_slug is drastically different from expected
        # To avoid renaming slightly different valid slugs, we trigger on bad words OR underscores.
        if has_bad_word or has_underscores:
            new_filename = f"{date_prefix}-{expected_slug}.md"
            new_filepath = os.path.join(POSTS_DIR, new_filename)
            
            print(f"🚨 BAD SLUG FOUND: {filename}")
            if os.path.exists(new_filepath) and new_filepath != filepath:
                print(f"  Warning: Target {new_filename} already exists. Skipping.")
                continue
                
            print(f"  -> Renaming to: {new_filename}")
            
            # 1. We must add redirect_from down below
            old_url = f"/articles/{current_slug}/"
            if 'redirect_from:' not in fm_str:
                fm_str = fm_str.rstrip() + f"\nredirect_from:\n  - {old_url}\n"
            else:
                fm_str = fm_str.rstrip() + f"\n  - {old_url}\n"
                
            # 2. Update agent_view in front matter and filename of agent view
            old_agent_filename = f"{current_slug}.txt"
            old_agent_path = os.path.join(AGENTS_DIR, old_agent_filename)
            new_agent_filename = f"{expected_slug}.txt"
            new_agent_path = os.path.join(AGENTS_DIR, new_agent_filename)
            
            # update agent tracking path
            fm_str = re.sub(r'agent_view:\s*.*', f'agent_view: /agents/{new_agent_filename}', fm_str)
            
            # Save new files
            new_content = f"---{fm_str}---{body}"
            
            with open(new_filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
                
            # Rename agent text file
            if os.path.exists(old_agent_path):
                # We rename agent text file
                # But wait! The agent text file inside has metadata like "Source: /articles/slug"
                # Need to update that as well.
                with open(old_agent_path, 'r', encoding='utf-8') as f:
                    agent_txt = f.read()
                agent_txt = agent_txt.replace(f"/articles/{current_slug}/", f"/articles/{expected_slug}/")
                with open(new_agent_path, 'w', encoding='utf-8') as f:
                    f.write(agent_txt)
                os.remove(old_agent_path)
            
            # Remove old file
            if filename != new_filename:
                os.remove(filepath)
            
            renamed_count += 1
            print("  Fixed + Redirected!")

    print(f"\nFinished. Renamed {renamed_count} posts total.")

if __name__ == '__main__':
    main()
