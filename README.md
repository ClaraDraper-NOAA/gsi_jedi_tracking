# Tracking GSI and JEDI experiments

Sets up GSI and JEDI conventional obs 3DVar-FGAT experiments in global-workflow, and makes a web page
comparing them: the objective function, number of observations, drift between GSI and JEDI (the
difference between their analyses), fit to the observations (O-F and O-A), O-F against GSI's on only the observations that both
assimilated (matched report by report), and increments.

| File | What it does |
|---|---|
| `setup_experiments.py` | Creates the experiments and their tracking settings |
| `track.py` | Saves statistics for new cycles, and updates the web page (`index.html`) |
| `page.html` | Template for the web page |
| `make_page.py` | Makes the web page from saved statistics only (Python 3 + PyYAML; see `PAGE.md`) |
| `publish_pages.sh` | Publishes a set's page to GitHub Pages from the crontab (`pages: true`; `PAGE.md`) |
| `pack_stats.sh` | Packs the statistics to make the page on another machine (`PAGE.md`) |
| `check_run.py` | Flags serious GSI/JEDI differences per cycle |
| `example_settings.yaml` | Example of the tracking settings, for experiments set up by hand |
| `LEDGER.md` | Findings, decisions, experiments and to-dos, in order (append only) |
| `KNOWN_DIFFERENCES.md` | Known differences between GSI and JEDI: check before investigating a mismatch |
| `skill/SKILL.md` | Instructions for Claude Code (linked from `~/.claude/skills/track-experiments`) |

## Use

With Claude Code, in any session: "run the GSI and JEDI experiments with tracking".

By hand:

```bash
./setup_experiments.py NAME --gw /path/to/global-workflow --dir /path/for/experiments --crontab
```

`--case C192` uses the case files `C192_conv_3dfgat_{gsi,jedi}.yaml` (default: C384). If the case
files read their initial conditions and IODA files from `ICS_ROOT` and `IODA_ROOT` (made by the
clone's `make_ics.sh` and `make_ioda.sh`), export those first; otherwise they default to `DIR/NAME/ICSDIR`
and `DIR/NAME/OBSFORGE`.

This creates two experiments in `DIR/NAME`. `NAME_gsi` cycles GSI, and also runs JEDI from the same
backgrounds ("JEDI from GSI"). `NAME_jedi` cycles JEDI. `--crontab` starts them, and runs `track.py`
every 30 minutes. Without it, the crontab lines are printed instead. Open `DIR/NAME/track/index.html`
in a browser to see the page. [PAGE.md](PAGE.md) explains how to rebuild it on Ursa or elsewhere.

The crontab entry for `track.py` has to run during the experiments, as the workflow deletes most of the
files it uses after 24 hours of cycling. Once it has saved all of the statistics for the last cycle, it
removes its own line from the crontab (keeping a copy in `track/crontab.before_removal`). The
`rocotorun` lines for the experiments stay: remove them when the experiments finish.

## Requirements

- Python with netCDF4, numpy and PyYAML (`track.py` runs with the Python that set up the crontab).
- A global-workflow clone with the conventional obs 3DVar-FGAT experiments, built and linked. These
  settings have to be in it:
  - `DO_JEDI_COMPARE`, to run JEDI from GSI (or use `--no-jedi-from-gsi`)
  - `DIAG_ANL_LOOP` in `config.analdiag`, for GSI's O-A
  - `FGAT_FINAL_EVAL` in `config.atmanl`, for JEDI's O-A
- IODA files for all of the cycles. These are currently only for 00Z 2 April to 18Z 5 April 2023.

The statistics come from restricted (rstprod) observations, so the output directories are only readable
by the rstprod group.
