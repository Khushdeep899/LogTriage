# LogTriage - Files, IO, and Sample Commands

## INPUT vs OUTPUT File Structure

### INPUT FILES (Log Files)

**Log files** are plain text files containing timestamped log events from your applications/systems.

**Supported Formats (Best-Effort Parsing):**

1. **Timestamp + Level + Component + Message**  (RECOMMENDED)
   ```
   2026-01-25 10:15:32.456 ERROR auth: failed login for user=alice from 192.168.1.10
   2026-01-25 10:15:45.123 WARN payments: timeout contacting gateway
   2026-01-25 10:16:02.789 INFO api: request completed successfully
   ```

2. **Level + Component + Message** (timestamp optional)
   ```
   ERROR auth: connection refused from 10.20.30.40
   WARN database: slow query detected
   INFO cache: eviction completed
   ```

3. **Message-Only** (fallback for unparseable lines)
   ```
   Unstructured log line that doesn't match pattern
   ```

**Key Points:**
- Timestamps are **optional** but recommended for window tracking
- Log levels: TRACE, DEBUG, INFO, NOTICE, WARN, WARNING, ERROR, ERR, CRITICAL, FATAL
- Component must be 2+ characters, separated by `:` or `-`
- IP addresses, UUIDs, numbers, and quoted strings are automatically masked during normalization

**Example Log Files in Your Project:**
- `sample_app.log` — Application logs (auth, payments, api, database, cache, queue services)
- `sample_infrastructure.log` — Infrastructure logs (deployment, ingress, monitoring, backup)
- `test_sample.log` — Original test data

---

### OUTPUT FILES / FORMATS

LogTriage produces output directly to stdout (no saved files). Choose format via `--output`:

#### 1. **TEXT REPORT** (`--output text`)

Human-readable report with:
- Cluster ranking by severity then count
- Component and signature
- Count aggregation
- Time window (first_ts → last_ts)
- Level distribution
- Sample raw messages (optional)

**Example Output:**
```
Log Triage Report
========================================================================
[1] auth  |  count=10  |  top_level=ERROR
     signature: failed login for user=<STR> from <IP> after <NUM> retries
     window: 2026-01-25T10:15:32  ->  2026-01-25T10:16:28
     levels: ERROR=10
     samples:
       - failed login for user=alice from 192.168.1.10 after 3 retries
       - failed login for user=bob from 10.20.30.40 after 3 retries
       - failed login for user=charlie from 172.16.0.50 after 3 retries
------------------------------------------------------------------------
[2] payments  |  count=3  |  top_level=ERROR
     signature: payment processing failed amount=<NUM> txn_id=<HEXSTR> user=<STR>
     window: 2026-01-25T10:19:10  ->  2026-01-25T10:19:25
     levels: ERROR=3
     samples:
       - payment processing failed amount=150.50 txn_id=abc123def456 user=henry
       - payment processing failed amount=75.25 txn_id=xyz789pqr123 user=iris
------------------------------------------------------------------------
```

#### 2. **JSON REPORT** (`--output json`)

Machine-readable structured output for CI/CD, dashboards, and automation.

**Structure:**
```json
{
  "generated_at": "2026-02-12T16:30:45Z",
  "clusters": [
    {
      "component": "auth",
      "signature": "failed login for user=<STR> from <IP> after <NUM> retries",
      "count": 10,
      "levels": { "ERROR": 10 },
      "top_level": "ERROR",
      "first_ts": "2026-01-25T10:15:32",
      "last_ts": "2026-01-25T10:16:28",
      "samples": [
        "failed login for user=alice from 192.168.1.10 after 3 retries",
        "failed login for user=bob from 10.20.30.40 after 3 retries"
      ]
    },
    ...
  ]
}
```

---

## SAMPLE COMMANDS & USE CASES

### **Basic Analysis - Single Log File**

**1. Analyze errors only (strict):**
```bash
python3 logtriage.py --file sample_app.log --issue-level error --min-count 2 --output text
```
Shows only ERROR+ events that occur at least 2 times.

**2. Analyze errors and warnings:**
```bash
python3 logtriage.py --file sample_app.log --issue-level warn --min-count 2 --output text
```
Shows WARN, ERROR, CRITICAL, FATAL (default behavior).

**3. Show all events (even INFO/DEBUG):**
```bash
python3 logtriage.py --file sample_app.log --issue-level any --min-count 1 --output text
```
Reveals all clusters regardless of severity.

---

### **Advanced Filtering**

