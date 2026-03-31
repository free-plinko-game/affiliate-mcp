# Full Project — Autonomous Affiliate Agent System

## Vision
A fully autonomous, self-improving "digital agency" that builds, grows, and optimises gambling affiliate websites. AI agents operate in a defined pipeline, learn from real-world performance data, and continuously refine their strategy — with no human required in the operational loop.

---

## The Four Codebases

| Repo | Purpose | Stack |
|---|---|---|
| `affiliate-frontend` | Agent office dashboard — monitors the system | Flask, HTMX |
| `affiliate-agents` | Agent pipeline + coordination loop + memory | Python, CrewAI |
| `affiliate-mcp` | Tool server — wraps external APIs | Python, FastAPI |
| `affiliate-site` | The actual affiliate website users visit | Flask, Postgres, Jinja2 |

---

## System Architecture (Full)

```
┌─────────────────────────────────────────────────────┐
│              affiliate-frontend                      │
│   Agent office, live feeds, roadmap, strategy        │
│   Performance metrics, sitemap, controls             │
└─────────────────────────┬───────────────────────────┘
                          │ HTTP (read only)
┌─────────────────────────▼───────────────────────────┐
│              affiliate-agents                        │
│  ┌──────────────────────────────────────────────┐   │
│  │           COORDINATION LAYER                 │   │
│  │  SEO Agent (weekly) + Coordinator (daily)    │   │
│  └──────────────────┬───────────────────────────┘   │
│                     │ strategy doc + roadmap item    │
│  ┌──────────────────▼───────────────────────────┐   │
│  │           EXECUTION PIPELINE                 │   │
│  │  Researcher → Writer → Developer → Publisher │   │
│  └──────────────────┬───────────────────────────┘   │
│                     │                               │
│  ┌──────────────────▼───────────────────────────┐   │
│  │           MEMORY SYSTEM                      │   │
│  │  Ledger · Strategy versions · Roadmap        │   │
│  └──────────────────────────────────────────────┘   │
└──────────────┬──────────────────┬───────────────────┘
               │ HTTP (tools)     │ HTTP (publish)
┌──────────────▼──────┐  ┌───────▼───────────────────┐
│   affiliate-mcp     │  │     affiliate-site         │
│   SEO · Analytics   │  │   Templates · Postgres     │
│   Competitor        │  │   Bookmakers · Bonuses     │
│   Ledger tools      │  │   Pages · Odds             │
└──────────────┬──────┘  └───────────────────────────┘
               │
  Ahrefs · GSC · GA4 · Brave · OpenAI
```

---

## How The Four Codebases Connect

```
affiliate-agents
  └── reads tools from    → affiliate-mcp (/tools/*)
  └── publishes content to → affiliate-site (/api/publish)
  └── reads bookmaker data → affiliate-site (/api/bookmakers)
  └── exposes activity to  → affiliate-frontend (/api/*)

affiliate-frontend
  └── reads from          → affiliate-agents only
  └── never talks to      → affiliate-mcp or affiliate-site directly

affiliate-mcp
  └── never talks to      → affiliate-site
  └── never talks to      → affiliate-agents (agents call MCP, not reverse)

affiliate-site
  └── receives publishes from → affiliate-agents
  └── serves pages to        → end users (Nginx)
  └── never talks to         → affiliate-agents or affiliate-mcp
```

---

## Codebase 1 — affiliate-frontend

### Vision
A glass-wall view into the agency. Watch agents work in near-real-time, review decisions, track performance trends, understand why the system made the choices it did.

### Full Feature Set
- **Agent office view** — visual desks, active states, speech bubbles
- **Activity feed** — every agent action, timestamped, colour-coded
- **Roadmap board** — content pipeline, statuses, categories
- **Strategy timeline** — version history, diff view, correlation markers
- **Sitemap** — full site architecture, URLs, word counts, rankings
- **Ledger browser** — searchable, filterable, expandable entries
- **Performance dashboard** — traffic + ranking trends per page
- **Controls** — trigger pipeline, SEO Agent, Coordinator manually

---

## Codebase 2 — affiliate-agents

### Full Agent Roster

#### Scheduled Agents
| Agent | Runs | Responsibility |
|---|---|---|
| **SEO Agent** | Weekly + manual | Builds content roadmap, analyses competitor gaps, defines URL structure |
| **Coordinator** | Daily + manual | Reads roadmap + ledger, assigns next item, writes strategy doc |

#### Execution Pipeline
| Agent | Responsibility |
|---|---|
| **Researcher** | Deep keyword research on assigned roadmap item |
| **Writer** | Produces long-form HTML content using competitor insights + DB data |
| **Developer** | Wraps content in professional site template (selects template, adds components) |
| **Publisher** | POSTs to affiliate-site /api/publish, marks roadmap item published |

#### Future Agents
| Agent | Responsibility |
|---|---|
| **Evaluator** | Scores pipeline cycles against performance data |
| **Link Scout** | Identifies link building opportunities |
| **Risk Monitor** | Flags compliance issues in content |
| **Niche Scout** | Proposes new site opportunities |

