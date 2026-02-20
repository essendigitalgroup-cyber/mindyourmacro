import re

def _find_and_insert(content, context_match, insertion):
    if not context_match:
        return content
    
    context_match = context_match.lower().replace('#', '').replace('*', '').strip()
    
    lines = content.split('\n')
    best_match_idx = -1
    
    for i, line in enumerate(lines):
        clean_line = line.replace('\\n', '\n').strip()
        
        if clean_line.startswith("#"):
            header_text = clean_line.replace("#", "").replace("*", "").strip().lower()
            header_text = re.sub(r'^\d+\.\s*', '', header_text)
            
            print(f"Checking line {i}: '{clean_line}' -> '{header_text}' vs '{context_match}'")
            
            if context_match in header_text or header_text in context_match:
                print(f"MATCH FOUND at line {i}")
                best_match_idx = i
                break
    
    if best_match_idx != -1:
        lines[best_match_idx] = f"{lines[best_match_idx]}{insertion}"
        return "\n".join(lines)
    
    return content

filepath = "/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro/site/_posts/2026-02-14-the-ultimate-silver-ira-rollover-guide-for-2026-navigating-spot-prices-and-industrial-demand.md"
with open(filepath, "r") as f:
    content = f.read()

test_match = "What is the Current Silver Spot Price"
test_insertion = "\n\n![TEST IMAGE](/assets/test.png)\n\n"

result = _find_and_insert(content, test_match, test_insertion)

if "![" in result:
    print("SUCCESS: Insertion worked.")
else:
    print("FAILURE: Matches not found.")