**4. Top 5 critical issues from multiple files:**
```bash
python3 logtriage.py \
  --file sample_app.log \
  --file sample_infrastructure.log \
  --issue-level error \
  --min-count 3 \
  --top 5 \
  --output text
```
Combines two log files, shows top 5 ERROR clusters with count >= 3.

**5. Show all clusters with samples:**
```bash
python3 logtriage.py --file sample_app.log \
  --issue-level any \
  --min-count 1 \
  --max-samples 5 \
  --no-samples false \
  --output text
```
Keep 5 sample messages per cluster for manual inspection.

---

### **CI/CD Integration**

**6. JSON output for dashboards/automation:**
```bash
python3 logtriage.py --file sample_app.log \
  --min-count 2 \
  --output json \
  --top 20 \
  --no-samples \
  | jq '.clusters | map(select(.count > 5)) | length'
```
Get JSON, pipe to jq to count high-frequency issues.

**7. Fail build if critical errors detected:**
```bash
python3 logtriage.py --file app.log --issue-level error --min-count 2
if [ $? -eq 1 ]; then
  echo "ALERT: Critical errors found in logs"
  exit 1
fi
```
Exit code 1 indicates issues found (exit 0 = no issues).

---

### **Performance Tuning**

**8. Parallel parsing on large logs:**
```bash
python3 logtriage.py --file huge_app.log \
  --threads 8 \
  --chunk-size 10000 \
  --min-count 5 \
  --output text \
  --verbose
```
- `--threads 8`: Use 8 CPU threads
- `--chunk-size 10000`: Parse 10K lines per chunk
- `--verbose`: Show timing stats in stderr

**9. Run built-in tests:**
```bash
python3 logtriage.py --run-tests
```
Validates parsing, normalization, clustering logic (exit 0 = all pass).

---

## FILE ARCHITECTURE DIAGRAM

```
INPUT:                          PROCESSING:                   OUTPUT:
┌─────────────────┐           ┌─────────────────┐           ┌────────────────┐
│  sample_app     │           │  Parallel Parse │           │  Text Report   │
│  .log           │──────────→│  & Normalize    │──────────→│  (human-read)  │
│  (44 lines)     │           │                 │           │                │
└─────────────────┘           └─────────────────┘           └────────────────┘
                               │                             
┌─────────────────┐           │ Cluster by:                 ┌────────────────┐
│  sample_infra   │           │ (component,                 │  JSON Report   │
│  .log           │──────────→│  normalized_msg)            │  (machine-read)│
│  (30 lines)     │           │                 │──────────→│                │
└─────────────────┘           └─────────────────┘           └────────────────┘
                               │                             
┌─────────────────┐           │ Rank by:                    (To stdout/pipe)
│  stdin (pipe)   │           │ (severity,                  
│                 │──────────→│  count)                     
│  cat app.log |  │           │                 
│  python3...     │           │ Filter by:                  
└─────────────────┘           │ --min-count                 
                               │ --issue-level              
                               │ --top N                    
                               └─────────────────┘          
```

---

## Normalization Example

**Before:**
```
2026-01-25 10:19:10 ERROR payments: payment failed amount=150.50 txn_id=abc123def456def789 user=alice ip=192.168.1.5
2026-01-25 10:19:25 ERROR payments: payment failed amount=75.25 txn_id=xyz789pqr123pqr456 user=bob ip=10.20.30.40
```

**After Normalization:**
```
Same Cluster: payments | "payment failed amount=<NUM> txn_id=<HEXSTR> user=<STR> ip=<IP>"
Count: 2
Levels: ERROR=2
Samples: [original raw messages preserved]
```

---

## Exit Code Meanings

| Exit Code | Meaning | Use in Scripts |
|-----------|---------|---|
| `0` | Success, no issues found | ✓ Safe to proceed |
| `1` | Issues found (matched filters) | ! Alert triggered |
| `2` | Invalid input (bad args/files) | ✗ Bad parameters |

---

## Recommended Workflow for Interview

1. **Show unit tests passing:**
   ```bash
   python3 logtriage.py --run-tests
   ```

2. **Analyze application logs (text):**
   ```bash
   python3 logtriage.py --file sample_app.log --issue-level warn --min-count 2 --output text
   ```

3. **Analyze infrastructure logs (text):**
   ```bash
   python3 logtriage.py --file sample_infrastructure.log --issue-level error --output text --top 10
   ```

4. **Combine & export as JSON:**
   ```bash
   python3 logtriage.py --file sample_app.log --file sample_infrastructure.log --output json --top 15 | jq .
   ```

5. **Demonstrate parallel performance:**
   ```bash
   python3 logtriage.py --file sample_app.log --threads 4 --verbose --output text
   ```
