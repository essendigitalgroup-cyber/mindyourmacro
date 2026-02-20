# Image Knowledge Graph (IKG) Architecture & Decision Matrix

## Overview
To transition from expensive/unpredictable on-demand AI image generation for every paragraph to an **Enterprise-Grade Multimodal RAG system**, the Swarm pipeline will implement an Image Knowledge Graph (IKG).

This graph models images as nodes, with edges connecting them to specific keywords, taxonomy topics, and articles. By treating images as queryable vectors rather than disposable distinct files, `MindYourMacro` can dramatically reduce API costs, improve visual consistency, and enhance SEO by reusing proven, contextually optimized imagery.

Based on best-in-class GitHub implementations for Multimodal Retrieval Augmented Generation (e.g., temporally-aware graphs like `getzep/graphiti` and VLM extraction pipelines like `Zackriya-Solutions/diagram2graph`), this document outlines our custom implementation.

---

## 1. Graph Structure & Schema

The IKG will be managed inside a localized vector database (e.g., ChromaDB, which we already use for standard research) combined with a JSON ledger for exact-match tracking.

**Node Schema (The Image Asset):**
```json
{
  "asset_id": "img_gold_bars_stack_001",
  "file_path": "/assets/images/vault/gold_bars_stack_001.webp",
  "alt_text": "Close up of a stack of 1oz gold bars shining in dim light",
  "semantic_description": "VLM-generated dense description of the image content: Three gold bars stacked, dark background, wealth preservation concept...",
  "topics": ["physical gold buying", "gold bullion", "wealth preservation"],
  "source": "zhipu_ai", // options: zhipu_ai, gemini, unsplash, manual_vault
  "usage_count": 3,
  "used_in": [
    "2026-02-14-gold-ira-rollover-guide",
    "2026-02-15-gold-vs-bitcoin"
  ]
}
```

---

## 2. The Decision Criteria Matrix (When to Reuse vs Generate)

When the `VisualsDirectorAgent` is prompted to add an image to a paragraph, it runs the paragraph text through the following decision tree:

### Tier 1: The Hero Image Rule (Top of Article)
*   **Decision:** ALWAYS Generate Fresh OR manually assign an exclusive premium source.
*   **Why:** Google Discover and standard SEO image indexing heavily penalize duplicate featured/hero images. The primary "thumbnail" of an article must be 100% unique to that URL.
*   **Action:** Bypass the Knowledge Graph reuse logic. Send prompt to Gemini/Zhipu for creation.

### Tier 2: The Core Vault Rule (Reusing Existing Graphs)
*   **Context:** The agent is looking for an inline image (e.g., "Gold Bars vs Stocks" section).
*   **Action:** The text chunk is converted to a vector embedding and queried against the IKG.
*   **Decision:**
    *   **IF** Similarity Score > 0.85 (highly relevant) AND `usage_count` < 5 (saturation limit):
        *   **→ REUSE** the existing image from the `/assets/images/vault/` directory.
        *   *Update Graph:* Increment `usage_count` and append current article to `used_in`.

### Tier 3: The Abstraction Rule (When to use Free Stock)
*   **Context:** The IKG returned no highly relevant matches. We need a new image.
*   **Action:** Analyze the semantic intent of the paragraph. Is it abstract (e.g., "inflation", "worried investor", "stock market down arrow")?
*   **Decision:** 
    *   **IF** Intent == Abstract / Emotion / Generic Market:
        *   **→ USE FREE STOCK API** (e.g., Unsplash API). 
        *   *Why:* AI struggles with subtle emotions and text in generic charts. High-quality stock photos are cheaper and look more professional for generic concepts.
        *   *Update Graph:* Download image, convert to `.webp`, register node in IKG as `source: unsplash`.

### Tier 4: The Proprietary/Nuance Rule (When to Generate)
*   **Context:** No IKG match, and the concept is highly specific to our niche (e.g., "Silver IRA rollover sequence", "Bitcoin vs Gold balancing scales holding specific coins").
*   **Decision:**
    *   **IF** Intent == Highly Domain Specific:
        *   **→ GENERATE AI IMAGE** (via Gemini / Zhipu).
        *   *Update Graph:* Save to vault, pass to VLM (Vision Model) to write a hyper-accurate `alt_text` and `semantic_description`, embed it, and register the new node in the IKG for future reuse.

---

## 3. Implementation Plan (GitHub standard Multimodal RAG)

1. **The Vault Migration Check:** We currently dump images straight to `site/assets/images/posts/`. We need to intercept this.
    *   *Change:* Dedicated `site/assets/images/vault/` directory for global, reusable assets.
2. **Metadata Generation (The VLM Pass):** When a new image is added/generated, use `google/gemini-2.0-flash-001` (vision capabilities) to "look" at the image and generate the JSON node schema.
3. **Graphing Data Structure:** Implement `pipeline/swarm/memory/image_graph.py`. It uses ChromaDB to embed the `semantic_description` of every image to allow the Visual Agent to do `collection.query(query_texts=["paragraphs about inflation eroding purchasing power"])` and receive the perfect reusable image path in milliseconds.
4. **Saturation Governance:** Ensure the graph aggressively down-ranks images where `usage_count >= 5` to prevent the site from looking repetitive/cookie-cutter.
