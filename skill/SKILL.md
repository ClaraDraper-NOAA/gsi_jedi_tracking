---
name: track-experiments
description: Set up, run, track or check the GSI and JEDI global-workflow experiments (GSI, JEDI from GSI, and JEDI), and update the web page that compares them. Use when the user wants to run these experiments, see how they are doing, or update the tracking page.
---

The code is in /scratch4/BMC/gsienkf/Clara.Draper/gerrit-hera/gsi_jedi_tracking (P below; see its
README.md). It is kept outside global-workflow on purpose. Run it with
/scratch4/BMC/gsienkf/Clara.Draper/pw/software/.miniconda3c/bin/python3.

Read P/LEDGER.md (the Open list first) and P/KNOWN_DIFFERENCES.md before starting. Record findings,
decisions, experiments and to-dos in the ledger as they happen (append only; keep its Open list current),
and check KNOWN_DIFFERENCES.md before chasing a mismatch. A newly found GSI/JEDI difference is a
ledger to-do, not a known difference: KNOWN_DIFFERENCES.md only gets a difference once the user says it
is OK (and only the user marks it approved).

Each set of experiments has a directory, DIR/NAME, with EXPDIR, COMROOT and `track`. `track` (T below) has
settings.yaml, index.html, stats, and (once published) artifact.json and published_day. The April 2023
set is /scratch4/BMC/gsienkf/Clara.Draper/conv_3dfgat.

## Run new experiments

1. Get the name, global-workflow clone and directory. Ask only for what can't be worked out. Check that
   the clone isn't being changed by, or for, other running experiments.
2. Run `setup_experiments.py NAME --gw CLONE --dir DIR` without --crontab and check the output, including
   any O-A warnings. If the user asked to run the experiments, add the lines it prints to their crontab
   (save a copy first and keep the existing entries); otherwise ask.
3. Once the first cycle has statistics, publish the page (below), and give the user the link.
4. Start the hourly checks (below). Tell the user that they stop when the session closes, but that the
   statistics are still collected.

## Publish the page

Publish T/index.html as index.html with mcp__claude-artifacts__publish_files. It only has summary
statistics, but they come from restricted (rstprod) observations: publish it privately, remind the user to
check before sharing it, and don't publish anything else. First time: pass a title and icon "chart", and
save the slug and url in T/artifact.json. After that, republish to that slug, with base_version and
shared_live from get_artifact. Then write the output of `track.py T/settings.yaml --day` to
T/published_day.

## Hourly checks

Use CronCreate (hourly, at an off-minute). The prompt should be self-contained, with the full paths: run
`track.py T/settings.yaml --day`; check the end of T/track.log for errors; if the day is newer than
T/published_day, run `track.py T/settings.yaml --page`, republish, and tell the user what changed. If
not, reply in one line. When the last day is published, delete the job. `track.py` removes its own crontab
line once the last cycle is saved; tell the user to remove the experiments' `rocotorun` lines.

## Check or resume in a new session

Run `track.py T/settings.yaml --day` and look at T/track.log, rocotostat, and the statistics in
T/stats/<experiment>/<cycle>.json. Summarize the objective function, counts, fit, drift and increments, and
report failed jobs or missing cycles. If the user wants the page updated, republish it and restart the
hourly checks.
