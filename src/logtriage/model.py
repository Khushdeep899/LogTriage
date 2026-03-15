from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Counter as CounterType, Dict, Optional

SEVERITY_ORDER: Dict[str, int] = {
    "TRACE": 10,
    "DEBUG": 20,
    "INFO": 30,
    "NOTICE": 35,
    "WARN": 40,
    "WARNING": 40,
    "ERROR": 50,
    "ERR": 50,
    "CRITICAL": 60,
    "FATAL": 70,
    "UNKNOWN": 0,
}


def severity_score(level: str) -> int:
    return SEVERITY_ORDER.get(level.upper(), 0)


@dataclass(frozen=True)
class LogEvent:
    timestamp: Optional[str]
    level: str
    component: str
    message: str
    normalized: str


@dataclass
class Cluster:
    component: str
    signature: str
    count: int = 0
    levels: CounterType[str] = field(default_factory=Counter)
    first_ts: Optional[str] = None
    last_ts: Optional[str] = None
    samples: list[str] = field(default_factory=list)

    def max_severity(self) -> int:
        if not self.levels:
            return 0
        return max(severity_score(lvl) for lvl in self.levels.keys())

    def top_level(self) -> str:
        if not self.levels:
            return "UNKNOWN"
        items = list(self.levels.items())
        items.sort(key=lambda x: (x[1], severity_score(x[0])), reverse=True)
        return items[0][0]
