#!/usr/bin/env bash
# One-command publisher for the CAGEO open-source code repository.
# Usage (from a terminal in this folder):
#   bash publish_to_github.sh https://github.com/YOUR_USERNAME/REPOSITORY_NAME.git
#
# What it does:
#   1. Initializes this folder as a git repository (if not already).
#   2. Stages all individual source files (no archives).
#   3. Creates the initial commit.
#   4. Connects to your public remote and pushes the main branch.
#
# Before running: create an EMPTY public repository on GitHub/Bitbucket first
# (do NOT initialize it with a README/license, since this folder already has them).

set -euo pipefail

REPO_URL="${1:-}"
if [ -z "$REPO_URL" ]; then
  echo "ERROR: pass your public repository URL as the first argument."
  echo "Example: bash publish_to_github.sh https://github.com/fangxx/lithology-mswoa.git"
  exit 1
fi

cd "$(dirname "$0")"

# Safety: never publish if a compressed archive is present (journal forbids it).
if find . -maxdepth 2 \( -name '*.zip' -o -name '*.rar' -o -name '*.7z' \) | grep -q .; then
  echo "ERROR: compressed archive found. Remove it before publishing."
  exit 1
fi

if [ ! -d .git ]; then
  git init -b main
fi

git add -A
git commit -m "Initial release: MSWOA-optimized stacking ensemble for lithology prediction" || echo "Nothing new to commit."
git branch -M main

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REPO_URL"
else
  git remote add origin "$REPO_URL"
fi

git push -u origin main
echo "Published. Verify anonymous access by opening the URL while logged out."
