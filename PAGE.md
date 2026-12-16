# Making the comparison page

The page (`index.html`) is built from the saved statistics: one small JSON file per experiment and
cycle in `track/stats/`. `track.py` writes them on Ursa, every 30 minutes from the crontab. Building the
page needs only those files, `settings.yaml`, and this repository. `index.html` is a single
self-contained file that opens in any browser, with no server and no internet connection needed.

The statistics are summaries (counts, costs, RMS), not observations, so they can leave Ursa. The
observations, diag files and IODA files must not.

## 0. Automatically, on GitHub Pages

If `settings.yaml` has `pages: true`, the crontab line from `track.py SETTINGS --cron` runs
`publish_pages.sh` after each `track.py` run. It copies `index.html` to the `gh-pages` branch of
this repository, but only when the page has changed. The page is then at

    https://claradraper-noaa.github.io/gsi_jedi_tracking/<set name>/

(conv_C192_202609: https://claradraper-noaa.github.io/gsi_jedi_tracking/conv_C192_202609/), and the
front page https://claradraper-noaa.github.io/gsi_jedi_tracking/ lists every set. GitHub takes about a
minute to show a new version. The gh-pages clone is kept in `../gsi_jedi_tracking_pages`; don't edit it
by hand. Pushing uses the git credentials stored on Ursa (`credential.helper store`). If they expire,
`track.log` shows the push failing; `index.html` on Ursa keeps updating. To fix it, log in again
(`gh auth login`, HTTPS) and check that `git push` works without a prompt.

To stop publishing a set, take `pages: true` out of its settings and remove the
`; .../publish_pages.sh ...` part of its crontab line. To take a set off the site, delete its folder
from the gh-pages branch, commit and push.

## 1. On Ursa, without Claude

```
P=/scratch4/BMC/gsienkf/Clara.Draper/gerrit-hera/gsi_jedi_tracking
T=/scratch4/BMC/gsienkf/Clara.Draper/conv_C192_202609/track

python3 $P/make_page.py $T/settings.yaml --day   # last day with statistics for every experiment
python3 $P/make_page.py $T/settings.yaml         # writes $T/index.html
python3 $P/check_run.py $T/stats                 # serious GSI/JEDI differences at the last cycle (--all: every cycle)
```

Then copy `$T/index.html` to your own machine (e.g. `scp ursa:$T/index.html .`) and open it in a
browser.

`track.py $T/settings.yaml --page` does the same thing as `make_page.py`, but it also needs netCDF4
and numpy. Use `make_page.py`.

## 2. On another machine, with or without Claude

On Ursa, pack the statistics into one file of about 1 MB:

```
$P/pack_stats.sh $T                  # writes ./conv_C192_202609_stats_<date>.tar.gz
```

On the other machine, you need Python 3 with PyYAML (`pip install pyyaml`):

```
git clone https://github.com/ClaraDraper-NOAA/gsi_jedi_tracking.git
tar -xzf conv_C192_202609_stats_<date>.tar.gz
python3 gsi_jedi_tracking/make_page.py conv_C192_202609/settings.yaml --dir conv_C192_202609
# -> conv_C192_202609/index.html
python3 gsi_jedi_tracking/check_run.py conv_C192_202609/stats
```

Don't change `output` in `settings.yaml`; `--dir` overrides it. To show more or fewer cycles, change
`first_cycle` and `last_cycle` in the unpacked `settings.yaml`. Cycles with no statistics are left
blank.

### Prompt to give Claude on the other machine

Copy the tar file there first. Then paste this, with the paths filled in:

> I have saved statistics from my GSI/JEDI comparison experiments in `<path>/conv_C192_202609_stats_<date>.tar.gz`
> (a settings.yaml plus stats/ with one JSON file per experiment and cycle; summary statistics only).
> Clone https://github.com/ClaraDraper-NOAA/gsi_jedi_tracking (or use my copy at `<path>`) and read
> PAGE.md, section 2. Unpack the archive in a new directory and build the page with
> `make_page.py SETTINGS --dir DIR`. Don't edit page.html or make_page.py. Then run
> `check_run.py DIR/stats --all` and summarise any SERIOUS or WARN lines and the JEDI-vs-GSI O-F
> drift. Check them against LEDGER.md and KNOWN_DIFFERENCES.md, so known differences aren't reported
> as new. Then publish DIR/index.html privately as an artifact. If I already have the artifact
> "Conventional obs 3DVar-FGAT, C192, Sep 2026" (slug 60140ac0-622a-4dd0-892d-1f20ff747f4a),
> republish to it instead of making a new one. Give me the link.

Claude there can publish the page only if it has the claude.ai artifacts tools. If it doesn't, open
`index.html` yourself.

## What is on the page

- The objective function, counts and O-F / O-A by variable and observation type for each experiment.
- The fit by level.
- JEDI-vs-GSI increment and analysis differences.

Land 2 m T and q (types 181/187) are left out of O-A (ledger D-30). The page's own Notes section
explains the rest.
