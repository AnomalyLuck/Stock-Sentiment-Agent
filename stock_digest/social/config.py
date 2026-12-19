"""Social-source configuration, ported from Sentiment-Search `app/config.py`.

Values are read once at import from the environment, after merging the current
directory's .env as data (no shell execution or interpolation; exported variables
win), the same way `runner.load_settings` reads the digest settings. Only the names
below are taken from .env. Every key stays on the server: none is sent to the page.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import dotenv_values

NAMES = (
    "FINNHUB_API_KEY", "OPENAI_API_KEY", "OPENAI_VERIFY_MODEL", "SOCIAL_ALIAS_MODEL",
    "REDDIT_API_KEY", "REDDIT_API_BASE", "REDDIT_CACHE_TTL", "REDDIT_MEGATHREAD_CACHE_TTL",
    "REDDIT_MAX_SUBREDDITS_PER_QUERY", "REDDIT_MAX_COMMENT_TREES_PER_QUERY", "REDDIT_DAILY_CALL_BUDGET",
    "X_API_PROVIDER", "X_API_KEY", "BLIPBIRD_API_KEY", "X_API_BASE", "X_MAX_PAGES", "X_DAILY_TWEET_BUDGET",
    "X_PAGE_INTERVAL_S", "X_MIN_FOLLOWERS", "X_CACHE_TTL",
    "YOUTUBE_API_KEY", "SEEKING_ALPHA_API_KEY",
)

_local = dotenv_values(Path.cwd() / ".env", interpolate=False)
for _name in NAMES:
    if _local.get(_name) is not None:
        os.environ.setdefault(_name, _local[_name])

# News retrieval (retrieval.py): Finnhub company-news plus Google News RSS. The digest and
# material news read one fetch of it (stock_digest/news.py); without a key, Google News only.
FINNHUB_API_KEY: str = os.getenv("FINNHUB_API_KEY", "")
FINNHUB_BASE_URL: str = "https://finnhub.io/api/v1"

# Company-alias lookup (aliases.py) uses this app's OpenAI key; without it, the
# Yahoo company name plus static seeds are used. Model defaults to the reviewer model.
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
ALIAS_MODEL: str = (os.getenv("SOCIAL_ALIAS_MODEL") or os.getenv("OPENAI_VERIFY_MODEL") or "gpt-4.1-mini").strip()

# Social sources (all optional; a missing key disables that source, no error).
# Reddit comments come from redditapis.com ($0.002/read) — see
# Sentiment-Search tests/fixtures/reddit-api-contract.md for the verified contract.
REDDIT_API_KEY: str = os.getenv("REDDIT_API_KEY", "")
REDDIT_API_BASE: str = os.getenv("REDDIT_API_BASE", "https://api.redditapis.com")
REDDIT_CACHE_TTL: int = int(os.getenv("REDDIT_CACHE_TTL", "900"))
REDDIT_MEGATHREAD_CACHE_TTL: int = int(os.getenv("REDDIT_MEGATHREAD_CACHE_TTL", "300"))
REDDIT_MAX_SUBREDDITS_PER_QUERY: int = int(os.getenv("REDDIT_MAX_SUBREDDITS_PER_QUERY", "13"))
REDDIT_MAX_COMMENT_TREES_PER_QUERY: int = int(os.getenv("REDDIT_MAX_COMMENT_TREES_PER_QUERY", "16"))
REDDIT_DAILY_CALL_BUDGET: int = int(os.getenv("REDDIT_DAILY_CALL_BUDGET", "1000"))
# Keep the selected credential paired with its provider. A previous custom
# X_API_BASE must never receive a Blipbird key.
X_API_PROVIDER: str = os.getenv("X_API_PROVIDER", "")
if X_API_PROVIDER == "blipbird":
    X_API_KEY = os.getenv("BLIPBIRD_API_KEY", "").strip()
    X_API_BASE = "https://api.blipbird.com"
else:
    X_API_KEY = os.getenv("X_API_KEY", "")
    X_API_BASE = os.getenv("X_API_BASE", "https://api.twitterapi.io")
X_MAX_PAGES: int = int(os.getenv("X_MAX_PAGES", "2"))
# Keep the default daily target near $0.45 at $0.30/1k search results.
# Count returned posts before filtering. A final page can exceed the target.
_default_budget = "1500" if X_API_PROVIDER == "blipbird" else "3000"
X_DAILY_TWEET_BUDGET: int = int(os.getenv("X_DAILY_TWEET_BUDGET", _default_budget))
# Pause between sequential pages. 0 on paid credits; a free-tier key needs 5.5
# (one request per 5 s) with X_MAX_PAGES=1 to fit the social source timeout.
X_PAGE_INTERVAL_S: float = float(os.getenv("X_PAGE_INTERVAL_S", "0"))
X_MIN_FOLLOWERS: int = int(os.getenv("X_MIN_FOLLOWERS", "250"))  # bot floor
X_CACHE_TTL: int = int(os.getenv("X_CACHE_TTL", "900"))
SEEKING_ALPHA_API_KEY: str = os.getenv("SEEKING_ALPHA_API_KEY", "")
YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "")
