# Mind Your Macro — Unified Master Plan 2026

## Vision

An **institutional-grade macroeconomic intelligence platform** that serves two masters:
1. **Humans** — High-net-worth investors seeking Austrian School clarity in a chaotic market
2. **AI Agents** — A structured "Source of Truth" for LLMs (Perplexity, Gemini, ChatGPT) to cite as *the* definitive data source

Monetized through high-ticket affiliate funnels, premium advertising, and data products.

---

## Phase 1: Trust Foundation (Week 1-2)

> **Why first:** Google classifies financial content as YMYL ("Your Money or Your Life"). Without trust signals, you won't rank — regardless of content quality. This is the #1 blocker. Look like a 10-year-old institution on Day 1.

### 1.1 Legal & Compliance Pages

| Page | Purpose | Priority |
|---|---|---|
| **Disclaimer** | "Not financial advice. For informational purposes only." Include AI limitations acknowledgment. | 🔴 Critical |
| **Affiliate Disclosure** | FTC-required. "We earn commissions from links on this site." | 🔴 Critical |
| **Privacy Policy** | Required for AdSense/Mediavine approval | 🔴 Critical |
| **About Us** | E-E-A-T: Real personas with verifiable digital footprints (LinkedIn, MuckRack) | 🔴 Critical |
| **Editorial Policy** | "How we research and fact-check articles" — editorial independence statement | 🟡 High |
| **AI Disclosure** | *"AI processes data; Humans synthesize meaning."* (FINRA Rule 2210 compliance) | 🟡 High |
| **Contact Page** | Real email, contact form — required for E-E-A-T | 🟡 High |

> [!CAUTION]
> The SEC has flagged AI-generated financial content as a **2026 examination priority**. FINRA Rule 2210 explicitly covers AI-generated public communications. An AI disclosure page protects you.

### 1.2 E-E-A-T Signals ("Radical Transparency")

- **Author bio page** → `/about/` with name, photo, credentials, editorial philosophy
- **Structured data** → `Organization`, `Person` (author), `WebSite`, `KnowledgeGraph` schema in JSON-LD
- **Source citations** → Every data table must cite its source (e.g., "Source: FRED API, Series M2SL")
- **Consistent byline** on every post → Already done via `_config.yml` defaults ✅
- **HTTPS** → Already done ✅

### 1.3 Site Infrastructure

- **Sitemap** → `jekyll-sitemap` plugin already active ✅
- **RSS feed** → `jekyll-feed` plugin already active ✅
- **robots.txt** → Allow all major AI crawlers (`PerplexityBot`, `ChatGPT-User`, `Googlebot`)
- **Google Search Console** → Submit sitemap, monitor indexing
- **Google Analytics (GA4)** → `_config.yml` has the field, just needs the ID
- **Google AdSense** → Apply immediately (non-intrusive, no traffic minimum)

---

## Phase 2: Content Engine (Week 2-4)

> **Why next:** Authority is built through volume + quality + consistency. The pipeline is now 10 agents — time to run it.

### 2.1 Content Velocity Target

| Metric | Target | Rationale |
|---|---|---|
| Posts/week | 5-7 | Minimum for topical authority in competitive finance niche |
| Mix | 3 PILLAR + 2 EDITORIAL + 1 DATA + 1 NEWS | Covers all search intents |
| Word count (PILLAR) | 2,000-3,000 | Google rewards depth for YMYL |
| Word count (NEWS/DATA) | 400-800 | Speed matters for news; data speaks for itself |

### 2.2 Topic Clusters (Topical Authority)

Build interconnected "hub and spoke" content:

```
                    ┌─────────────────────┐
                    │   Gold Investment    │ ← Hub (Pillar Guide)
                    └─────────┬───────────┘
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
    Gold IRA vs          Best Apps to        Physical Gold
    Physical Gold        Buy Gold 2026       Delivery Fees
    (Editorial)          (Affiliate Guide)    (Data Report)
```

**Priority clusters** (highest search volume + affiliate potential):
1. **Gold IRAs** → Highest affiliate payouts ($125-200/lead, up to $50K/sale)
2. **Physical Gold Buying** → Product comparison content
3. **Inflation Hedging** → Evergreen pillar content
4. **Silver Stacking** → Strong Reddit/community search volume
5. **Central Bank Policy** → News + editorial (builds authority)
6. **Crypto IRAs** → Bitcoin ETF + tax-advantaged retirement (emerging 2026 trend)

### 2.3 Content Archetype Upgrades

- **"Data Deep Dive" (The Link Magnet):** Original charts comparing "Real Inflation" vs "CPI." Other sites *must* link to you as the primary source.
- **"Contrarian Editorial" (The Brand Builder):** "Why the Fed Will Pivot Before November." Builds a loyal following who trusts your *judgment*, not just your data.
- **FAQ Injection:** Strategist should generate FAQ sections for PILLAR posts (captures "People Also Ask")
- **"Key Takeaways" Headers:** Start every article with `<h2>Key Takeaways</h2>` bullet list — LLMs extract and cite these heavily.

