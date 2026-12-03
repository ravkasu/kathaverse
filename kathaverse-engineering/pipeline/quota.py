"""YouTube Data API quota ledger, shared by every module that calls the API.

The quota resets at midnight Pacific Time, so days are keyed in America/Los_Angeles.
Call `ledger.spend("search.list")` BEFORE each API call. It raises QuotaExceeded if the
call would push the day's total past (daily_limit - safety_margin).
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

RESET_TZ = ZoneInfo("America/Los_Angeles")
KEEP_DAYS = 31


class QuotaExceeded(RuntimeError):
    pass


class QuotaLedger:
    def __init__(self, path, daily_limit: int, costs: dict, safety_margin: int = 0, clock=None):
        self.path = Path(path)
        self.daily_limit = daily_limit
        self.safety_margin = safety_margin
        self.costs = costs
        self._clock = clock or (lambda: datetime.now(RESET_TZ))
        self.tag: str | None = None        # e.g. the channel key; spending is also counted per tag

    @classmethod
    def from_config(cls, cfg: dict, root: Path, clock=None) -> "QuotaLedger":
        q = cfg["quota"]
        return cls(root / q["ledger_file"], q["daily_limit"], q["costs"], q.get("safety_margin", 0), clock)

    # --- state -----------------------------------------------------------
    def _load(self) -> dict:
        if self.path.exists():
            return json.loads(self.path.read_text() or "{}")
        return {}

    def _save(self, data: dict) -> None:
        cutoff = (self._clock().astimezone(RESET_TZ) - timedelta(days=KEEP_DAYS)).date().isoformat()
        data = {k: v for k, v in data.items() if k >= cutoff}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, sort_keys=True))
        tmp.replace(self.path)

    def today(self) -> str:
        return self._clock().astimezone(RESET_TZ).date().isoformat()

    @property
    def budget(self) -> int:
        return self.daily_limit - self.safety_margin

    def used_today(self) -> int:
        return self._load().get(self.today(), {}).get("total", 0)

    def remaining(self) -> int:
        return self.budget - self.used_today()

    def used_by(self, tag: str) -> int:
        return self._load().get(self.today(), {}).get("by", {}).get(tag, 0)

    # --- spending --------------------------------------------------------
    def cost(self, op: str, n: int = 1) -> int:
        if op not in self.costs:
            raise KeyError(f"Unknown API operation '{op}': add its cost to quota.costs in config.yaml")
        return self.costs[op] * n

    def can_spend(self, op: str, n: int = 1) -> bool:
        return self.cost(op, n) <= self.remaining()

    def spend(self, op: str, n: int = 1) -> int:
        units = self.cost(op, n)
        data = self._load()
        day = data.setdefault(self.today(), {"total": 0, "ops": {}})
        if day["total"] + units > self.budget:
            raise QuotaExceeded(
                f"{op} needs {units} units but only {self.budget - day['total']} remain today "
                f"(resets at midnight Pacific Time)"
            )
        day["total"] += units
        day["ops"][op] = day["ops"].get(op, 0) + n
        if self.tag:
            by = day.setdefault("by", {})
            by[self.tag] = by.get(self.tag, 0) + units
        self._save(data)
        return units
