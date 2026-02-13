# Skill: GSC-Gap-Finder
**Metadata:**
- Name: gsc_gap_finder
- Version: 1.2.0
- Contributor: OpenClaw-Community-Stable

**Instructions:**
1. Connect to GSC API via `GOOGLE_CREDENTIALS_JSON`.
2. Fetch last 30 days of search data.
3. Filter for: Impressions > 500 AND Position > 11 AND CTR < 2%.
4. Sort by "Potential" (Impressions / Position).
5. Output findings to `data/shared/scout_report.json`.