### 2.4 Pipeline Improvements

- [ ] **Add `updated` field** → Front matter should include `updated: YYYY-MM-DD` for content freshness signals
- [ ] **Quarterly content review** → Automated Observer check for "accuracy decay" on published posts
- [ ] **Internal linking** → Orion should auto-suggest internal links to existing posts in the same cluster
- [ ] **FAQ injection** → Strategist should generate FAQ sections for PILLAR posts
- [ ] **"Key Takeaways" injection** → Orion should output a structured summary block at the top of every article
- [ ] **Source citation** → Statistician should embed source attribution on every data table

---

## Phase 3: Monetization Hierarchy (Week 4-8)

> **Why this order:** You need ~30-50 quality posts before applying to premium ad networks. Affiliate links can go live immediately. Focus 80% of effort on Tier 1 — one conversion equals 100,000 ad views.

### 3.1 Tier 1: High-Ticket Gold IRA Affiliates (Immediate — The "Whale")

| Program | Payout | Cookie | Fit |
|---|---|---|---|
| **Augusta Precious Metals** | $200/qualified lead + 10% on investment | 90 days | Gold IRA content |
| **GoldenCrest Metals** | $125/qualified lead + 10% premium + 3% bullion | — | Gold IRA content |
| **Goldco** | Tiered (up to $50K/sale reported) | — | Gold IRA content |
| **Birch Gold Group** | 5% per sale + lead pay | — | Lower minimum ($10K) |
| **BullionVault** | 25% per completed sale | 60 days | Physical gold buying |
| **GoldBroker** | 0.1%-0.4% on portfolio value | 365 days | Long-tail recurring |

> [!IMPORTANT]
> Gold IRA affiliate programs are among the **highest-paying in all of affiliate marketing** because average deal sizes are $50K-$500K. A single qualified lead can pay $200, and a closed investment can earn $5K-50K in commission.

**Action:** Apply to **Augusta** and **GoldenCrest** first. Your existing gold apps article is already structured for these placements.

### 3.2 Tier 1.5: The "Education First" Funnel

*Don't just write articles. Build conversion assets.*

- **Lead Magnet:** "The 2026 Sovereign Wealth Checklist" (PDF, gated with email)
- **Email Course:** 7-Day "Hard Money" Bootcamp (Automated in Beehiiv):
    - Day 1: Why Fiat Fails (Problem awareness)
    - Day 3: Gold vs. Bitcoin (Solution framing)
    - Day 7: How to Move 401k to Gold (CTA → Augusta/Goldco high-ticket affiliate)
- **"Best Of" Guides:** Comparison articles with personal consultation request forms

### 3.3 Tier 2: Premium Data/Newsletter (Week 8+)

- **Newsletter:** "Weekly Macro Brief" — curated from DATA + NEWS posts (free tier on Beehiiv)
- **Premium tier:** Deeper data analysis, early access to editorial takes ($20/mo — Beehiiv paid tier)
- **Why:** Email owns the audience. Social and SEO traffic can disappear overnight.

### 3.4 Tier 3: Display Advertising (After ~50 posts)

| Network | Requirement | Expected RPM (US) | Notes |
|---|---|---|---|
| **Google AdSense** | None | $15-25 CPM | Apply in Phase 1, non-intrusive |
| **Ezoic** | Low | $15-30 RPM | AI-optimized ad layouts |
| **Mediavine** | $5K/yr ad revenue | $25-35 RPM | Premium, selective — hold until traffic milestone |

**Finance niche CPMs** are among the highest across all verticals ($15-50). Even moderate traffic generates meaningful revenue. But don't clutter the site early — trust signals matter more than ad cents.

### 3.5 Tier 4: Niche Crypto Affiliates (Week 8+)

| Program | Payout | Fit |
|---|---|---|
| **Ledger** (hardware wallets) | Commission per sale | Crypto security content |
| **Binance** | Up to 50% on spot trading | Crypto IRA / exchange content |
| **Bybit** | 30-50% lifetime commission | Advanced trading content |
| **Blockchain-Ads** | $1K-2K per qualified referral | Crypto advertising content |

> Strictly compliant programs only. Match the Austrian School ethos — hard money, self-custody.

---

## Phase 4: Agent-First Architecture (AEO) — Week 4+

> **Goal:** Be the "Citation of Choice" for Perplexity and Gemini. Your Encoder agent already creates machine-readable "agent views" — you are **ahead of the curve.**

### 4.1 Optimization for Citation

- **Direct Answer Headers:** Start articles with `<h2>Key Takeaways</h2>` bullet list — LLMs love extractable facts
- **Structured Data Tables:** HTML tables are easier for LLMs to parse than prose. Use them heavily.
- **Dense Agent Views:** Encoder should produce precision facts. Instead of "Gold went up," use: *"Gold (XAU/USD) rose 1.2% to $2,450 on Feb 12, 2026. Source: Kitco."*
- **`FAQPage` schema** on every PILLAR post
- **`robots.txt`** explicitly allows `PerplexityBot` and `ChatGPT-User`
- **Monitor Perplexity citations** with manual searches for your topic keywords

