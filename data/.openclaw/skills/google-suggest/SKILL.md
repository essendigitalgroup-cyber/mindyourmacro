# Skill: Google-Suggest-Harvester
**Instructions:**
1. Call the Google Suggest URL: `http://suggestqueries.google.com/complete/search?client=firefox&q={{keyword}}`
2. Iterate through "Alphabet Soup" (keyword + a, keyword + b...).
3. Extract long-tail phrases (4+ words).
4. **Agentic Logic**: Perform a `serp-search` (using Tavily/Bing) for the top 5 high-potential phrases. 
5. If the SERP contains a **Forum (Reddit, Quora)** or **Social Media** (X, TikTok) link in positions 1-3, set `competition_score` to "Low".
6. Output to `data/shared/scout_gaps.json`.
