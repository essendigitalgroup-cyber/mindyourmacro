# MindYourMacro.com — Full SEO, Technical & AEO QA Report
**Audit Date:** 2026-02-23  
**Auditor:** Antigravity AI  
**Total Checks Performed:** 37  
**Critical Issues Found:** 12  
**Warnings:** 9  
**Passed:** 16  

---

## 🔴 CRITICAL ISSUES (Must Fix — Directly Hurting Rankings)

### CRIT-01: No `404.html` Page
**Impact:** High (Technical SEO)  
**Finding:** There is no `404.html` file in the site root. When Google encounters a broken link or a user makes a typo, they hit the default GitHub Pages 404 — which has zero branding, zero internal links, and signals to Google that the site is poorly maintained.  
**Fix:** Create `site/404.html` with layout, internal links, search suggestions, and a call-to-action back to the homepage.

---

### CRIT-02: No `favicon.ico` or Touch Icons
**Impact:** High (Brand Trust / Technical SEO)  
**Finding:** No `favicon.ico`, `apple-touch-icon.png`, or `<link rel="icon">` exists anywhere in the `<head>` or site root. Missing favicons:
- Look unprofessional in browser tabs
- Cause 404 errors in server logs (browsers auto-request `/favicon.ico`)
- Hurt Google's quality perception for YMYL sites  
**Fix:** Generate a favicon set (ICO, PNG-192, PNG-512, apple-touch-icon) and add `<link rel="icon">` tags to `default.html`.

---

### CRIT-03: Zero Agent Views Deployed (AEO Broken)
**Impact:** Critical (Agentic SEO)  
**Finding:** `grep -l "agent_view:" _posts/*.md` returned **0 results**. The `agents/` directory is completely empty. This means:
- The `llms.txt` manifest links to zero usable agent views
- The `<link rel="alternate">` AEO tags in `default.html` are never triggered (they gate on `page.agent_view`)
- AI crawlers (Perplexity, Gemini) have NO machine-readable content to cite
- Your entire AEO strategy is a dead letter  
**Fix:** Run the Publisher agent to generate `.txt` agent views for all 40 posts and inject `agent_view:` front matter.

---

### CRIT-04: `default-social.jpg` Missing — Broken OG:Image Fallback
**Impact:** High (Social/Rich Snippets)  
**Finding:** In `post.html` line 69, the JSON-LD references `'/assets/images/default-social.jpg'` as a fallback image. This file does not exist. When a post lacks a hero image, the structured data points to a 404. Google's Rich Results will fail validation.  
Only **9 of 40** posts have an `image:` in their front matter, meaning **31 posts** have broken OG images.  
**Fix:** Create a branded `default-social.jpg` (1200×630) and place it at `site/assets/images/default-social.jpg`.

---

### CRIT-05: Duplicate H1 Tags on Every Article
**Impact:** High (On-Page SEO)  
**Finding:** The `post.html` layout renders `<h1>{{ page.title }}</h1>`. But the Consultant agent ALSO writes `# Title` as the first line of the Markdown body. Kramdown converts this to another `<h1>`. Result: **every article has two H1 tags** — a direct Google penalty signal.  
**Fix:** Either remove the `# Title` from the post Markdown body during publishing, OR remove the `<h1>` from `post.html`.

---

### CRIT-06: Literal `\n\n` Strings Rendering in Article Bodies
**Impact:** High (Content Quality / E-E-A-T)  
**Finding:** Multiple posts contain literal escaped newline strings (`\\n\\n`) in their headings and body text (e.g., `\\n\\n## What is a Gold IRA`). These render as visible `\n\n` text on the live page, making the content look broken and AI-generated. Google's quality raters would flag this as "lowest quality."  
**Posts affected:** At least 5 confirmed.  
**Fix:** Add a post-processing step in the Publisher or Consultant to strip `\\n\\n` → actual newlines.

---

### CRIT-07: No `feed.xml` File (RSS Broken)
**Impact:** Medium-High (Content Distribution)  
**Finding:** While `jekyll-feed` is listed as a plugin, no `feed.xml` file was found in the site directory. The footer, about page, and contact page all link to `/feed.xml`. If the plugin isn't generating it (perhaps build hasn't been triggered?), all RSS links are 404s.  
Additionally, the `llms.txt` doesn't reference the RSS feed.  
**Fix:** Verify `jekyll-feed` generates `/feed.xml` at build time. Add explicit `feed.xml` reference to `llms.txt`.

---

