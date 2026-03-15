import re

LOG_LINE_RE = re.compile(
    r"""
    ^\s*
    (?:(?P<ts>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?)\s+)?
    (?:(?:\[(?P<lvl1>[A-Z]+)\])|(?P<lvl2>[A-Z]+))?\s*
    (?:(?P<comp>[A-Za-z0-9_.-]{2,})\s*(?::|-)\s*)?
    (?P<msg>.*?)
    \s*$
    """,
    re.VERBOSE,
)

NORMALIZE_RULES = [
    (re.compile(r"\b[0-9a-fA-F]{8}\b-[0-9a-fA-F]{4}\b-[0-9a-fA-F]{4}\b-[0-9a-fA-F]{4}\b-[0-9a-fA-F]{12}\b"), "<UUID>"),
    (re.compile(r"\b0x[0-9a-fA-F]+\b"), "<HEX>"),
    (re.compile(r"\b[0-9a-fA-F]{16,}\b"), "<HEXSTR>"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "<IP>"),
    (re.compile(r"(['\"])(?:(?=(\\?))\\2.)*?\1"), "<STR>"),
    (re.compile(r"\b/[^\s]+"), "<PATH>"),
    (re.compile(r"\b[A-Za-z]:\\[^\s]+"), "<PATH>"),
    (re.compile(r"(?<![A-Za-z])[-+]?\d+(?:\.\d+)?(?![A-Za-z])"), "<NUM>"),
    (re.compile(r"\s+"), " "),
]
