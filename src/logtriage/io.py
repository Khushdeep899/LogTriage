from typing import List


def read_all_lines_from_files(files: List[str]) -> List[str]:
    lines: List[str] = []
    for path in files:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines.extend(f.readlines())
    return lines


def read_all_lines_from_stdin() -> List[str]:
    import sys
    return sys.stdin.read().splitlines(True)
