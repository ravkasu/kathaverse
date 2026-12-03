"""Channel stats and monetization progress.

  python -m pipeline.analytics --channel kathaverse     # -> reports/kathaverse/<date>.md (+ history.csv)

Uses the YouTube Data API (about 2 units a run) and the YouTube Analytics API (its own free
quota) for watch hours and Shorts views. Read-only.
"""
