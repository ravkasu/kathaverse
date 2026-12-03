"""Rising Google Trends queries for seed keywords (via pytrends, no key, no quota).

pytrends is unofficial and Google often blocks it (HTTP 429). Every failure is caught:
this source returns what it could get plus a list of warnings, never raises.
"""
from __future__ import annotations

import time
import warnings as _warnings

# pytrends triggers pandas FutureWarnings on every call; they are noise, not problems.
_warnings.filterwarnings("ignore", category=FutureWarning, module="pytrends")

BREAKOUT = 5000  # Trends shows "Breakout" for >5000% growth; pytrends reports it as a big int


def _client():
    from pytrends.request import TrendReq
    return TrendReq(hl="en-US", tz=-330, timeout=(10, 25), retries=0)


def rising_queries(keywords, geo="IN", timeframe="now 7-d", client=None, pause=1.5):
    """Return (rows, warnings). rows: [{"query", "value", "seed"}], value = % rise."""
    rows, warnings = [], []
    try:
        client = client or _client()
    except Exception as exc:  # import or network setup problem
        return [], [f"Google Trends unavailable: {exc}"]

    for seed in keywords:
        try:
            client.build_payload([seed], geo=geo, timeframe=timeframe)
            related = client.related_queries() or {}
            rising = (related.get(seed) or {}).get("rising")
            if rising is not None and len(rising):
                for _, r in rising.iterrows():
                    rows.append({"query": str(r["query"]), "value": min(int(r["value"]), BREAKOUT), "seed": seed})
        except Exception as exc:
            msg = str(exc)
            warnings.append(f"Trends failed for '{seed}': {msg[:120]}")
            if "429" in msg:
                warnings.append("Google Trends is rate-limiting this IP; skipped the remaining keywords")
                break
        if pause:
            time.sleep(pause)
    return rows, warnings
