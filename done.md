# affiliate-mcp — Done

## Sprint 0 — Infrastructure

### 2026-03-30 — Scaffolding
- [x] Fixed CLAUDE.md filename (was CLAUDE.md.md)
- [x] Created folder structure: `routers/`, `services/`, `stubs/`, `credentials/`
- [x] Created `requirements.txt` (fastapi, uvicorn, httpx, python-dotenv, pydantic, aiosqlite)
- [x] Created `.env` with all config keys and `USE_STUBS=true`
- [x] Built FastAPI skeleton (`main.py`) with health check and all router mounts
- [x] Built ledger with SQLite backend
  - `POST /tools/ledger/log` — writes entry, returns id + timestamp
  - `GET /tools/ledger/recent?limit=N` — reads recent entries
- [x] Built stub services returning realistic fake data
  - `stubs/seo_stub.py` — keyword_research, rank_check
  - `stubs/analytics_stub.py` — get_traffic
  - `stubs/cms_stub.py` — publish
- [x] Built stub-backed routers
  - `routers/seo.py` — `/tools/seo/keyword-research`, `/tools/seo/rank-check`
  - `routers/analytics.py` — `/tools/analytics/traffic`
  - `routers/cms.py` — `/tools/cms/publish`
  - `routers/research.py` — placeholder status endpoint
- [x] Created service placeholders (`services/ahrefs.py`, `ga4.py`, `google_search_console.py`, `wordpress.py`) — all raise NotImplementedError for Sprint 2
- [x] All 7 endpoints smoke-tested via curl — all return correct `{success, data, source}` shape
- [x] Server runs on port 8001 with `python main.py`

### 2026-03-30 — Health Check (venv)
- [x] Full endpoint health check under new venv environment
- [x] All 7 endpoints confirmed responding with `success: true` and correct data shapes
- [x] SQLite ledger confirmed persisting entries across requests

### 2026-03-30 — Test Suite
- [x] Created `tests/test_endpoints.py` with 16 tests using pytest + FastAPI TestClient
- [x] Coverage: response shape validation, field presence + types, ledger write-then-read persistence, limit param, USE_STUBS flag
- [x] All 16 tests passing

### 2026-03-30 — SOLID Refactor
- [x] Audited codebase against architectural principles (SOLID, separation of concerns)
- [x] Identified violation: `routers/ledger.py` contained raw SQLite logic
- [x] Extracted all database logic into `db/ledger.py` (`log_entry()`, `get_recent()`)
- [x] Rewrote `routers/ledger.py` to HTTP-only (parse request, call db service, wrap response)
- [x] Router went from 93 lines with embedded SQL to 40 lines of pure HTTP handling
- [x] Re-ran test suite — 16/16 still passing

### 2026-03-30 — Sprint P (Pivot: WordPress → SSH Publisher)
- [x] Identified 7 changes required by updated `mvp-master.md`
- [x] `stubs/cms_stub.py` — replaced `post_id` response with `url` + `path` (SSH publisher shape)
- [x] `routers/cms.py` — changed import from `services.wordpress` → `services.ssh_publisher`, updated source label
- [x] `services/wordpress.py` — deleted, replaced with `services/ssh_publisher.py` (NotImplementedError placeholder)
- [x] `.env` — replaced `WP_*` vars with `SSH_HOST`, `SSH_USER`, `SSH_KEY_PATH`, `SITE_ROOT`
- [x] `requirements.txt` — added `paramiko==3.5.1`
- [x] `.gitignore` — created (credentials/, .env, __pycache__/, *.pyc, .venv/, *.db)
- [x] `tests/test_endpoints.py` — updated CMS field assertions (`post_id` → `path`), added url/path value checks
- [x] Re-ran test suite — 16/16 passing against new spec

---

## Sprint 2 — Real Tools

