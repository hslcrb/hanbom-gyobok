#!/usr/bin/env bash
# Publish only the compiled site. Leave the main checkout and its index intact.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
npm run build -- --base=./
rm -f dist/.assetsignore dist/_redirects
touch dist/.nojekyll
remote=$(git ls-remote --heads origin refs/heads/gh-pages)
parents=()
if [[ -n "$remote" ]]; then
  git fetch origin refs/heads/gh-pages
  parents=(-p "$(git rev-parse FETCH_HEAD)")
fi
stage=$(mktemp -d)
trap 'rm -f "$stage/index"; rmdir "$stage"' EXIT
export GIT_INDEX_FILE="$stage/index"
git --work-tree="$PWD/dist" add --force --all -- .
tree=$(git write-tree)
git ls-tree --name-only "$tree"
git cat-file -e "$tree:index.html"
commit=$(git commit-tree "$tree" "${parents[@]}" -m "Publish Hanbom site from $(git rev-parse --short HEAD)")
git -c http.postBuffer=134217728 push origin "$commit:refs/heads/gh-pages"
