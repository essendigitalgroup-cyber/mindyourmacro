# Mind Your Macro — Agent Swarm

## Pipeline Overview

```
Scout → Judge → Strategist → Researcher → Orion → Statistician → Inspector → Encoder → Publisher → Diplomat → Closer
  │        │         │            │           │          │              │          │          │          │         │
  │        │         │            │           │          │              │          │          │          │         └─ Sign-up automation
  │        │         │            │           │          │              │          │          │          └─ Outreach/backlinks
  │        │         │            │           │          │              │          │          └─ Git commit + push
  │        │         │            │           │          │              │          └─ Machine-readable summaries
  │        │         │            │           │          │              └─ Metadata validation + FAQPage schema
  │        │         │            │           │          └─ Data table injection
  │        │         │            │           └─ Draft writing
  │        │         │            └─ Product research (Tavily)
  │        │         └─ Content briefs (SEO architecture)
  │        └─ Score & approve/reject topics
  └─ Harvest long-tail keywords + SERP gaps

  Observer runs last → generates status report + Telegram notification
  Sniper is DISABLED (social media posting)
```

## Agent Roles

| Agent | Model | Input | Output |
|---|---|---|---|
| **Scout** | Gemini 2.0 Flash | `data/shared/seed_topics.json` | `data/shared/scout_gaps.json` |
| **Judge** | DeepSeek R1 | `scout_gaps.json` | `approved_topics.json` |
| **Strategist** | Llama 3.3 70B | `approved_topics.json` | `data/shared/briefs/*.json` |
| **Researcher** | Gemini 2.0 Flash | `briefs/*.json` (PILLAR) | `data/shared/research/*.json` |
| **Orion** | Gemini 2.0 Flash | `briefs/*.json` + `research/` + `SOUL.md` | `data/shared/drafts/*.md` |
| **Statistician** | Gemini 2.0 Flash | `drafts/*.md` + `briefs/` | Injects tables into drafts |
| **Inspector** | Gemini 2.0 Flash | `drafts/*.md` + `_posts/` | Validates metadata, injects FAQPage schema, suggests internal links |
| **Encoder** | Gemini 2.0 Flash | `drafts/*.md` | `data/shared/agent_views/*.md` |
| **Publisher** | — (no LLM) | `drafts/*.md` + `agent_views/` | `_posts/` + `agents/` + git push |
| **Diplomat** | Llama 3.1 70B | Published articles | Outreach pitches (logged) |
| **Closer** | Trinity Large | — | Sign-up funnel automation (placeholder) |
| **Observer** | Llama 3.1 8B | All shared data | `observer_report.md` + Telegram |
| **Sniper** *(disabled)* | MiMo v2 Flash | `approved_topics.json` | Social media hooks |

## Running

```bash
# Full pipeline (mock mode if no OPENROUTER_API_KEY)
python swarm_main.py
```

## Canonical References

- **Voice & Tone:** [`docs/SOUL.md`](docs/SOUL.md)
- **Content Types:** [`docs/content_protocol.md`](docs/content_protocol.md)
- **Constants (categories, schemas):** [`swarm/shared/constants.py`](swarm/shared/constants.py)
