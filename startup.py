#!/usr/bin/env python
"""
Safe startup: run db upgrade (adds new columns), then start gunicorn.
If migration fails, still start the app — db.create_all() in __init__.py is the safety net.
"""
import subprocess
import sys
import os

# Run flask db upgrade — ignore errors (e.g. already up to date, or fresh DB)
result = subprocess.run(
    ['python', '-m', 'flask', 'db', 'upgrade'],
    env={**os.environ},
    capture_output=True,
    text=True
)
print(result.stdout)
if result.returncode != 0:
    print(f"[startup] db upgrade warning: {result.stderr}", file=sys.stderr)
    # Try to stamp so future upgrades work
    subprocess.run(
        ['python', '-m', 'flask', 'db', 'stamp', 'head'],
        env={**os.environ},
        capture_output=True
    )

# Start gunicorn
os.execvp('gunicorn', ['gunicorn', 'run:app', '--workers=2', '--bind=0.0.0.0:10000'])
