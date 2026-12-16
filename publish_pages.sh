#! /usr/bin/env bash
#
# Publish an experiment set's page (TRACK_DIR/index.html) to GitHub Pages: the gh-pages branch of
# this repository, served at https://claradraper-noaa.github.io/gsi_jedi_tracking/<set name>/.
# Runs from the crontab after track.py (see PAGE.md); pushes only when the page has changed.
# The page holds summary statistics only (counts, costs, RMS), which may be public; never
# publish observations or diag files.
#
# Usage:  publish_pages.sh TRACK_DIR
# Needs:  git push access to the repository without a prompt (Ursa: credential.helper store).
#         The gh-pages clone is kept next to this repository, in gsi_jedi_tracking_pages/.

set -eu

if (( $# != 1 )); then
    echo "Usage: $0 TRACK_DIR"
    exit 1
fi
track=$(readlink -f "$1")
page="${track}/index.html"
if [[ ! -f "${page}" ]]; then
    echo "$(date -u +%FT%TZ) publish_pages: no ${page}"
    exit 1
fi
name=$(basename "$(dirname "${track}")")
here=$(dirname "$(readlink -f "$0")")
pages="${here}_pages"
remote=$(git -C "${here}" remote get-url origin)
export GIT_TERMINAL_PROMPT=0

if [[ ! -d "${pages}/.git" ]]; then
    git clone -q --branch gh-pages --single-branch "${remote}" "${pages}"
fi
cd "${pages}"
git fetch -q origin gh-pages
git reset -q --hard origin/gh-pages

mkdir -p "${name}"
# The page says when it was made; ignore that line when deciding whether it changed
if [[ -f "${name}/index.html" ]] && \
   diff -q <(sed 's/"made":"[^"]*"//' "${page}") <(sed 's/"made":"[^"]*"//' "${name}/index.html") > /dev/null; then
    exit 0
fi
cp "${page}" "${name}/index.html"
chmod 644 "${name}/index.html"

# Front page listing every set
{
    echo '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>GSI and JEDI comparisons</title></head><body>'
    echo '<h1>GSI and JEDI comparison experiments</h1><ul>'
    for d in */; do
        d=${d%/}
        [[ -f "${d}/index.html" ]] && echo "<li><a href=\"${d}/\">${d}</a></li>"
    done
    echo '</ul></body></html>'
} > index.html
touch .nojekyll

git add -A
git -c user.name="$(git -C "${here}" config user.name)" -c user.email="$(git -C "${here}" config user.email)" \
    commit -q -m "Update ${name} page"
git push -q origin gh-pages
echo "$(date -u +%FT%TZ) publish_pages: published ${name}"
