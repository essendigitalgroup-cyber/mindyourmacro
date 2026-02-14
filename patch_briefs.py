import os
import json

BRIEFS_DIR = "data/shared/briefs"

# Defined Mapping based on brief titles/content
TYPE_MAPPING = {
    "digital gold buying apps": "PILLAR",
    "which app is best for gold investment": "PILLAR",
    "silver ring stack reddit": "EDITORIAL", # Trend/Opinion piece
    "stacking silver in the uk": "PILLAR",
    "silver earring stack reddit": "EDITORIAL",
    "stacking silver": "PILLAR",
    "silver stacking strategy": "PILLAR",
    "gold etf vs physical gold": "EDITORIAL", # Opinion/Comparison
    "investing in gold etfs roth ira": "PILLAR",
    "mcx gold physical delivery charges": "DATA", # Analytical/Table heavy
    "xetra gold physical delivery": "DATA",
    "gold etf fees comparison": "DATA",
    "preparing for economic collapse": "PILLAR"
}

def patch_briefs():
    if not os.path.exists(BRIEFS_DIR):
        print("No briefs dir found.")
        return

    count = 0 
    for f in os.listdir(BRIEFS_DIR):
        if not f.endswith(".json"):
            continue
            
        path = os.path.join(BRIEFS_DIR, f)
        with open(path, "r") as file:
            data = json.load(file)
            
        keyword = data.get("keyword", "").lower()
        
        # Determine Type
        # Fuzzy match or direct match?
        ctype = "PILLAR" # Default
        
        # Simple containment check
        for key, val in TYPE_MAPPING.items():
            if key in keyword:
                ctype = val
                break
        
        # Override for specific knowns if keyword match failed slightly
        if "mcx" in keyword or "fees" in keyword or "charges" in keyword:
            ctype = "DATA"
        elif "reddit" in keyword: # Reddit topics are often trends/opinion
            ctype = "EDITORIAL"
        elif "guide" in data.get("title", "").lower():
            ctype = "PILLAR"

        data["content_type"] = ctype
        
        with open(path, "w") as file:
            json.dump(data, file, indent=2)
            
        print(f"Patched {f} -> {ctype}")
        count += 1

    print(f"Patched {count} briefs.")

if __name__ == "__main__":
    patch_briefs()