### CRIT-08: Missing `/guides/` and `/categories/` Index Pages
**Impact:** Medium-High (Internal Linking / Crawlability)  
**Finding:** The navigation links to `/guides/` and the sidebar links to `/categories/#slug`. But:
- No `guides/index.html` or `guides.html` page exists (the `_guides/` collection has only 1 item)
- No `categories.html` or `categories/index.html` page exists  
Both will 404 for users AND Googlebot. This is especially damaging because the sidebar generates category links on every page of the site.  
**Fix:** Create both index pages.

---

### CRIT-09: Missing `/newsletter/` Page  
**Impact:** Medium-High (Conversion / UX)  
**Finding:** Footer and sidebar both prominently feature a "Subscribe Free" CTA linking to `/newsletter/`. This page doesn't exist. Every CTA on the site is a dead link.  
**Fix:** Create `newsletter.md` with an email signup form or landing page.

---

### CRIT-10: No `dateModified` on Any Post
**Impact:** Medium (Freshness Signals)  
**Finding:** `grep -l "updated:" _posts/*.md` returned **0 results**. The `post.html` layout correctly supports `page.updated` for `dateModified` in JSON-LD, but no post uses it. Google's freshness algorithm heavily weights `dateModified` for YMYL content, especially for queries like "best gold IRA 2026."  
**Fix:** Add `updated: 2026-02-23` to front matter of all posts via a script.

---

### CRIT-11: FAQPage Schema Never Used
**Impact:** Medium (Rich Results / AEO)  
**Finding:** `post.html` has brilliant conditional FAQPage schema support (`{% if page.faq_schema %}`), but **zero posts** use it. FAQPage schema is one of the highest-impact structured data types for:
- Getting rich result FAQ dropdowns in Google
- Being directly cited by AI answer engines  
**Fix:** Generate FAQ schema for all pillar/guide content and inject into front matter.

---

### CRIT-12: `SearchAction` Schema Points to Non-Existent Search  
**Impact:** Medium (Structured Data Error)  
**Finding:** `default.html` line 178 declares a `SearchAction` schema with target `{{ site.url }}/?s={search_term_string}`. Jekyll/GitHub Pages has no search functionality. This is a broken structured data declaration that will fail Google's Rich Results Test.  
**Fix:** Either implement client-side search (e.g., Lunr.js) or remove the `SearchAction` schema entirely.

---

## 🟡 WARNINGS (Should Fix — Missed Opportunities)

### WARN-01: Google Fonts Render-Blocking
**Impact:** Medium (Core Web Vitals / LCP)  
**Finding:** Three font families are loaded synchronously in `<head>` via `<link href="fonts.googleapis.com/css2?...">`. This blocks first paint. The `display=swap` parameter is present (good), but the fonts still delay LCP.  
**Fix:** Add `rel="preload"` for critical fonts, or load the stylesheet asynchronously with a `<link rel="preload" as="style" onload>` pattern.

---

### WARN-02: Google Analytics Loads Before Content
**Impact:** Medium (Performance)  
**Finding:** The GA `<script async>` tag is at line 17 of `<head>`, before any content. While `async` helps, the script still competes for bandwidth on initial load.  
**Fix:** Move GA script to just before `</body>` or use `defer`.

---

### WARN-03: Inline Critical CSS Duplicates `main.css`  
**Impact:** Low-Medium (Performance/Maintenance)  
**Finding:** `default.html` lines 43–139 contain ~100 lines of inline critical CSS for above-the-fold rendering. This is excellent practice, but some of these tokens are duplicated in `main.css` with slightly different values (e.g., `--parchment: #fffff0` in inline vs `--parchment: #FAF9F6` in main.css). This causes a flash of different colors as `main.css` loads.  
**Fix:** Align the CSS variable values between inline critical CSS and `main.css`.

---

### WARN-04: No `rel="noopener"` on External Links  
**Impact:** Low-Medium (Security)  
**Finding:** External links in the footer (Twitter) lack `rel="noopener noreferrer" target="_blank"`. This is a minor security and best-practice concern.  
**Fix:** Add `rel="noopener noreferrer" target="_blank"` to all external links.

---

### WARN-05: Hero Image Alt-Text is Generic
**Impact:** Medium (Image SEO)  
**Finding:** `post.html` line 26 sets `alt="{{ page.title }}"` for hero images. While having alt-text is good, it's not descriptive of the actual image content. Google's image search algorithm now penalizes generic alt-text.  
**Fix:** Add an `image_alt` front matter field and use it: `alt="{{ page.image_alt | default: page.title }}"`.

---