### 2026-03-30 — SSH Publisher Service
- [x] Built `services/ssh_publisher.py` with four single-responsibility methods:
  - `connect()` — returns authenticated paramiko SSHClient from .env credentials
  - `ensure_directory(client, path)` — creates remote directory via `mkdir -p`
  - `write_file(client, path, content)` — writes content via SFTP
  - `publish(site_id, slug, title, content, meta_description)` — orchestrates the above, returns `{url, path, status}`
- [x] Updated `.env` — `SSH_KEY_PATH` pointed to `~/.ssh/id_rsa`
- [x] SSH connection tested and confirmed working to 68.183.44.120

### 2026-03-30 — Nginx Setup on Cloud Server
- [x] Created `/etc/nginx/sites-available/site-001` config (port 80, root `/var/www/affiliate/site-001`)
- [x] Enabled config, removed default, `nginx -t` passed, reloaded nginx

### 2026-03-30 — First Real Publish
- [x] Published test HTML to `/var/www/affiliate/site-001/test/index.html` via SSH publisher
- [x] Confirmed live at http://68.183.44.120/test/ — HTTP 200, full HTML content returned
- [x] Existing test suite still passes (16/16) — stubs unaffected

### 2026-03-30 — CMS Router Flipped to Real SSH Publisher
- [x] Added per-router stub override: `CMS_USE_STUBS` env var (falls back to global `USE_STUBS`)
- [x] Set `CMS_USE_STUBS=false` in `.env` — CMS now uses real SSH publisher
- [x] SEO and analytics remain on stubs (`USE_STUBS=true`)
- [x] Confirmed via API: `source: "ssh_publisher"` for CMS, `source: "stub"` for SEO/analytics
- [x] Published `clean-test` page via API — confirmed live at http://68.183.44.120/clean-test/ (HTTP 200)
- [x] Fixed test suite: added `CMS_USE_STUBS=true` to test env setup so stubs are used in tests
- [x] Debugged stale uvicorn process issue that was masking correct behavior
- [x] 16/16 tests passing

### 2026-03-30 — GSC Rank-Check Service (Live)
- [x] Copied service account key to `credentials/gsc.json` (from root-level JSON file)
- [x] Installed `google-api-python-client` + `google-auth`, added to `requirements.txt`
- [x] Built `services/google_search_console.py` with four single-responsibility functions:
  - `get_client()` — returns authenticated GSC service via service account
  - `query_search_analytics(site_url, keyword, days)` — queries raw search analytics rows
  - `resolve_site_url(domain)` — resolves domain to GSC property URL (handles URL vs domain properties)
  - `rank_check(domain, keyword)` — orchestrates the above, returns `{domain, keyword, position, url, measured_at, impressions, clicks}`
- [x] Updated `routers/seo.py` — `keyword_research` always stubs (no Ahrefs key); `rank_check` uses per-router `GSC_USE_STUBS` override
- [x] Added `GSC_USE_STUBS=false` to `.env`
- [x] Added `GSC_USE_STUBS=true` to test setup so stubs aren't bypassed in tests
- [x] Discovered nigeriawager.com is registered as URL property (`https://nigeriawager.com/`) not domain property — `resolve_site_url()` handles both
- [x] Real GSC query confirmed: 10 keywords returned with position/impressions/clicks data
- [x] Tested `rank_check('nigeriawager.com', 'betting')` — returned real position, URL, and metrics
- [x] 16/16 tests passing

---

## Sprint P2 — Spec Alignment Check (2026-03-30)

### Status
- [x] Read updated CLAUDE.md — now includes `url_prefix` field in CMS publish spec and updated file path structure (`/var/www/affiliate/{site_id}/{url_prefix}/{slug}/index.html`)
- [x] Read updated done.md — all prior sprint work accounted for
- [x] 16/16 tests passing — no regressions
- [x] No build work required this sprint

