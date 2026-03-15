from typing import List, Optional, Sequence

from .constants import LOG_LINE_RE, NORMALIZE_RULES
from .model import LogEvent


def normalize_message(message: str) -> str:
    text = message.strip()
    for pattern, repl in NORMALIZE_RULES:
        text = pattern.sub(repl, text)
    return text.strip()


def parse_line(line: str) -> Optional[LogEvent]:
    if not line.strip():
        return None

    match = LOG_LINE_RE.match(line)
    if not match:
        return LogEvent(
            timestamp=None,
            level="UNKNOWN",
            component="unknown",
            message=line.strip(),
            normalized=normalize_message(line),
        )

    ts = match.group("ts")
    level = (match.group("lvl1") or match.group("lvl2") or "").strip().upper() or "UNKNOWN"
    comp = (match.group("comp") or "").strip() or "unknown"
    msg = (match.group("msg") or "").strip()
    return LogEvent(timestamp=ts, level=level, component=comp, message=msg, normalized=normalize_message(msg))


def parse_chunk(lines: Sequence[str], start_line_no: int) -> List[tuple[int, LogEvent]]:
    out: List[tuple[int, LogEvent]] = []
    for i, raw in enumerate(lines):
        evt = parse_line(raw)
        if evt is not None:
            out.append((start_line_no + i, evt))
    return out