### WARN-06: No Structured `HowTo` Schema
**Impact:** Medium (Rich Results)  
**Finding:** Many articles are step-by-step guides (e.g., "Step-by-Step Approach to Buying Gold for Your IRA"). These are prime candidates for `HowTo` schema, which generates rich step-by-step results in Google. Currently only `Article` schema is used.  
**Fix:** Add conditional HowTo schema support in `post.html`, similar to the FAQ pattern.

---

### WARN-07: No Breadcrumb Navigation Visible to Users
**Impact:** Medium (UX / Internal Linking)  
**Finding:** `default.html` has JSON-LD `BreadcrumbList` schema (great for Google), but there are no visible breadcrumbs in the HTML. Users can't easily navigate up the hierarchy. The `post.html` has a `category-breadcrumb` link, but it only links to `/` (home), not to the actual category page.  
**Fix:** Implement visible breadcrumb navigation: Home > Category > Article Title.

---

### WARN-08: Content Security Policy May Block Future Tools
**Impact:** Low (Operational)  
**Finding:** The CSP in `default.html` is quite strict. If you add newsletter embed forms (Mailchimp, ConvertKit) or interactive charts (Plotly CDN), they'll be blocked by the current `frame-ancestors: 'none'` and limited `script-src` directives.  
**Fix:** Review CSP when adding new third-party integrations.

---

### WARN-09: `llms.txt` Missing Structured Metadata
**Impact:** Medium (AEO)  
**Finding:** While `llms.txt` exists and is well-structured, it lacks:
- Publication frequency metadata
- Content categories/clusters
- API endpoint references (if any)
- License / attribution guidelines for AI citation  
**Fix:** Enhance `llms.txt` with richer metadata to help LLMs understand the site's content taxonomy.

---

## 🟢 PASSED CHECKS

| # | Check | Status |
|---|---|---|
| P-01 | `<html lang="en">` attribute | ✅ Present |
| P-02 | `<meta name="viewport">` mobile tag | ✅ Present |
| P-03 | `<meta name="description">` on all pages | ✅ All 40 posts have descriptions |
| P-04 | `jekyll-seo-tag` plugin — canonicals & OG | ✅ Properly configured |
| P-05 | `jekyll-sitemap` plugin — auto-generated | ✅ Configured |
| P-06 | `robots.txt` — AI crawlers allowed | ✅ 7 crawlers explicitly permitted |
| P-07 | Sitemap URL in `robots.txt` | ✅ Present |
| P-08 | Skip-to-content accessibility link | ✅ Present in `default.html` |
| P-09 | Reduced motion media query | ✅ Present in `main.css` |
| P-10 | Organization JSON-LD schema | ✅ Complete with contactPoint |
| P-11 | WebSite JSON-LD schema | ✅ Present (but SearchAction is broken) |
| P-12 | BreadcrumbList JSON-LD schema | ✅ Present on non-home pages |
| P-13 | Article JSON-LD on posts | ✅ Complete with datePublished, author, publisher |
| P-14 | Mobile-responsive CSS | ✅ 3 breakpoints (1024, 768, 480) |
| P-15 | E-E-A-T trust pages exist | ✅ About, Contact, Privacy, Disclaimer, Affiliate Disclosure, AI Disclosure, Editorial Policy — all present |
| P-16 | CNAME configured | ✅ `www.mindyourmacro.com` |

---

## Priority Implementation Order

### Tier 1: Fix Today (Direct Ranking Impact)
1. **CRIT-05** — Remove duplicate H1 from post bodies
2. **CRIT-06** — Strip `\\n\\n` escape sequences from all posts
3. **CRIT-03** — Deploy agent views for all 40 posts
4. **CRIT-04** — Create `default-social.jpg` fallback image
5. **CRIT-01** — Create `404.html`
6. **CRIT-02** — Add favicon set

### Tier 2: Fix This Week (Missed Opportunities)
7. **CRIT-08** — Create `/guides/` and `/categories/` index pages
8. **CRIT-09** — Create `/newsletter/` landing page
9. **CRIT-10** — Add `updated:` dates to all posts
10. **CRIT-11** — Generate FAQPage schema for pillar content
11. **CRIT-12** — Remove broken SearchAction or implement Lunr.js
12. **CRIT-07** — Verify RSS feed generation

### Tier 3: Polish (Competitive Edge)
13. **WARN-01** — Optimize font loading
14. **WARN-03** — Align CSS variable values
15. **WARN-05** — Add specific `image_alt` to posts
16. **WARN-06** — Add HowTo schema support
17. **WARN-07** — Add visible breadcrumb navigation
18. **WARN-09** — Enrich `llms.txt` metadata

---

*End of audit. Total execution time: ~15 minutes across 37 checks.*
