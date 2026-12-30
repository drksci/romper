#!/bin/sh
# Commit and push knowledge/ from a workflow, if anything in it changed.
set -eu
git add knowledge
if git diff --cached --quiet; then exit 0; fi
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git commit -m "$1"
git pull --rebase origin main # someone may have merged while this ran
git push
