#!/usr/bin/env bash
# Builds everything into dist/ from the files in this repository:
#   dist/Sphero Console.app             the Mac app (a small launcher + the web app)
#   dist/Sphero-Console-mac-<v>.zip     the Mac app, zipped (for a GitHub release)
#   dist/sphero-console-web-<v>.zip     the plain web app, for any computer
#   dist/sphero-mini-kit.skill          the Claude skill: instructions + both apps
# Works on macOS and Linux. Needs: bash, zip.
set -euo pipefail
cd "$(dirname "$0")/.."
source VERSION

WEB_FILES=(index.html manifest.webmanifest sw.js icon-192.png icon-512.png icon-maskable-512.png apple-touch-icon.png)

# The offline copy only refreshes when the service worker's cache name changes.
if ! grep -q "sphero-console-v$BUILD'" sw.js; then
  echo "sw.js's cache name doesn't match build $BUILD in VERSION. Run scripts/bump-version.sh first." >&2
  exit 1
fi

rm -rf dist && mkdir -p dist

echo "Mac app $VERSION (build $BUILD)…"
APP="dist/Sphero Console.app"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources/web"
sed -e "s/@VERSION@/$VERSION/" -e "s/@BUILD@/$BUILD/" mac/Info.plist.template > "$APP/Contents/Info.plist"
cp mac/SpheroConsole "$APP/Contents/MacOS/SpheroConsole"
chmod 755 "$APP/Contents/MacOS/SpheroConsole"          # without this, macOS says the app "can't be opened"
cp mac/AppIcon.icns "$APP/Contents/Resources/AppIcon.icns"
cp "${WEB_FILES[@]}" "$APP/Contents/Resources/web/"
(cd dist && zip -qry -X "Sphero-Console-mac-$VERSION.zip" "Sphero Console.app")

echo "Web app zip…"
mkdir -p dist/.web && cp "${WEB_FILES[@]}" dist/.web/
(cd dist/.web && zip -qr -X "../sphero-console-web-$VERSION.zip" .)
rm -rf dist/.web

echo "Claude skill…"
K=dist/.skill/sphero-mini-kit
mkdir -p "$K/app/web"
cp skill/SKILL.md skill/README.md "$K/"
cp "${WEB_FILES[@]}" "$K/app/web/"
cp -R "$APP" "$K/app/"
(cd dist/.skill && zip -qry -X ../sphero-mini-kit.skill sphero-mini-kit)
rm -rf dist/.skill

echo "Done:"
ls -l dist
