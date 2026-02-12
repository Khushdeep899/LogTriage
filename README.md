# LogTriage

Parallel log triage and root-cause clustering tool. Quickly identify patterns in large log files by normalizing messages, clustering similar events, and ranking them by severity and frequency.

## Features

- **Parallel Parsing**: Fast processing of large log files using configurable thread pool
- **Intelligent Normalization**: Masks UUIDs, IP addresses, hex values, numbers, and paths to reveal patterns
- **Smart Clustering**: Groups events by component and normalized message signature
- **Severity Ranking**: Sorts clusters by log level and occurrence count
- **Multiple Output Formats**: Text reports or JSON for integration with other tools
- **Deterministic Output**: Consistent results for reproducible CI/CD pipelines
- **Exit Codes for CI**: Returns 0 (no issues), 1 (issues found), or 2 (invalid input)
- **Built-in Tests**: Run `--run-tests` to validate functionality

## Installation

No external dependencies required. Requires Python 3.7+.

```bash
# Clone or download the script
python3 logtriage.py --help
```

## Usage

### Basic Examples

**Analyze a single log file:**
```bash
python3 logtriage.py --file app.log
```

**Analyze multiple files:**
```bash
python3 logtriage.py --file app.log --file error.log
```

**Pipe stdin:**
```bash
cat app.log | python3 logtriage.py
tail -f app.log | python3 logtriage.py --output json
```

**Show top 20 issues with at least 5 occurrences:**
```bash
python3 logtriage.py --file app.log --top 20 --min-count 5
```

**Only report ERRORs (ignore warnings):**
```bash
python3 logtriage.py --file app.log --issue-level error
```

**JSON output for automation:**
```bash
python3 logtriage.py --file app.log --output json | jq .
```

**Parallel parsing with 8 threads:**
```bash
python3 logtriage.py --file huge.log --threads 8 --chunk-size 10000
```

## Command-Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--file, -f` | stdin | Log file path (repeatable for multiple files) |
| `--threads` | CPU count | Number of parsing threads for parallel processing |
| `--chunk-size` | 5000 | Lines per chunk for parallel parsing |
| `--top` | 10 | Maximum clusters to display in report |
| `--min-count` | 3 | Only show clusters with at least this many occurrences |
| `--issue-level` | warn | What counts as an issue: `any`, `warn`, or `error` |
| `--output` | text | Output format: `text` or `json` |
| `--no-samples` | — | Omit raw message samples from output |
| `--max-samples` | 3 | Number of raw samples stored per cluster |
| `--seed` | 0 | Deterministic seed (reserved for future use) |
| `--verbose` | — | Print timing and debug info to stderr |
| `--run-tests` | — | Run built-in unit tests and exit |

## Normalization Rules

The tool normalizes log messages to group similar issues together:

- **UUIDs**: `550e8400-e29b-41d4-a716-446655440000` → `<UUID>`
- **IPv4 addresses**: `192.168.1.1` → `<IP>`
- **Hex values**: `0xDEADBEEF`, `abc123def456` → `<HEX>` / `<HEXSTR>`
- **Quoted strings**: `"user"`, `'password'` → `<STR>`
- **File paths**: `/var/log/app.log`, `C:\Users\log.txt` → `<PATH>`
- **Numbers**: `42`, `-3.14`, `0xF` → `<NUM>`
- **Whitespace**: Multiple spaces collapsed to single space

This normalization reveals root causes that would otherwise be masked by varying data.

## Log Format Support

The tool uses best-effort parsing and supports common log formats:

```
2026-01-25 12:34:56.789 INFO auth: login ok for user bob
[WARN] payments - timeout contacting gateway at 10.0.0.1
ERROR core: Null pointer exception in module x
```

If a line doesn't match the pattern, it's still processed as a message-only event.

## Output Examples

### Text Report

```
Log Triage Report
========================================================================
[1] auth  |  count=245  |  top_level=ERROR
     signature: failed login for user <STR> from <IP>
     window: 2026-01-25T12:34:56  ->  2026-01-25T15:22:10
     levels: ERROR=245
     samples:
       - failed login for user bob from 192.168.1.5
       - failed login for user alice from 10.0.0.2
       - failed login for user charlie from 172.16.0.1
------------------------------------------------------------------------
[2] payments  |  count=89  |  top_level=WARN
     signature: timeout contacting gateway
     window: 2026-01-25T10:01:02  ->  2026-01-25T14:55:33
     levels: WARN=89
     samples:
       - timeout contacting gateway at 10.0.0.1
       - timeout contacting gateway at 10.0.0.2
------------------------------------------------------------------------
```

### JSON Output

```json
{
  "generated_at": "2026-01-25T16:30:45Z",
  "clusters": [
    {
      "component": "auth",
      "signature": "failed login for user <STR> from <IP>",
      "count": 245,
      "levels": { "ERROR": 245 },
      "top_level": "ERROR",
      "first_ts": "2026-01-25T12:34:56",
      "last_ts": "2026-01-25T15:22:10",
      "samples": [
        "failed login for user bob from 192.168.1.5",
        "failed login for user alice from 10.0.0.2"
      ]
    }
  ]
}
```

## Exit Codes

- **0**: Success - No issues matched the filters
- **1**: Issues found - One or more clusters matched the criteria
- **2**: Invalid input - Bad arguments or missing files

Useful for CI/CD pipelines:
```bash
python3 logtriage.py --file app.log --issue-level error
if [ $? -eq 1 ]; then
  echo "Critical errors detected!"
  exit 1
fi
```

## Testing

Run the built-in unit tests:

```bash
python3 logtriage.py --run-tests
```

Tests verify:
- Message normalization (UUIDs, IPs, numbers)
- Log line parsing
- Cluster aggregation
- Severity filtering

## Performance Tips

- **Increase threads** for large files on multi-core systems: `--threads 16`
- **Adjust chunk size** based on available memory: `--chunk-size 10000`
- **Reduce samples** for faster processing: `--max-samples 1`
- **Filter early** with `--min-count` to reduce output size

## Use Cases

- **Debugging**: Quickly identify repeat errors in application logs
- **Incident Response**: Triage large volumes of logs during outages
- **Capacity Planning**: Spot trends and anomalies
- **CI/CD Integration**: Fail builds if error thresholds are exceeded
- **Log Analysis**: Process logs from multiple servers in parallel

## Design Philosophy

LogTriage is intentionally "slim" in scope:
- No fuzzy cluster merging (keeps logic transparent)
- No heavy stacktrace heuristics (works with any log format)
- Deterministic output (suitable for reproducible systems)
- Readable, interview-friendly code

## License

This tool is provided as-is for demonstration purposes.