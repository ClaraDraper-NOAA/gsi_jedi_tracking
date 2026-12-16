<!-- Draft issue for NOAA-EMC/global-workflow, "New Feature" template. Resolved by PR #5504. -->

## Title

Run the JEDI atmospheric analysis alongside GSI in a cycled GSI experiment

## What new functionality do you need?

As the atmospheric analysis moves from GSI to JEDI, we need to compare the two directly: run both
analyses from identical backgrounds and observations, cycle by cycle, and compare their increments,
fits to the observations (O−F, O−A), objective function and which observations each uses.

At present this needs two separate experiments, one GSI and one JEDI. Their backgrounds diverge after
the first cycle, so differences in the analyses can't be separated from differences that have grown
in the forecasts.

Requested functionality:
- An option to run the JEDI atmospheric variational analysis in a cycled GSI experiment, from the same
  gdas backgrounds, with only the GSI analysis cycled. The JEDI output must not overwrite the GSI
  output, and both systems' increments and observation diagnostics must be kept.
- An option to limit both systems to conventional observations and satellite winds (no radiances,
  ozone or GNSS-RO). This is the set for which the JEDI configuration has been matched to GSI, and it
  makes comparisons simpler.
- For 3D-FGAT, an option for JEDI to compute O−A at the observation times, as GSI does, so the O−A
  statistics of the two systems are comparable.

In scope: gdas, deterministic, atmospheric variational analysis, Rocoto.
Out of scope: the ensemble (EnKF/LETKF), the gfs run, ecFlow, and choosing the matched settings for
each system (those are left to the user's experiment configuration).

Related:
- NOAA-EMC/GDASApp#2365 (atmospheric 3DVar-FGAT as an option)
- NOAA-EMC/GDASApp#2366 (conventional-only obs list, FGAT final evaluation key)
- NOAA-EMC/jcb-algorithms#24 (fgat final evaluation option)

## Acceptance Criteria

- [ ] With the new options at their defaults, the workflow and outputs are unchanged.
- [ ] With the JEDI comparison option on, a cycled GSI experiment also runs `atmanlinit`, `atmanlvar`,
      `atmanlfv3inc` and `atmanlfinal` for gdas each cycle, and completes.
- [ ] The JEDI analysis output is written to its own COM directory and does not change the GSI
      analysis or the cycled forecast.
- [ ] The JEDI increments and IODA H(x) files are kept after cleanup.
- [ ] With the conventional-only option on, GSI and JEDI assimilate no radiances, ozone or GNSS-RO, and
      radiance and ozone monitoring are off.
- [ ] With the FGAT final evaluation option on, JEDI's final H(x) is computed at the observation times.

## Suggest a solution (optional)

Implemented in #5504:
- `DO_JEDI_COMPARE`: adds the four JEDI analysis tasks to the gdas run of a GSI experiment. The gdas
  forecast waits for `atmanlfinal`. The JEDI output goes to `analysis/atmos_jedi`. It turns on
  `USE_IODADIR` and the native-grid history files that JEDI needs.
- `NO_SATS`: removes the satellite dumps from the GSI analysis in `config.anal`, and switches JEDI to
  GDASApp's `atm_obs_list_no_sats.yaml.j2`. That list is derived from the main obs list, so it stays in
  step with it.
- `FGAT_FINAL_EVAL`: sets oops' `fgat final evaluation` through GDASApp and jcb-algorithms.

The options are independent and default to `NO`. They have been used in 5-day cycling C192 and C384
3DVar-FGAT experiments on Ursa.