### Noted spec changes (from updated CLAUDE.md)
- [x] CMS publish body now includes `url_prefix` field — **implemented** (see Sprint 3 Prep below)
- [x] SSH publisher file path changed — **implemented**
- [x] SSH publisher URL changed — **implemented**
- [ ] Nginx root should be per-`site_id` (e.g. `/var/www/affiliate/nigeriawager`) — server-side change, not yet done
- [ ] `site_id` now uses domain names (e.g. `nigeriawager.com`) not `site-001` — convention change, code supports either

---

## Sprint 3 Prep (2026-03-30)

### url_prefix support added to CMS publish
- [x] `routers/cms.py` — added `url_prefix` field to `PublishRequest` model, passed through to `publish()`
- [x] `services/ssh_publisher.py` — `publish()` now accepts `url_prefix`, constructs path as `{site_root}/{site_id}/{prefix}/{slug}/index.html` and URL as `http://{host}/{prefix}/{slug}/`
- [x] `stubs/cms_stub.py` — updated stub to match new signature and path/URL construction
- [x] Backward compatible: omitting `url_prefix` produces the same paths as before (no prefix segment)
- [x] Prefix normalisation: leading/trailing slashes stripped so `/sports-betting/`, `sports-betting`, `/sports-betting` all produce the same result
- [x] Added `test_publish_with_url_prefix` test — verifies path and URL include prefix
- [x] Renamed `test_publish_fields` → `test_publish_fields_no_prefix` for clarity
- [x] 17/17 tests passing (1 new test)

### 2026-03-30 — Sprint 3 Verification & Logging
- [x] Added request body logging to `routers/cms.py` — `logger.info("cms/publish request: %s", req.model_dump_json())`
- [x] Confirmed `ssh_publisher.publish()` uses `url_prefix` correctly:
  - Path: `/var/www/affiliate/site-001/sports-betting/football-betting-nigeria/index.html`
  - URL: `http://68.183.44.120/sports-betting/football-betting-nigeria/`
- [x] Confirmed nginx `try_files $uri $uri/ =404` with `index index.html` handles subdirectory serving
- [x] End-to-end test: published via SSH with `url_prefix=/sports-betting/`, confirmed live at `http://68.183.44.120/sports-betting/football-betting-nigeria/` — HTTP 200
- [x] 17/17 tests passing

### 2026-03-30 — Competitor Analysis Tool (Built)
- [x] `services/brave_search.py` — `search(keyword, country, max_results)` → list of URLs, filters social/Wikipedia
- [x] `services/page_scraper.py` — `fetch_page(url)` → `{title, word_count, h2_headings, has_table, has_faq, clean_text}`, strips nav/footer/scripts, truncates to 3000 tokens
- [x] `services/competitor_analysis.py` — `analyse(keyword, country, max_competitors)` orchestrates full pipeline: brave search → page scraping → OpenAI insights; `_get_insights()` handles the OpenAI call
- [x] `stubs/competitor_stub.py` — realistic Nigerian betting market data (5 competitors, bettingsites.ng/nairabetting/betnaija/sportybet/bet9ja, NPFL-specific content gaps)
- [x] `routers/competitor.py` — HTTP only, delegates to stub or services, `COMPETITOR_USE_STUBS` override
- [x] Mounted at `/tools/competitor` in `main.py`
- [x] `requirements.txt` — added `beautifulsoup4==4.13.3`, `openai==1.82.0`
- [x] `.env` — added `BRAVE_API_KEY=`, `OPENAI_API_KEY=`, `COMPETITOR_USE_STUBS=true`
- [x] Test env setup updated with `COMPETITOR_USE_STUBS=true`
- [x] Smoke tested via stub: 200 OK, correct `{success, data, source}` shape, 5 competitors, insights with content_gaps
- [x] 17/17 existing tests passing — no regressions

