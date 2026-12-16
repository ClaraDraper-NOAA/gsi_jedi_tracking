#! /usr/bin/env bash
#
# Pack an experiment set's saved statistics and settings into one file, to make the page on
# another machine (see PAGE.md). The statistics are summaries, not observations.
#
# Usage:  pack_stats.sh TRACK_DIR [OUTPUT.tar.gz]
#         (default output: ./<set name>_stats_<date>.tar.gz)
# The archive unpacks to one directory, <set name>/, holding settings.yaml and stats/.

set -eu

if (( $# < 1 || $# > 2 )); then
    echo "Usage: $0 TRACK_DIR [OUTPUT.tar.gz]"
    exit 1
fi
track=$(readlink -f "$1")
if [[ ! -f "${track}/settings.yaml" || ! -d "${track}/stats" ]]; then
    echo "${track} has no settings.yaml and stats/"
    exit 1
fi
name=$(basename "$(dirname "${track}")")
out=${2:-${PWD}/${name}_stats_$(date -u +%Y%m%d).tar.gz}

tmp=$(mktemp -d)
trap 'rm -rf "${tmp}"' EXIT
mkdir "${tmp}/${name}"
cp "${track}/settings.yaml" "${tmp}/${name}/"
cp -r "${track}/stats" "${tmp}/${name}/"
tar -C "${tmp}" -czf "${out}" "${name}"
echo "${out} ($(du -h "${out}" | cut -f1))"