### Reward / Punishment System
```
Score components:
  Ranking improvement     → weighted 40%
  Traffic delta           → weighted 30%
  Conversion delta        → weighted 20%
  Content quality score   → weighted 10%

Verdicts:
  Score > 70  → positive  → pattern reinforced in strategy
  Score 40-70 → neutral   → noted, watching
  Score < 40  → negative  → pattern deprioritised
```

### Memory System
1. **Ledger** (SQLite, append-only) — truth log of every action
2. **Strategy versions** (SQLite) — current operating playbook
3. **Roadmap** (SQLite) — content pipeline with slugs + categories
4. **RAG layer** (future) — retrieval over ledger for large history

---

## Codebase 3 — affiliate-mcp

### Full Tool Set

**SEO Tools**
```
/tools/seo/keyword-research     → Ahrefs (stub at MVP)
/tools/seo/rank-check           → GSC (live)
/tools/seo/competitor-analysis  → Brave + OpenAI (live)
```

**Analytics Tools**
```
/tools/analytics/traffic        → GA4
/tools/analytics/search-console → GSC
```

**Research Tools**
```
/tools/research/niche-trends    → Google Trends (future)
/tools/research/regulation-check → jurisdiction risk (future)
```

**Ledger Tools**
```
/tools/ledger/log               → write action entry
/tools/ledger/recent            → read recent entries
/tools/ledger/query             → filtered query
```

**Note:** CMS/publish tools removed — publishing now goes direct to affiliate-site API, not through MCP.

---

## Codebase 4 — affiliate-site

### Vision
A professionally designed affiliate website that looks and functions like a real iGaming affiliate. Dynamic pages served from Postgres. Content published by agents through the internal API. Templates designed to convert.

### The Six Page Templates
1. **Homepage** — top picks, featured bonus, latest content, category nav
2. **Bookmaker Review** — star rating, pros/cons, bonus card, expert verdict
3. **Bonus Review** — value hero, step-by-step claim, wagering breakdown
4. **Evergreen Comparison** — ranked table, per-bookmaker sections, FAQ
5. **News Doorway** — clean article, related CTAs, related articles
6. **Odds Comparison** — live odds table (API-fed), best odds highlighted

### Postgres Database
```
bookmakers          → operator data, affiliate links, ratings
bonuses             → offers, wagering requirements, verification dates
pages               → published content from agent pipeline
odds_snapshots      → live odds data (future API integration)
content_references  → verified facts agents use when writing
site_config         → top picks, featured bonus, nav structure
```

### On-Page Conversion Elements
- Comparison table (ranked, mobile-friendly)
- Bonus card (value prominent, CTA, T&Cs)
- Star rating widget
- Pros/cons table
- FAQ accordion
- Expert verdict box
- CTA buttons (green, affiliate-tracked)
- Responsible gambling bar (every page, non-dismissable)

### Internal Publish API
```
POST /api/publish           ← agents publish content here
GET  /api/bookmakers        ← agents read verified bookmaker data
GET  /api/content-references ← agents read verified facts
```

---

## Compliance & Risk

- **Risk Monitor agent** checks content against NLRC guidelines
- **Jurisdiction awareness** — Nigerian regulatory context throughout
- **Affiliate link tracking** — all CTAs tracked, none hardcoded
- **Content freshness** — bonus data has last_verified date, agent flags stale content
- **Responsible gambling** — present on every page, non-negotiable

---

## Scaling Path

```
Phase 1 — MVP ✅
  1 site · 1 niche · 4 agents · manual trigger · SSH publishing

Phase 2 — Site Infrastructure (current)
  affiliate-site codebase · Postgres · Developer Agent
  6 templates · comparison tables · bookmaker database

Phase 3 — Full Agent Roster
  Evaluator · reward/punishment scoring · Link Scout
  Real performance data driving strategy

Phase 4 — Multi-site
  Coordinator allocates capacity across sites
  Niche Scout proposes new opportunities

Phase 5 — Intelligence Layer
  RAG memory · agent prompt self-optimisation
  Odds API integration · real-time data

Phase 6 — Full Hive
  Agents spawn sub-tasks · full parallelism
  Autonomous site creation · self-scaling
```

---

## Technology Stack

| Component | Current | Future |
|---|---|---|
| Agent framework | CrewAI + OpenAI GPT-4o-mini | LangGraph for coordination layer |
| Operational DB | SQLite | SQLite (ledger stays simple) |
| Site DB | — | Postgres |
| Frontend | Flask + HTMX | Flask + HTMX |
| Site | Flask + Jinja2 | Flask + Jinja2 |
| Scheduling | APScheduler | Celery at scale |
| Deployment | Single VPS + Nginx | Docker-compose, then separate services |
| SEO data | GSC (live) + Ahrefs stub | Ahrefs when key available |
| Competitor analysis | Brave + OpenAI | Brave + OpenAI + Ahrefs |

---

## Success Metrics

- **Organic traffic growth** — month-on-month across managed sites
- **Keyword portfolio** — new KWs entering top 20
- **Conversion rate** — organic traffic to affiliate clicks
- **Content quality** — word count, structure, competitor comparison
- **Cycle time** — new target KW to published, indexed content
- **Human intervention rate** — trending toward zero
- **Strategy doc quality** — each version reflects real lessons learned