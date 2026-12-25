#!/bin/bash
# tools/publish.sh "message" : production build into its own folder, pushed to the gh-pages branch (this script owns that branch)
set -e; cd "$(dirname "$0")/.."; OUT=${OUT:-/tmp/hollow-pages}; mkdir -p "$OUT"
node tools/build.mjs; find "$OUT" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +; cp -r dist/. "$OUT"/; cp -r site/. "$OUT"/; touch "$OUT/.nojekyll"; cp CREDITS.md "$OUT"/; node tools/build.mjs --dev
cd "$OUT"; [ -d .git ] || { git init -q -b gh-pages; git remote add origin "$(git -C "$OLDPWD" remote get-url origin)"; }
git config user.name mchoi95; git config user.email mchoi95@users.noreply.github.com; git add -A
if git rev-parse -q --verify HEAD >/dev/null; then git commit -q --amend -m "$1"; else git commit -qm "$1"; fi
git push -f origin gh-pages 2>&1 | tail -2; du -sh --exclude=.git . 
