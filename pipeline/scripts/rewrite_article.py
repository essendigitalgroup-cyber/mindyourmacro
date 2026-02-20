import os
import httpx
from dotenv import load_dotenv

# Load env variables
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../.env')))

ARTICLE_PATH = "/Users/suwaid/.gemini/antigravity/scratch/mindyourmacro/site/_posts/2026-02-15-gold-vs-bitcoin-recession-proof-investments-compared.md"

def rewrite_article():
    with open(ARTICLE_PATH, 'r') as f:
        content = f.read()

    # Split frontmatter
    parts = content.split("---", 2)
    frontmatter = parts[1]
    body = parts[2]
    
    prompt = f"""
You are an expert senior financial writer. 

Here is a draft of an article about "Gold vs Bitcoin: Recession-Proof Investments Compared". 
The current draft is poorly structured—it separates almost every single sentence with a new subheading. This makes it extremely choppy and unreadable.

YOUR TASK:
Rewrite the entire body of the article so that it flows beautifully like a professional, enterprise-grade financial magazine piece (e.g., Bloomberg, WSJ).
1. Combine sentences into meaty, substantive paragraphs. 
2. Use top-level H2 (##) and H3 (###) subheadings that group large, meaningful sections of text, instead of micro-subheadings for every sentence.
3. Keep ALL the facts, data points, comparison tables, and markdown links. 
4. Keep the image placements exactly where they make sense (they are formatted like `![alt text](/assets/images/posts/filename.webp)`), just ensure they flow properly within the paragraphs.
5. Adhere to the style guide: confident, authoritative macroeconomic analysis. No fluff or generic AI intro/outros.

DRAFT CONTENT TO REWRITE:
{body}

Output ONLY the rewritten markdown body text.
"""

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "anthropic/claude-3.5-sonnet",
        "messages": [
            {"role": "system", "content": "You are a world-class financial editor."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.4
    }

    print("Sending to Claude 3.5 Sonnet via OpenRouter...")
    with httpx.Client(timeout=300.0) as client:
        response = client.post(url, headers=headers, json=payload)

    if response.status_code == 200:
        rewritten_body = response.json()["choices"][0]["message"]["content"]
        
        # Clean extra markdown tags
        if rewritten_body.startswith("```markdown"):
            rewritten_body = rewritten_body.replace("```markdown", "", 1)
        if rewritten_body.endswith("```"):
            rewritten_body = rewritten_body[:-3]
            
        new_content = f"---{frontmatter}---\n{rewritten_body.strip()}\n"
        with open(ARTICLE_PATH, 'w') as f:
            f.write(new_content)
        print("Successfully rewritten and saved.")
    else:
        print(f"Error: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    rewrite_article()
