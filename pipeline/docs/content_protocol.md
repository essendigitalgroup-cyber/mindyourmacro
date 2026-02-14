# Content Protocol: Multi-Mode Archetypes

To ensure MindYourMacro captures all search intents, the Swarm will now classify every topic into one of four **Content Archetypes**.

## 1. The Flash Update (NEWS)
*   **Trigger**: Breaking news, rate hikes, sudden price drops.
*   **Structure**: "Inverted Pyramid" (Most important facts first).
*   **Style**: Objective, urgent, concise.
*   **Length**: 300-500 words.
*   **Key Elements**:
    *   **Headline**: Punchy, verb-driven.
    *   **Lede**: Who, what, where, when, why in paragraph 1.
    *   **Impact**: One paragraph on "What this means for your portfolio."
*   **Competitor Model**: Kitco News.

## 2. The Pillar Guide (EDUCATIONAL)
*   **Trigger**: Evergreen topics ("How to buy gold," "What is inflation?").
*   **Structure**: Narrative Essay / "Magazine Style".
*   **Style**: Authoritative, flowing, storytelling (Minimax 2.5 Narrative Mode).
*   **Length**: 1,500 - 3,000 words.
*   **Key Elements**:
    *   **Hook**: Story-driven intro.
    *   **Body**: Deep dive with smooth transitions (No listicles).
    *   **Utility**: Actionable "Tactical Protocol" at the end.
*   **Competitor Model**: Investopedia / The Atlantic.

## 3. The Market Editorial (OPINION)
*   **Trigger**: Controversial topics, policy critiques, forecasts.
*   **Structure**: Argumentative.
*   **Style**: First-person (optional), opinionated, contrarian (The "Macro Realist" unleashed).
*   **Length**: 800 - 1,200 words.
*   **Key Elements**:
    *   **Thesis**: Strong stance early on (e.g., "The Fed is Trapped").
    *   **Evidence**: Charts and historical parallels.
    *   **Call to Action**: "Prepare now."
*   **Competitor Model**: SchiffGold Commentary / ZeroHedge.

## 4. The Data Report (ANALYTICAL)
*   **Trigger**: Monthly stats (CPI, Jobs Report) or Price Technicals.
*   **Structure**: Chart-centric.
*   **Style**: Clinical, precise, data-heavy.
*   **Length**: 600 words + 3-4 Tables/Charts.
*   **Key Elements**:
    *   **Summary**: "Just the numbers."
    *   **Visuals**: ASCII tables or Mermaid diagrams (until we have image generation).
    *   **Trend**: Analysis of M/M or Y/Y changes.
*   **Competitor Model**: ZeroHedge Markets.

---

## Implementation Logic

**Strategist Agent** will now output a `content_type` field in the brief:
- `NEWS`
- `PILLAR`
- `EDITORIAL`
- `DATA`

**Orion Agent** will select the corresponding prompt template based on this field.
