import os
import re

POSTS_DIR = "/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro/site/_posts"

def fix_table_blocks():
    for filename in os.listdir(POSTS_DIR):
        if filename.endswith(".md"):
            filepath = os.path.join(POSTS_DIR, filename)
            with open(filepath, 'r') as f:
                content = f.read()
            
            # This regex looks for ```comparison_table or ```markdown followed by a table structure
            # and removes the ```wrapper```.
            # Using lazy matching for the content inside to handle multiple tables cleanly.
            new_content = re.sub(r'```(?:comparison_table|markdown)\s*?\n((\|.*?\n)+)```', r'\1', content)
            
            # Sometimes there might just be ``` at the top
            new_content = re.sub(r'```\s*?\n((\|.*?\n)+)```', r'\1', new_content)

            if new_content != content:
                with open(filepath, 'w') as f:
                    f.write(new_content)
                print(f"Fixed tables in {filename}")

if __name__ == "__main__":
    fix_table_blocks()
