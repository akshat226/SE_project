"""Run maintained isolated tests from the project root."""
import subprocess
import sys
from pathlib import Path

def main():
    root = Path(__file__).resolve().parents[1]
    return subprocess.call([sys.executable, '-m', 'pytest', *['tests/test_emails.py'], '-q'], cwd=root)

if __name__ == '__main__':
    raise SystemExit(main())
