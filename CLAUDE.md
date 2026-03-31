# CLAUDE.md — affiliate-mcp

## Architectural Principles (Non-Negotiable)
This codebase follows SOLID principles and strict separation of concerns.

- **Single responsibility** — every module, class and function does one thing only
- **Routers** — handle HTTP only, no business logic, no SQL, no service logic
- **Business logic** — lives in services/ only
- **Database logic** — lives only in db/ledger.py
- **No function does more than one thing** — if it needs a comment to explain a second responsibility, split it

Any code that violates these principles should be flagged and refactored immediately.

---

## Session Logging (Non-Negotiable)
After every session, update `done.md` in the repo root with:
- What was built or changed
- What was tested and the result
- Any violations found and fixed
- What is explicitly NOT done yet / waiting for next sprint

---

## What this repo is
The MCP (tool) server. Wraps all external APIs behind a clean internal HTTP interface. Every research, SEO, analytics, and competitor tool the agents need lives here.

**Important change from MVP:** This repo no longer handles publishing. Content publishing now goes directly from affiliate-agents to affiliate-site via the internal publish API. The SSH publisher has been retired.

This repo does NOT contain agent logic. It does NOT publish content. It does NOT talk to affiliate-site.

---

## Stack
- Python
- FastAPI
- httpx (outbound API calls)
- beautifulsoup4 (competitor page scraping)
- SQLite (ledger — shared with affiliate-agents)

---

## Repo Structure
```
affiliate-mcp/
├── CLAUDE.md
├── done.md
├── .env
├── .gitignore
├── requirements.txt
├── main.py
├── routers/
│   ├── seo.py              ← HTTP only
│   ├── analytics.py        ← HTTP only
│   ├── competitor.py       ← HTTP only
│   ├── ledger.py           ← HTTP only
│   └── research.py         ← placeholder
├── services/
│   ├── ahrefs.py           ← NotImplementedError (no key yet)
│   ├── google_search_console.py  ← live (nigeriawager.com)
│   ├── ga4.py              ← future
│   ├── brave_search.py     ← live
│   ├── page_scraper.py     ← live (300 word filter)
│   └── competitor_analysis.py ← live (OpenAI GPT-4o-mini)
├── db/
│   └── ledger.py           ← all SQLite logic here only
├── stubs/
│   ├── seo_stub.py
│   ├── analytics_stub.py
│   └── competitor_stub.py
└── credentials/
    ├── server_key.pem      ← retained for now, deprecated
    └── gsc.json            ← GSC service account
```

**Note:** `services/ssh_publisher.py` and `routers/cms.py` are retired. Do not recreate them. Publishing is handled by affiliate-site.

---

## Tool Endpoints

### SEO
```
POST /tools/seo/keyword-research
  body:    { "keyword": "best sports betting sites Nigeria", "country": "NG" }
  returns: { "success": true, "data": { "volume": 8100, "difficulty": 42, "cpc": 2.10, "related": [...] }, "source": "ahrefs_stub" }

POST /tools/seo/rank-check
  body:    { "domain": "nigeriawager.com", "keyword": "sports betting Nigeria" }
  returns: { "success": true, "data": { "position": 4, "url": "...", "impressions": 120, "clicks": 14, "measured_at": "..." }, "source": "gsc" }
```

### Analytics
```
POST /tools/analytics/traffic
  body:    { "site_id": "nigeriawager.com", "date_range": "last_30_days" }
  returns: { "success": true, "data": { "sessions": 4200, "users": 3800, "bounce_rate": 0.62 }, "source": "ga4_stub" }
```

### Competitor Analysis
```
POST /tools/competitor/analyse
  body: {
    "keyword": "football betting Nigeria",
    "country": "NG",
    "max_competitors": 5
  }
  returns: {
    "success": true,
    "data": {
      "keyword": "football betting Nigeria",
      "competitors": [...],
      "insights": {
        "avg_word_count": 2200,
        "content_format": "guide",
        "common_headings": [...],
        "missing_nigerian_angles": [...],
        "weakest_competitor": { "url": "...", "reason": "..." },
        "untapped_keyword_variations": [...],
        "recommended_word_count": 4500,
        "recommended_structure": [...],
        "strategic_recommendation": "...",
        "confidence": { "scraped": 2, "failed": 3, "reliability": "low" }
      }
    },
    "source": "brave_openai"
  }
```

### Ledger
```
POST /tools/ledger/log
  body:    { "pipeline_run_id": "...", "agent": "...", "action": "...", "input_summary": "...", "output_summary": "...", "target_url": "...", "target_kw": "...", "status": "..." }
  returns: { "success": true, "data": { "id": 1, "timestamp": "..." }, "source": "ledger" }

GET  /tools/ledger/recent?limit=20
  returns: { "success": true, "data": [...ledger entries] }
```

---

## Response Format (All Endpoints)

**Success:**
```json
{ "success": true, "data": { ... }, "source": "service_name" }
```

**Error:**
```json
{ "success": false, "error": "Human readable message", "source": "service_name" }
```

Never return a 500. All external failures caught and returned as `success: false`.

---

## Competitor Analysis Architecture

Three single-responsibility services:

**services/brave_search.py**
```python
search(keyword, country, max_results) → list of URLs
```
- Uses country='GB' with Nigeria in query string (NG not supported)
- Filters out Nigerian operators (bet9ja.com, sportybet.com etc.)
- Filters out noise (wikipedia, social media)

**services/page_scraper.py**
```python
fetch_page(url) → { title, word_count, h2_headings, has_table, has_faq, clean_text }
```
- Strips nav/footer/scripts with BeautifulSoup
- Rejects pages under 300 words (JS-rendered shells)
- Returns max 3000 tokens of clean text

**services/competitor_analysis.py**
```python
analyse(keyword, scraped_pages) → insights dict
```
- Sends cleaned content to OpenAI GPT-4o-mini
- Nigerian market focused prompt
- Returns structured insights including recommended_structure

---

## Stub System

```
USE_STUBS=true              ← global default
GSC_USE_STUBS=false         ← GSC live
COMPETITOR_USE_STUBS=false  ← competitor analysis live
```

---

## Environment Variables (.env)
```
# External APIs
AHREFS_API_KEY=
GSC_CREDENTIALS_PATH=./credentials/gsc.json
GSC_USE_STUBS=false
GA4_PROPERTY_ID=
GA4_CREDENTIALS_PATH=./credentials/ga4.json

# Competitor Analysis
BRAVE_API_KEY=
OPENAI_API_KEY=
COMPETITOR_USE_STUBS=false

# App
DATABASE_PATH=C:/Users/hughe/Affiliate Factory 3/MCP/ledger.db
PORT=8001
USE_STUBS=true
```

---

## .gitignore
```
credentials/
.env
__pycache__/
*.pyc
.venv/
*.db
```

---

## Key Rules for Claude Code
- Routers delegate everything — no scraping, no OpenAI, no SQL inside routers
- No CMS or publishing tools — that is affiliate-site's responsibility
- No SSH publisher — retired, do not recreate
- All database logic in db/ledger.py only
- credentials/ never committed to git
- All external failures return success:false
- page_scraper never sends more than 3000 tokens to OpenAI per page
- Stubs return realistic Nigerian market data