#!/usr/bin/env bash
# Starts a new version: sets VERSION, adds one to BUILD, and renames the service worker's
# cache so everyone's offline copy refreshes.   Usage: scripts/bump-version.sh 1.9
set -euo pipefail
cd "$(dirname "$0")/.."
source VERSION
NEW_VERSION="${1:?usage: scripts/bump-version.sh NEW_VERSION   (e.g. 1.9)}"
NEW_BUILD=$((BUILD + 1))
printf 'VERSION=%s\nBUILD=%s\n' "$NEW_VERSION" "$NEW_BUILD" > VERSION
sed -i.bak "s/sphero-console-v[0-9]*'/sphero-console-v$NEW_BUILD'/" sw.js && rm -f sw.js.bak
echo "Now version $NEW_VERSION, build $NEW_BUILD. Remember to add it to CHANGELOG.md."