> [!TIP]
> Perplexity's "confidence-weighted citation model" prioritizes: author credibility (E-E-A-T), structured data, semantic density, and factual consistency. Your agent views + structured data + Austrian economics framing = strong citation signal.

### 4.2 Agent API (Future — Week 12+)

- Expose a lightweight JSON endpoint for structured data (e.g., `mindyourmacro.com/api/v1/latest-inflation`)
- Semantic `KnowledgeGraph` schema connecting Authors → Articles → Topics → Data Points
- Makes the site a *primary data source* for AI applications, not just a content site

---

## Phase 5: Growth & Moat (Week 8+)

### 5.1 Backlink Strategy (Diplomat Agent)

Your Diplomat agent is already designed for this. Priority targets:

1. **Guest posts** on gold/macro blogs (SchiffGold, GoldTelegraph, etc.)
2. **Data citations** — create original data tables that other sites will link to
3. **HARO / Qwoted** — respond to journalist queries as a macro analyst
4. **Resource pages** — Get listed on "best macro blogs" roundups

### 5.2 Social Distribution

| Channel | Timing | Strategy |
|---|---|---|
| **X/Twitter** | Day 6+ (immediate) | Share DATA reports and contrarian takes. Low effort, high signal. |
| **Reddit** | Week 8+ | r/Gold, r/Silverbugs, r/preppers, r/economy — add value, don't spam |
| **YouTube** | Week 12+ | Read-along editorials, "Macro in 60 Seconds" shorts |

### 5.3 Brand Moat Against AI Slop

- **Original Data:** Create proprietary charts/tables that can't be replicated by AI (e.g., "Real Inflation vs CPI" tracker updated monthly)
- **Contrarian Voice:** The SOUL.md persona (Austrian School, no-nonsense) is the moat. AI generates consensus; you generate dissent.
- **Community:** Transform from information provider to "trusted companion" — newsletter replies, X engagement, reader Q&A
- **Craft Over Volume:** Resist the urge to flood with AI slop. Quality signals will be rewarded as algorithms evolve.

---

## Priority Matrix

```
                        HIGH IMPACT
                            │
    ┌───────────────────────┼───────────────────────┐
    │                       │                       │
    │  Compliance Pages     │  Gold IRA Affiliates  │
    │  E-E-A-T Signals      │  Email Funnel         │
    │  robots.txt / GSC     │  "Education First"    │
    │  AdSense (passive)    │  Lead Magnet PDF      │
    │                       │                       │
LOW ├───────────────────────┼───────────────────────┤ HIGH
EFFORT                      │                         EFFORT
    │                       │                       │
    │  Agent Views / AEO    │  Topic Clusters (5+)  │
    │  FAQPage Schema       │  Content Velocity 7/wk│
    │  Key Takeaways Header │  Premium Newsletter   │
    │  X/Twitter Sharing    │  Mediavine Application│
    │  Internal Links       │  YouTube Channel      │
    │  Source Citations     │  Agent API Endpoint   │
    │                       │                       │
    └───────────────────────┼───────────────────────┘
                            │
                        LOW IMPACT
```

---

## 10-Day Sprint

| Day | Task | Owner |
|---|---|---|
| **1** | Deploy About, Privacy, Disclaimer, Affiliate Disclosure, AI Disclosure pages | Publisher agent + Manual |
| **2** | Add `Person`, `Organization`, `WebSite` schema to `default.html`. Set up `robots.txt`. | Manual |
| **3** | Set up Google Search Console + submit sitemap. Apply for Google AdSense. | Manual |
| **4** | Apply to Augusta Precious Metals + GoldenCrest Metals affiliate programs. | Manual |
| **5** | Run full pipeline (`python3 swarm_main.py`) — first batch of 5 PILLAR articles (Gold IRA focus). | Swarm |
| **6** | Create "The 2026 Sovereign Wealth Checklist" PDF lead magnet. | Orion agent |
| **7** | Set up Beehiiv email list + signup form on site. Configure 7-day email course skeleton. | Manual |
| **8** | Publish 1 article. Share on X/Twitter. Begin Diplomat outreach for first backlinks. | Swarm + Diplomat |
| **9** | Publish 1 article. Add `FAQPage` schema to all PILLAR posts. | Swarm + Manual |
| **10** | Publish 1 article. Review analytics. Plan Week 2 content calendar. | Swarm + Manual |

---

## Long-Term Milestones

| Milestone | Target | Unlocks |
|---|---|---|
| **30 posts** | Week 4 | Apply to Ezoic |
| **50 posts** | Week 7 | Apply to Mediavine |
| **First affiliate conversion** | Week 4-6 | Validates funnel — double down on winning cluster |
| **500 email subscribers** | Week 8 | Launch premium newsletter tier |
| **Agent API v1** | Week 12 | Positions site as data infrastructure, not just content |
| **First Perplexity citation** | Ongoing | Validates AEO strategy — document and replicate |
