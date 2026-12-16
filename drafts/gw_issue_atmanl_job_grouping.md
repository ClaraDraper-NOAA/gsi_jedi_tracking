## Title

Reduce the wall-clock cost of the JEDI atmospheric variational analysis by running fewer, grouped jobs

## Description

In cycled GFS experiments with the JEDI atmospheric analysis (`DO_JEDIATMVAR=YES`), each cycle's
analysis runs as four Rocoto tasks in sequence:

`atmanlinit` → `atmanlvar` → `atmanlfv3inc` → `atmanlfinal`

The GSI analysis is a single task (`anal`). The JEDI analysis uses about the same compute as GSI, but
each extra task adds a scheduler wait and a wait for the next `rocotorun`. In a 5-day C192 3DVar-FGAT
experiment (conventional obs only), the JEDI experiment fell about 3 cycles behind an otherwise
identical GSI experiment over 20 cycles.

### Measurements (C192, 20 cycles, Ursa, medians from `sacct`)

| Task | Nodes | Queue wait | Run time |
|---|---|---|---|
| GSI `anal` | 9 | 1.7 min | 4.5 min |
| `atmanlinit` | 3 | 0.1 min | 0.7 min |
| `atmanlvar` | 12 | 3.3 min | 3.6 min |
| `atmanlfv3inc` | 2 | 0.8 min | 0.7 min |
| `atmanlfinal` | 1 | 0.1 min | 1.4 min |

- Compute: GSI is about 40 node-minutes per cycle, JEDI about 48.
- Run time: GSI 4.5 min, JEDI 6.4 min in total.
- Waiting: with `rocotorun` every 5 minutes, each dependency adds on average about 2.5 minutes before
  the next task is submitted. The three extra dependencies add roughly 7–8 minutes per cycle, on top of
  the extra queue waits.
- The forecast step takes the same time in both experiments, so the difference is all in the analysis.

The gap grows with the number of cycles. It matters most for quick tests, low resolutions and
retrospective runs, where the analysis steps are short compared with the waits between them.

## Suggestions

1. **Option to run the four steps as one job.** For example, a combined job card (`atmanl.sh`)
   that calls `JGLOBAL_ATM_ANALYSIS_INITIALIZE`, `..._VARIATIONAL`, `..._FV3_INCREMENT` and
   `..._FINALIZE` in turn, inside the `atmanlvar` allocation, with a single Rocoto task in its place.
   Each step would still set `job=` before its j-job, so it keeps its own config and launcher settings.
   The steps that use fewer nodes would run on a subset of the allocation.
   - Cost: init, fv3inc and final would hold the full allocation (about 20 extra node-minutes per cycle
     at C192, 12 nodes).
   - Benefit: one queue wait and no Rocoto polling inside the analysis.
2. **A partial grouping, if holding the full allocation is a concern.** For example, `atmanlinit` +
   `atmanlvar` as one job and `atmanlfv3inc` + `atmanlfinal` as another. That halves the number of
   waits, and the short serial steps share the smaller allocation.
3. **Keep the current four tasks as the default** and make grouping a configuration choice (e.g. a
   `config.base` switch), so operational-style runs can keep separate tasks if the team prefers that for
   restarts and resource accounting.
4. **Documentation:** note in the docs or `setup_workflow.py` output that `rocotorun` every 1–2 minutes
   noticeably shortens cycling time for workflows with many short tasks. (We now run it every minute for
   these experiments.)

The same would apply to the proposed option to run a JEDI analysis from a cycling GSI experiment, which adds the same four tasks.

## Questions for the workflow team

- Is a combined job acceptable in principle, or are separate tasks needed (e.g. for restarts after
  failures, per-task resource tuning, or operational parity)?
- If combined, should the steps share one allocation, or would a heterogeneous Slurm job be preferred?
- Are there other places in the workflow where short tasks have been grouped, whose pattern this should
  follow?
