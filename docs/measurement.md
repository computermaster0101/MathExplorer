# Discoverability and engagement measurement plan

Issue #107. Process document: no code collects anything new. It uses what the site already has (Search Console, Bing Webmaster Tools, and the consent-gated GA4 events in `js/shell/analytics.js`) and keeps to the Privacy note (`README.md`, the ? menu). Nothing here adds tracking, cookies or personal data.

## Rules

- Only aggregate numbers. Never record individual visitors, IP addresses or view codes (page views already carry only the explorer's name).
- No new trackers, pixels or third-party scripts. A new event needs the Privacy note checked first.
- Every improvement found goes into its own ticket, linked from the review log below.

## Manual steps (owner only; accounts and DNS are not done in code)

1. **Google Search Console**: add `https://mathexplorer.thedigitalspace.net/` as a URL-prefix property (HTML-file or DNS TXT verification; a verification file would be a separate small PR). Submit `sitemap.xml`. Use URL Inspection → Request indexing for `/` and each of the 12 `explore/*.html` pages.
2. **Bing Webmaster Tools**: sign in, import the site from Search Console, submit `sitemap.xml`.
3. **GA4** (`G-LK5Z3FJD40`): in Reports → Engagement → Events, mark nothing as personal; check that data retention is 2 months (Admin → Data settings) unless the privacy note says otherwise; mark `explorer_open` as a key event if wanted.
4. Add the Search Console and GA4 views to a bookmark folder; record who has access.

## Metrics and where to read them

| Metric | Source |
|---|---|
| Indexed pages (of 13: home + 12) | Search Console → Pages; `site:mathexplorer.thedigitalspace.net` |
| Organic impressions, clicks, CTR, top queries | Search Console → Performance; Bing → Search Performance |
| Referring websites | Search Console → Links (external); GA4 → Acquisition → Traffic acquisition (source / medium) |
| Visits to the 12 topic pages | Search Console → Performance filtered by page `/explore/`; GA4 landing pages |
| Visitors exploring several worlds | GA4 event `explorer_open` (`explorer`, `via`): count users with 2+ distinct `explorer` values; `via=menu` counts in-app moves. Only consenting visitors are fully counted; cookie-free pings are undercounted, so read it as a trend, not a total |
| Feature use | `toolbar`, `shape_view`, `snapshot`, `share_link` events |

## Schedule

| Days | Focus | Review |
|---|---|---|
| 1–7 | Indexing: verify, submit sitemaps, request indexing, record baseline | End of week 1 |
| 8–30 | Navigation and content | Weekly, then day 30 |
| 31–60 | Gallery and activities | Day 45 and day 60 |
| 61–90 | Community outreach | Day 75 and day 90 |

After day 90 review monthly.

## Baseline (fill in on day 1 / week 1)

| Date | Indexed pages | Impressions (28 d) | Clicks (28 d) | Referring sites | Users with 2+ explorers | Notes |
|---|---|---|---|---|---|---|
| _not yet recorded_ | | | | | | |

## Review log

| Date | What changed | Ticket for any improvement |
|---|---|---|
| | | |
