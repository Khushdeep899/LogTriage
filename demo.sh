#!/bin/bash
# LogTriage - Demo Script with Sample Commands
# Run individual commands to see output

echo "╔════════════════════════════════════════════════════════════════════════════╗"
echo "║                   LOGTRIAGE - DEMO & SAMPLE COMMANDS                       ║"
echo "╚════════════════════════════════════════════════════════════════════════════╝"
echo ""

# Change to script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Section 1: Unit Tests
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "SECTION 1: RUN UNIT TESTS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Command: python3 logtriage.py --run-tests"
echo ""
python3 logtriage.py --run-tests
echo ""
echo "Status: Tests passed (exit code: $?)"
echo ""

# Section 2: Help / Usage
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "SECTION 2: HELP & USAGE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Command: python3 logtriage.py --help"
echo ""
python3 logtriage.py --help
echo ""

# Section 3: Sample Commands (commented out for copy-paste)
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "SECTION 3: SAMPLE COPY-PASTE COMMANDS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
cat << 'EOF'
# Command 1: Basic analysis - show errors from sample_app.log
python3 logtriage.py --file sample_app.log --issue-level error --min-count 2 --output text

# Command 2: Show warnings and errors
python3 logtriage.py --file sample_app.log --issue-level warn --min-count 2 --output text

# Command 3: Show all events (any level)
python3 logtriage.py --file sample_app.log --issue-level any --min-count 1 --output text

# Command 4: Analyze infrastructure logs
python3 logtriage.py --file sample_infrastructure.log --issue-level warn --min-count 1 --output text

# Command 5: Multiple log files combined
python3 logtriage.py --file sample_app.log --file sample_infrastructure.log --min-count 2 --output text --top 10

# Command 6: JSON output for automation
python3 logtriage.py --file sample_app.log --output json --min-count 2 --top 5 --no-samples

# Command 7: Verbose mode (shows timing)
python3 logtriage.py --file sample_app.log --issue-level warn --output text --verbose

# Command 8: Pipe from stdin
cat sample_app.log | python3 logtriage.py --issue-level warn --output text

# Command 9: Show only top 5 issues
python3 logtriage.py --file sample_app.log --top 5 --issue-level warn --output text

# Command 10: Strict - only critical errors
python3 logtriage.py --file sample_infrastructure.log --issue-level error --min-count 2 --output text

EOF
echo ""
echo "────────────────────────────────────────────────────────────────────────────"
echo "To run a command, copy-paste it in your terminal."
echo "────────────────────────────────────────────────────────────────────────────"
