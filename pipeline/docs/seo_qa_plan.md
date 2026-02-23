# MindYourMacro.com — Full SEO & Technical QA Audit Plan
**Date:** 2026-02-23  
**Auditor:** Antigravity AI  
**Target:** www.mindyourmacro.com (Jekyll / GitHub Pages)

---

## Audit Checklist

### A. Technical SEO (Crawlability & Indexability)
- [ ] A1. `robots.txt` — Verify all critical paths allowed, AI crawlers permitted
- [ ] A2. XML Sitemap — Verify `sitemap.xml` exists, is referenced, and includes all post URLs
- [ ] A3. Canonical URLs — Check `_config.yml` base URL + `jekyll-seo-tag` canonical logic
- [ ] A4. HTTPS / HSTS — Verify enforcement headers or meta tags
- [ ] A5. `<html lang>` attribute — Must be present for accessibility & SEO
- [ ] A6. Viewport meta tag — Mobile-first indexing requirement
- [ ] A7. 404 Page — Custom 404.html must exist
- [ ] A8. Redirect handling — Check `jekyll-redirect-from` usage and potential loops
- [ ] A9. Render-blocking resources — Audit CSS/JS loading in `<head>`
- [ ] A10. Image format optimization — WebP usage, lazy loading, explicit dimensions

### B. On-Page SEO (Content Signals)
- [ ] B1. Title tag strategy — Check `jekyll-seo-tag` config and per-page overrides
- [ ] B2. Meta descriptions — Verify all pages/posts have descriptions
- [ ] B3. H1 tag uniqueness — One H1 per page, matches title intent
- [ ] B4. Heading hierarchy — Proper H1 > H2 > H3 nesting in post layout
- [ ] B5. Open Graph tags — og:title, og:description, og:image, og:type
- [ ] B6. Twitter Card tags — twitter:card, twitter:title, twitter:image
- [ ] B7. Internal linking — Navigation structure, related posts, breadcrumbs
- [ ] B8. Image alt-text — Coverage in layouts and post templates
- [ ] B9. URL structure — Slug format, date-based vs clean URLs
- [ ] B10. Structured Data — JSON-LD for Article, FAQPage, BreadcrumbList, Organization

### C. Agentic SEO / AEO (AI Citation Readiness)
- [ ] C1. `llms.txt` — Completeness, dynamic generation, accuracy of links
- [ ] C2. Agent views — Coverage, `rel="alternate"` tags, content quality
- [ ] C3. `robots.txt` AI crawler directives — PerplexityBot, ChatGPT-User, Googlebot
- [ ] C4. Citation-ready content format — Tables, bullet facts, structured answers
- [ ] C5. FAQPage schema — Present on pillar content
- [ ] C6. Direct Answer Headers — H2 "Key Takeaways" pattern for LLM extraction

### D. E-E-A-T & YMYL Compliance
- [ ] D1. Author information — Bio, credentials, author page
- [ ] D2. About page — Organizational identity and expertise
- [ ] D3. Affiliate disclosure — FTC compliance
- [ ] D4. AI content disclosure — Transparency about AI-generated content
- [ ] D5. Privacy Policy & Terms — Legal pages existence
- [ ] D6. Contact page — Accessible contact information
- [ ] D7. Date signals — Published date + last modified date on posts
- [ ] D8. Source citations — Inline links to authoritative sources

### E. Infrastructure & Performance
- [ ] E1. `_config.yml` — Clean, no duplicates, correct plugins
- [ ] E2. CNAME — Correct domain configuration
- [ ] E3. CSS optimization — Minification, critical CSS, font loading
- [ ] E4. JavaScript — Minimal, deferred, no render-blocking
- [ ] E5. Google Analytics — Properly configured, not duplicated
- [ ] E6. Asset paths — Consistent, no broken references
- [ ] E7. Default front matter — Sensible defaults for posts collection

---

## Execution Order
1. Audit all layout files (`default.html`, `post.html`)
2. Audit configuration (`_config.yml`, `robots.txt`, `sitemap.xml`)
3. Audit content pages (index, about, contact, legal pages)
4. Audit sample posts for on-page signals
5. Audit AEO layer (`llms.txt`, agent views)
6. Compile findings into actionable fix list
