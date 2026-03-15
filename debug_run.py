#!/usr/bin/env python3
"""Debug version of logtriage pipeline"""

import sys
sys.path.insert(0, '/Users/khusdeepsingh/Downloads/Resumes/Siemens/LogTriage')

import importlib.util
spec = importlib.util.spec_from_file_location("logtriage_module", 
    "/Users/khusdeepsingh/Downloads/Resumes/Siemens/LogTriage/logtriage.py")
lm = importlib.util.module_from_spec(spec)

# Monkey-patch to avoid if __name__ == "__main__"
with open("/Users/khusdeepsingh/Downloads/Resumes/Siemens/LogTriage/logtriage.py") as f:
    code_str = f.read()

# Execute the module
exec(compile(code_str, "logtriage.py", "exec"), lm.__dict__)

# Now call run() directly
print("=" * 80)
print("CALLING: logtriage run(['--file', 'test_sample.log', '--issue-level', 'any', '--min-count', '1', '--output', 'text', '--verbose'])")
print("=" * 80)

import os
os.chdir('/Users/khusdeepsingh/Downloads/Resumes/Siemens/LogTriage')

# Simulate command-line call
exit_code = lm.run(['--file', 'test_sample.log', '--issue-level', 'any', '--min-count', '1', '--output', 'text', '--verbose'])
print(f"\nReturned exit code: {exit_code}")
