#!/bin/bash
cd /Users/khusdeepsingh/Downloads/Resumes/Siemens/LogTriage

echo "========================================================================"
echo "RUNNING UNIT TESTS"
echo "========================================================================"
python3 logtriage.py --run-tests

echo ""
echo "========================================================================"
echo "RUNNING TEXT OUTPUT TEST (min-count=2)"
echo "========================================================================"
python3 logtriage.py --file test_sample.log --min-count 2 --output text

echo ""
echo "========================================================================"
echo "RUNNING JSON OUTPUT TEST (min-count=1, top=5)"
echo "========================================================================"
python3 logtriage.py --file test_sample.log --min-count 1 --top 5 --output json

echo ""
echo "========================================================================"
echo "DONE"
echo "========================================================================"
