from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional, Sequence

from .cluster import build_clusters, select_top_clusters
from .io import read_all_lines_from_files, read_all_lines_from_stdin
from .model import Cluster, LogEvent, severity_score
from .output import clusters_to_json, format_text_report
from .parser import parse_chunk, parse_line


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="log_triage.py", description="Parallel log triage CLI.")
    p.add_argument("--file", "-f", action="append", default=[], help="Log file path (repeatable). If omitted, read stdin.")
    p.add_argument("--threads", type=int, default=os.cpu_count() or 4, help="Number of parsing threads.")
    p.add_argument("--chunk-size", type=int, default=5000, help="Lines per chunk for parallel parsing.")
    p.add_argument("--top", type=int, default=10, help="Max clusters to show.")
    p.add_argument("--min-count", type=int, default=3, help="Only show clusters with at least this many occurrences.")
    p.add_argument("--issue-level", choices=["any", "warn", "error"], default="warn", help="What counts as an issue for exit code 1.")
    p.add_argument("--output", choices=["text", "json"], default="text", help="Output format.")
    p.add_argument("--no-samples", action="store_true", help="Do not include samples in output.")
    p.add_argument("--max-samples", type=int, default=3, help="Samples stored per cluster.")
    p.add_argument("--verbose", action="store_true", help="Print timing/debug info to stderr.")
    p.add_argument("--run-tests", action="store_true", help="Run built-in unit tests and exit.")
    return p.parse_args(argv)


def issue_min_severity(issue_level: str) -> int:
    if issue_level == "any":
        return 0
    if issue_level == "warn":
        return severity_score("WARN")
    if issue_level == "error":
        return severity_score("ERROR")
    return 0


def validate_args(ns: argparse.Namespace) -> Optional[str]:
    if ns.threads <= 0:
        return "--threads must be >= 1"
    if ns.chunk_size <= 0:
        return "--chunk-size must be >= 1"
    if ns.top <= 0:
        return "--top must be >= 1"
    if ns.min_count <= 0:
        return "--min-count must be >= 1"
    if ns.max_samples < 0:
        return "--max-samples must be >= 0"
    for path in ns.file:
        if not os.path.isfile(path):
            return f"file not found: {path}"
    return None


def run(argv: Optional[Sequence[str]] = None) -> int:
    ns = parse_args(argv)
    if ns.run_tests:
        import unittest
        from .tests import test_core

        suite = unittest.defaultTestLoader.loadTestsFromTestCase(test_core._Tests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    err = validate_args(ns)
    if err:
        print(f"Invalid input: {err}", file=sys.stderr)
        return 2

    t0 = time.time()
    lines: List[str]
    if ns.file:
        lines = read_all_lines_from_files(ns.file)
    else:
        lines = read_all_lines_from_stdin()

    if ns.verbose:
        print(f"[triage] read {len(lines)} lines", file=sys.stderr)

    chunks = [lines[i : i + ns.chunk_size] for i in range(0, len(lines), ns.chunk_size)]
    parsed_chunks: List[List[tuple[int, LogEvent]]] = [[] for _ in range(len(chunks))]

    with ThreadPoolExecutor(max_workers=ns.threads) as ex:
        futures = []
        line_no = 1
        for i, ch in enumerate(chunks):
            futures.append((i, ex.submit(parse_chunk, ch, line_no)))
            line_no += len(ch)
        for i, fut in futures:
            parsed_chunks[i] = fut.result()

    clusters_map = build_clusters(parsed_chunks, max_samples=ns.max_samples)
    top_clusters = select_top_clusters(
        clusters=clusters_map.values(),
        top_n=ns.top,
        min_count=ns.min_count,
        min_severity=issue_min_severity(ns.issue_level),
    )
    include_samples = not ns.no_samples and ns.max_samples > 0

    if ns.output == "json":
        payload = clusters_to_json(top_clusters, include_samples=include_samples)
        print(json.dumps(payload, indent=2, sort_keys=False))
    else:
        print(format_text_report(top_clusters, show_samples=include_samples))

    if ns.verbose:
        dt = time.time() - t0
        print(
            f"[triage] clusters_total={len(clusters_map)} shown={len(top_clusters)} time_sec={dt:.3f}",
            file=sys.stderr,
        )

    return 1 if top_clusters else 0