### 2026-03-30 — Competitor Analysis (Live End-to-End)
- [x] Flipped `COMPETITOR_USE_STUBS=false`
- [x] Fixed Brave Search: `country` param not supported for NG — removed from API params (keyword already contains country context)
- [x] Fixed `competitor_analysis.py` signature mismatch: public `analyse(keyword, country, max_competitors)` now orchestrates full pipeline; private `_get_insights(keyword, scraped_pages)` handles OpenAI
- [x] Real test for "football betting Nigeria":
  - Brave returned 5 URLs (football.com, betano.ng, bet9ja, goal.com)
  - 4/5 pages scraped (1 returned 403 — gracefully skipped)
  - goal.com returned 3616 words, 11 h2 headings, table, FAQ section
  - OpenAI returned structured insights with 6 content gaps and strategic recommendation
- [x] Content gaps identified: local payment methods, mobile apps, regulations, responsible gambling, local league odds, Nigeria-specific promotions
- [x] Strategic recommendation: "comprehensive guide on football betting in Nigeria, focusing on local payment methods, mobile apps, and responsible gambling"
- [x] 17/17 existing tests passing — no regressions

### 2026-03-30 — Competitor Analysis Upgrades
- [x] `page_scraper.py` — added 300-word minimum filter; pages below threshold raise `ValueError` and are logged as failed rather than passing thin content downstream
- [x] `competitor_analysis.py` — replaced OpenAI prompt with upgraded version:
  - Now requests: `content_format`, `common_headings`, `missing_nigerian_angles`, `weakest_competitor` (url + reason), `untapped_keyword_variations`, `recommended_word_count`, `recommended_structure` (H2 outline), `strategic_recommendation`
  - Prompt is specific to Nigerian betting affiliates, demands opinionated analysis
- [x] Added `confidence` block to response: `pages_successfully_scraped`, `pages_failed`, `reliability` rating (high/medium/low)
- [x] Real test for "football betting Nigeria":
  - 300-word filter correctly rejected 3 JS-rendered betting apps (14, 16, 9 words)
  - 1 page scraped successfully (goal.com, 3616 words), 4 failed (3 too thin, 1 HTTP 403)
  - Confidence: `low — only 1 of 5 pages returned content`
  - OpenAI returned: `content_format: "guide"`, `recommended_word_count: 4500`, 10-item H2 outline, 5 missing Nigerian angles (NPFL, AFCON, naira fluctuation, mobile data costs, local payment methods), 5 untapped keyword variations
  - Strategic recommendation: comprehensive guide with NPFL/AFCON betting + local payment methods + currency impact
- [x] 17/17 existing tests passing — no regressions

---

## Sprint P3 — SSH Publisher Retired (2026-03-30)

### Architectural change
Publishing now goes directly from affiliate-agents → affiliate-site via internal publish API. The SSH publisher in affiliate-mcp is retired. MCP is now research/SEO/analytics/competitor tools only.

### Cleanup audit — files still referencing retired CMS/SSH publisher
These exist in the codebase but are no longer part of the active architecture:

| File | References | Action needed |
|---|---|---|
| `routers/cms.py` | entire file — retired router | Delete |
| `services/ssh_publisher.py` | entire file — retired service | Delete |
| `stubs/cms_stub.py` | entire file — retired stub | Delete |
| `main.py:8,14` | imports and mounts cms router | Remove cms import and `include_router` |
| `tests/test_endpoints.py` | `CMS_USE_STUBS`, 3 CMS test classes, CMS in stub flag test | Remove CMS tests and env var |
| `.env` | `SSH_HOST`, `SSH_USER`, `SSH_KEY_PATH`, `SITE_ROOT`, `CMS_USE_STUBS` | Remove 5 lines |
| `requirements.txt:7` | `paramiko==3.5.1` | Remove |

No changes made — flagged for cleanup when ready.

## Still TODO
- [ ] Execute cleanup of retired SSH publisher / CMS files (listed above)
- [ ] Ledger populated with real publish data
- [ ] Full pipeline test from agents side (publishing now via affiliate-site)

## Still TODO (Sprint 0 — deferred)
- [ ] All three repos running simultaneously in local dev
- [ ] Confirm shared SQLite path works between affiliate-mcp and affiliate-agents
