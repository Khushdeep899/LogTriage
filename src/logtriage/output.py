from typing import Dict, List
import time

from .model import Cluster


def clusters_to_json(clusters: List[Cluster], *, include_samples: bool) -> Dict[str, object]:
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "clusters": [
            {
                "component": c.component,
                "signature": c.signature,
                "count": c.count,
                "levels": dict(c.levels),
                "top_level": c.top_level(),
                "first_ts": c.first_ts,
                "last_ts": c.last_ts,
                "samples": c.samples if include_samples else [],
            }
            for c in clusters
        ],
    }


def format_text_report(clusters: List[Cluster], *, show_samples: bool) -> str:
    lines: List[str] = ["Log Triage Report", "=" * 72]
    if not clusters:
        lines.append("No clusters matched the filters.")
        return "\n".join(lines)

    for idx, c in enumerate(clusters, start=1):
        lines.append(f"[{idx}] {c.component}  |  count={c.count}  |  top_level={c.top_level()}")
        lines.append(f"     signature: {c.signature}")
        if c.first_ts or c.last_ts:
            lines.append(f"     window: {c.first_ts or '?'}  ->  {c.last_ts or '?'}")
        if c.levels:
            level_summary = ", ".join(f"{k}={v}" for k, v in c.levels.most_common())
            lines.append(f"     levels: {level_summary}")
        if show_samples and c.samples:
            lines.append("     samples:")
            for s in c.samples[:3]:
                lines.append(f"       - {s}")
        lines.append("-" * 72)

    return "\n".join(lines)
