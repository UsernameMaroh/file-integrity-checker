scanning or attacking systems you don't own or have written permission to test is illegal, and this tool only monitors your own test folder

# File Integrity Checker

A Python tool that creates a SHA-256 baseline snapshot of a folder, detects added, modified, or deleted files, and continuously monitors for changes with logging and ignore rules.

## Usage

### Create a baseline snapshot
```bash
python hasher.py baseline

Check file integrity
python hasher.py check

Watch continously
python hasher.py watch

Run automated checks
python -m pytest
