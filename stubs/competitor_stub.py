"""Stub competitor analysis — realistic Nigerian betting market data."""


async def analyse(keyword: str, country: str = "NG", max_competitors: int = 5) -> dict:
    return {
        "keyword": keyword,
        "competitors": [
            {
                "url": "https://www.bettingsites.ng/football-betting/",
                "title": "Best Football Betting Sites in Nigeria 2026",
                "estimated_word_count": 2800,
                "h2_headings": [
                    "Top Football Betting Sites",
                    "How to Bet on Football in Nigeria",
                    "Best Odds for Nigerian Punters",
                    "Deposit Methods in Naira",
                    "Live Betting Features",
                ],
                "has_table": True,
                "has_faq": True,
            },
            {
                "url": "https://www.nairabetting.com/sports/football/",
                "title": "Football Betting Nigeria - Complete Guide",
                "estimated_word_count": 2200,
                "h2_headings": [
                    "Getting Started with Football Betting",
                    "Popular Leagues to Bet On",
                    "Understanding Odds",
                    "Bet Types Explained",
                ],
                "has_table": True,
                "has_faq": False,
            },
            {
                "url": "https://www.betnaija.ng/guides/football-betting-tips/",
                "title": "Football Betting Tips Nigeria",
                "estimated_word_count": 1900,
                "h2_headings": [
                    "Daily Football Tips",
                    "NPFL Betting Guide",
                    "Premier League Tips for Nigerians",
                    "How to Manage Your Bankroll",
                ],
                "has_table": False,
                "has_faq": True,
            },
            {
                "url": "https://www.sportybet.com/ng/football-betting/",
                "title": "SportyBet Football Betting Guide",
                "estimated_word_count": 1600,
                "h2_headings": [
                    "How to Place a Football Bet",
                    "Accumulator Bets",
                    "Cash Out Feature",
                ],
                "has_table": False,
                "has_faq": False,
            },
            {
                "url": "https://www.bet9ja.com/blog/football-betting-nigeria/",
                "title": "Bet9ja Football Betting Nigeria",
                "estimated_word_count": 2500,
                "h2_headings": [
                    "Why Bet on Football with Bet9ja",
                    "Nigerian Premier League Betting",
                    "International Football Markets",
                    "Mobile Betting Guide",
                    "Promotions for New Users",
                ],
                "has_table": True,
                "has_faq": True,
            },
        ],
        "insights": {
            "avg_word_count": 2200,
            "common_headings": [
                "how to bet on football",
                "best betting sites",
                "deposit methods",
                "odds explained",
                "mobile betting",
            ],
            "content_gaps": [
                "live betting strategy for Nigerian leagues",
                "NPFL-specific betting markets",
                "naira deposit limits and processing times",
                "betting regulations in Nigeria",
                "local payment methods (OPay, PalmPay, bank transfer)",
            ],
            "min_word_count_to_compete": 2000,
            "strategic_recommendation": "Cover NPFL-specific betting markets and local payment methods (OPay, PalmPay) — top 5 competitors all focus on international leagues and miss the local Nigerian angle.",
        },
    }
