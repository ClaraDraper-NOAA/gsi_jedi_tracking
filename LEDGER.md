# Ledger

Findings, decisions, experiments and to-dos for the GSI and JEDI comparison, in the order they happened.

Rules:
- Add new entries at the end. Don't edit or delete old entries: correct or close them with a new
  entry that refers to them.
- Only the **Open** list below is edited, to keep it current.
- Each entry: ID, date, type, one-line summary, then the evidence (paths, cycles, numbers) and links.
  Types: **E** experiment, **F** finding, **D** decision, **T** to-do.
- Known GSI/JEDI differences go in [KNOWN_DIFFERENCES.md](KNOWN_DIFFERENCES.md) (K- numbers).
- global-workflow PR state is in `/scratch4/BMC/gsienkf/Clara.Draper/conv_3dfgat/NEXT_STEPS.md`.

## Open

To-dos: T-2, T-4, T-5, T-6, T-7, T-8, T-11 (recheck after D-17 restart; F-30), T-18 (thinning; user to discuss), T-20, T-21 (2 m O-A: page done, option 2), T-23 (ship T: F-37).
Running: none (E-2 finished, E-7). Before starting T-10 to T-12, ask the user: they have information on some of them (D-8).

## Entries

**E-1** 2026-12-12 · experiment · April 2023 C384 set finished.
GSI (with JEDI from GSI) `conv_gsi_jedicmp_C384` and JEDI `conv_jedi_C384`, analyses 00Z 2 Apr to 18Z
5 Apr 2023 (16 cycles), in `/scratch4/BMC/gsienkf/Clara.Draper/conv_3dfgat`. Clone
`global-workflow_convtest` (W). Page: https://claude.ai/artifact/VPsAFw1jnYWrBh31cwHV73.

**F-1** 2026-12-14 · finding · JEDI's worse fit to obs in E-1 is a scoring difference, not worse backgrounds.
Over 12Z 3 Apr to 18Z 5 Apr (the cycles all three have), O-F RMS of JEDI / JEDI from GSI is 0.99-1.005
for every obs group; both are scored by JEDI, so this compares the backgrounds only. JEDI from GSI is
~1% worse than GSI from the same background (K-11).

**F-2** 2026-12-14 · finding · E-1 drift grows steadily with almost no mean difference.
Cycling JEDI minus GSI analysis, global RMS: T 0.03 K at the first cycle to 0.77 K at the last; u 0.09
to 1.82 m/s; ps 0.03 to 0.28 hPa. Global mean: T within ±0.006 K, ps within ±0.003 hPa. Increments
from the same background (JEDI from GSI) differ by a steady ~20% of the increment RMS (T 0.03 vs
0.16 K, u 0.09 vs 0.65 m/s). Suggests chaotic growth, to be tested by D-3.

**F-3** 2026-12-14 · finding · No O-A was saved in E-1, for GSI or JEDI (O-A counts are 0 in every
statistics file). See T-1.

**F-4** 2026-12-14 · finding · E-1 JEDI statistics are missing the first 6 cycles (00Z 2 Apr to 06Z 3
Apr): the files were deleted before tracking started. Compare over common cycles only.

**D-1** 2026-12-14 · decision · New cases use IODA made by our own obsForge run (NOAA-EMC/obsForge
ad34ebc92, the version used for 2023) from the staged dumps, not the shared `dump_ioda`, so the input
obs are always the same. Scripts `build_obsforge.sh`, `make_ioda.sh` in the comparison branch.

**D-2** 2026-12-14 · decision · New cases make cold-start ICs with chgres_cube from the operational
GDAS v16.3 analysis (`make_ics.sh`, UFS_UTILS gdas_init). global-workflow has no built-in way for
cycled GFS (its `gen_control_ic` is GEFS only).

**D-3** 2026-12-14 · decision · Sep 2026 C192 set (E-2) to find why JEDI doesn't match GSI when cycling:
GSI with JEDI from GSI, JEDI, and two GSI twins to measure the drift expected from chaos alone:
(1) a round-off difference (another GSI task count); (2) an equally valid setting (e.g. more inner
iterations) with increment differences of similar size to GSI vs JEDI. Judge drift against the
twins, and use mean differences (by level and region) for systematic differences, as RMS mostly
measures chaotic growth.

**D-4** 2026-12-14 · decision · AMV satellites without JEDI templates (newer than 2023) are left out of
both GSI and JEDI for now. See T-2.

**D-5** 2026-12-14 · decision · When a cause of mismatch is found, fix it in the comparison clone (not
the PR or the GDASApp commits) and rerun, reporting each change and its effect.

**E-2** 2026-12-14 · experiment · Sep 2026 C192 set started (D-3), analyses 00Z 1 Sep to 18Z 5 Sep 2026
(20 cycles). Clone `/scratch4/BMC/gsienkf/Clara.Draper/gerrit-hera/global-workflow_conv_cmp`, local
branch `jedi/conv_compare`: the PR copy (10cacbaca, with its uncommitted GDASApp changes) plus
`conv_branch_settings.patch`, `gdasapp_static_berror.patch` and GSI fork 123e734a2. Case files
`C192_conv_3dfgat_{gsi,jedi}.yaml`. Inputs in `/scratch4/BMC/gsienkf/Clara.Draper/conv_inputs`
(OBSFORGE: obsForge job 29075268). Status: building.

**T-1** 2026-12-14 · to-do · Make sure O-A is saved for both GSI and JEDI in E-2 (F-3).

**T-2** 2026-12-14 · to-do · Write JEDI templates for the AMV satellites left out by D-4, then add
them back to both.

**T-3** 2026-12-14 · to-do · Explain K-10 (radiosonde ps used by JEDI but not GSI).

**T-4** 2026-12-14 · to-do · Add to the page: mean difference by level and region, and O-F over
matched obs.

**T-5** 2026-12-14 · to-do · Commit the GDASApp changes (jcb-algorithms, then GDASApp with the new
ufo/oops/ioda pins) and update the g-w pointer. From NEXT_STEPS.md.

**T-6** 2026-12-14 · to-do · Rebuild GSI in the PR copy and cycle-test the PR examples. From NEXT_STEPS.md.

**T-7** 2026-12-14 · to-do · Clean up test directories: test_trackdiag_C384, test_ufo_C384,
test_ufo_C384.keep, test_gsibkg_C384, compare/attempt2_*. From NEXT_STEPS.md.

**T-8** 2026-12-14 · to-do · Commit the uncommitted changes in this repo (effective increments, crontab
removal, `--case`, ledger).

**D-6** 2026-12-14 · decision · Keep findings, decisions, experiments and to-dos in this ledger, and
known GSI/JEDI differences in KNOWN_DIFFERENCES.md.

**F-5** 2026-12-14 · finding · IODA for E-2 made (D-1): all 20 cycles, no errors
(`conv_inputs/OBSFORGE`, logs in `conv_inputs/OBSFORGE.logs`). The variables missing from the shared
`dump_ioda` files (adpsfc QualityMarker/height; sfcshp pressureReducedToMeanSeaLevel and its QMs;
aircraft MetaData/height, QualityMarker/pressure) are all present, so no template changes are needed.

**F-6** 2026-12-14 · finding · AMVs in Sep 2026. With data and a JEDI template: GOES-18, Himawari-9,
AVHRR Metop-B/C, LEO-GEO, Meteosat-9/10, VIIRS NPP/NOAA-20; ASCAT Metop-B/C. With data but no
template: GOES-19, VIIRS NOAA-21. No data: GOES-16/17, MODIS, AVHRR NOAA-15/18/19, Himawari-8,
Metop-A. D-4 needs no change: the JEDI list doesn't have GOES-19 or NOAA-21, and the convinfo only
has the older satellite IDs (GOES 270/272, VIIRS 224/225), so GSI skips them too.

**F-7** 2026-12-14 · finding · Every experiment so far used the GSI fork (123e734a2; K-1, K-2). E-1 GSI
runs: `convtest` built it at 15:25 10 Dec (7 min after the commit), unchanged since; `convtest_samebkg`
links to that build; the first GSI analysis ran at 23:35 10 Dec. E-2: `conv_cmp` built from the fork
14 Dec. Note for T-6: the PR copy's GSI source is develop 55faa5e7 but its `gsi.x` is still that fork
build, so `test_ufo_C384` also used the fork.

**D-7** 2026-12-14 · decision · KNOWN_DIFFERENCES.md lists only differences that remain in these
comparisons; the user approves each entry. Removed from it (never approved) because the set-up makes
GSI and JEDI the same, recorded here instead:
- duplicate T/q/ps reports matched by station ID, and land cover class for T/q: GSI fork 123e734a2
  (former K-1, K-2; used in all experiments, F-7)
- no aircraft T bias correction in GSI (empty bias file); HDOB and saildrone removed from GSI;
  GSI analysis settings (1 outer loop of 50, no VarQC, TLNMC 1, no dry-mass or q limits,
  stratospheric q kept, `l_closeobs`, `ignore_2mQM`, no IAU, no NSST): `MATCH_GSI_JEDI` in
  `config.anal` (former K-4, K-5, K-6)
- the same static background error, `fix_gsibec/20260713` (former K-7)
- linear time interpolation of the FGAT backgrounds in 21 JEDI templates, GDASApp uncommitted
  (former K-8; that JEDI otherwise takes the nearest background is an inference, not checked)
- UFO overflow on q with 3+ levels at one pressure, fixed by UFO PR 4555 (former K-9)
- marine q from the lowest model level in JEDI, as in GSI, per the `prepbufr_sfcshp` template comment
  (former K-14; GSI side not checked)
- both read the archived prepbufr (`MAKE_PREPBUFR: "NO"`) (former K-15)
- newer AMV satellites left out of both (former K-16, D-4)

**D-8** 2026-12-14 · decision · KNOWN_DIFFERENCES.md holds only differences the user has said are OK
(now only K-3, South Pole sondes, approved). Differences still to be looked into are to-dos here:
former K-10 is T-3 (restated in T-9), former K-11, K-12, K-13 are T-10, T-11, T-12. The user has
information on some of them: ask before starting.

**T-9** 2026-12-14 · to-do · (restates T-3) Radiosonde surface pressure (120 ps): JEDI uses many more
than GSI. 00Z 2 Apr 2023: GSI 128, JEDI 491; GSI rejects most of the extra with prepbufr QM 2 or use
flag 0. 12Z 3 Apr to 18Z 5 Apr 2023: 677 vs 2542. Evidence `conv_3dfgat/compare/hofx_00_try2.txt`.

**T-10** 2026-12-14 · to-do · O-F as scored by each system: JEDI's O-F RMS is ~1% larger than GSI's
even from the same background (JEDI from GSI vs GSI), from slightly different used obs and H(x) (F-1).
Find which obs and why.

**T-11** 2026-12-14 · to-do · Increments from the same background differ: 00Z 2 Apr 2023 correlation
0.99, RMS(J-G)/RMS(G) 0.06-0.15 for T, u, v (0.25 for T at 1-10 hPa; `compare/incr_00_try3.txt`);
over the 16 April cycles about 20% of the increment RMS, steady (F-2). Find the causes (E-2).

**T-12** 2026-12-14 · to-do · Ship/buoy (180) ps: a few obs values differ between GSI and JEDI by up to
840 (Pa?) at 00Z 2 Apr 2023 (`compare/hofx_00_try2.txt`). Check units and cause.

**F-8** 2026-12-14 · finding (from the user) · Cause of T-9: the same surface pressure ob is sometimes
reported both as a radiosonde (120) and as a land station (181/187). GSI checks all ps obs together, so
it finds these duplicates and rejects one. JEDI's duplicate checks work within one obs space, so it
can't compare sondes with stations, and assimilates these obs twice. Not yet checked in the data.

**F-9** 2026-12-14 · finding · F-8 confirmed at 00Z 2 Apr 2023 (JEDI from GSI, conv_gsi_jedicmp_C384).
JEDI used 492 sonde ps (120); 363 of them have a land-station ps (181/187) with the same station ID that
JEDI also used (425 matching by station ID or within 0.05 deg). 363 is exactly the JEDI-GSI gap (491 vs
128 used, T-9), and the other 129 match GSI's 128. The station partner is usually a nearby report, not
the identical one: |ps difference| median 50 Pa (max 640), |time difference| median 40 min (max 2.5 h).

**D-9** 2026-12-14 · decision (user) · Handle F-8 by filtering the IODA files, so JEDI gets the surface
pressures GSI keeps. `dev/ci/cases/jedi_testing/filter_sonde_ps.py` in the comparison clone, run by
`make_ioda_cycle.sh` after obsForge. It copies GSI's rule (setupps with `l_closeobs` and the fork's
station-ID matching; usable = quality mark < 8 as `noiqc=.true.`): of the sonde (120) and land station
(181/187) ps with the same station ID, keep the one closest to the analysis time (ties: the later), and
set the others' ObsValue to missing. Duplicates within one file are left to JEDI.

**F-10** 2026-12-14 · finding · D-9 checked on a copy of 00Z 2 Apr 2023: 375 station IDs had both; 370
sonde and 10 station ps removed; 130 usable sonde ps left, against 128 used by GSI (JEDI used 491 before).
Applied to all 20 E-2 cycles in `conv_inputs/OBSFORGE`: 370-425 sonde ps removed at 00Z/12Z (707 at 12Z
3 Sep), 15-34 at 06Z/18Z, and 0-42 station ps. Still to check in E-2 (T-13).

**T-13** 2026-12-14 · to-do · In the first E-2 cycles, compare sonde (120) and station (181/187) ps used by
GSI and by JEDI from GSI, to confirm D-9 closes T-9.

**F-11** 2026-12-14 · finding · Corrects the last sentence of F-9, which matched each sonde to an arbitrary
station report at the same place. Matching by station ID and time (00Z 2 Apr and 12Z 3 Apr 2023): sonde
and station ps are never the same record. The sonde ps has the launch time (median 31 min before the
cycle, 10-90% 22-59 min) and is rounded to whole hPa (99% of values); station ps are on the hour, to 0.1
hPa. Against the station report at the cycle time: identical in 17-19 of ~300 pairs; |difference| median
50 Pa (what whole-hPa rounding alone gives), 90th percentile 150-165 Pa. So many may be the station
barometer reading rounded, and some are probably separate measurements; the data can't tell which (open
question for someone who knows radiosonde reporting). D-9 is unaffected: it copies GSI, which treats them
as duplicates either way.

**F-12** 2026-12-14 · finding · T-10 (H(x)/O-F ~1% higher in JEDI), what is known so far.
- Source: `conv_3dfgat/compare/hofx_00_try2.txt`, matched obs at 00Z 2 Apr 2023, first cycle (same cold-start
  background in GSI and JEDI; GSI attempt 2 vs `conv_jedi_C384`).
- Linear time interpolation was active: every April JEDI cycle of `conv_jedi_C384` and `conv_gsi_jedicmp_C384`
  has `get values => {time interpolation => linear}` in 20–21 obs spaces (an earlier grep for
  "time interpolation: linear" found nothing only because the log prints `=>`). Both systems use backgrounds
  at 3, 6 and 9 h (GSI sigf03/06/09, nhr_obsbin=3; JEDI states 21Z, 00Z, 03Z).
- On obs both systems used: mean H(x) difference ~0 for every type; RMS difference e.g. T sonde 0.09 K,
  aircraft T 0.10 K, surface T (181/187) 0.29–0.31 K, ship T 0.24 K, winds 0.06–0.19 m/s (280: 0.26),
  ps 7–10 Pa, q ~0.06–0.13 g/kg.
- stdJ > stdG for almost every type, by more than independent H(x) noise would give: the excess implies a
  small positive correlation between GSI's O-B and (H_G − H_J), e.g. T 133 ≈ 0.04, uv 245 ≈ 0.16. So GSI's
  H(x) is slightly closer to the obs than JEDI's, not just different from it. Cause not known.

**D-10** 2026-12-14 · decision (user) · Horizontal interpolation (JEDI from the native grid, GSI from its
Gaussian grid) gives small H(x) differences: accepted, added as K-17. Any significant H(x) difference from
the other candidates in F-12 (surface-T terrain adjustment, near-surface wind scaling, vertical
interpolation / model-level pressure) should be fixed; the user expects these were already addressed but
wants them double-checked (T-14).

**T-14** 2026-12-14 · to-do · Double-check, GSI fork vs JEDI templates in these experiments: (a) station-height
adjustment of surface T (and q, ps); (b) near-surface wind reduction (factor10 vs SurfaceWindScalingPressure);
(c) model-level pressure and vertical interpolation (log-p, Tv vs T). Use F-12's matched H(x).

**F-13** 2026-12-14 · finding · T-14 checked (code in `global-workflow_conv_cmp`: GSI fork 123e734a2, GDASApp
templates + fv3-jedi/vader as built there). No significant H(x) method difference found in the three
candidates; the remaining H(x) differences fit K-17 (horizontal interpolation).
- (a) Land 2 m T/q (181/187): both use the model 2 m field (GSI `hofx_2m_sfcfile=.true.`, setupt scenario 2;
  JEDI Identity on air_temperature_at_2m) and adjust the obs to model terrain at 4.5 K/km (GSI
  `T_lapse=-0.0045`; JEDI ModelHeightAdjustedAirTemperature 4.5 K/km), land-only in both (GSI dominant
  sfc type, JEDI slmsk). Obs-B means agree to 0.02–0.05 K (F-12); the 0.3 K RMS is consistent with
  horizontal interpolation of a patchy field.
- (b) Near-surface winds: both reduce to 10 m with the model's 10 m wind factor (GSI setupw `factw`; JEDI
  SurfaceWindScalingPressure for sondes, SurfaceWindScalingHeight for ships, commented "as GSI setupw factw").
- (c) Model-level pressure: both use the Phillips formula (GSI guess_grids `idsl5=1` for netCDF
  backgrounds; vader AirPressure_A uses the same expression); vertical interpolation is in ln p in both.
- Not explained: F-12's small positive correlation (GSI H(x) slightly closer to the obs, e.g. satwinds 245).
  Candidate, unchecked: how the winds reach each interpolator (GSI from the model's Gaussian-grid history
  output; JEDI from cubed-sphere fields). Low priority: F-1 shows the cycled backgrounds are equivalent.
T-14 closed by this entry.

**E-2 (update)** 2026-12-14 · experiment · ICs made by `make_ics.sh` (chgres_cube, 18Z 31 Aug 2026, C192) in
`conv_inputs/ICSDIR/C192`. All four experiments (gsi with JEDI from GSI, jedi, gsi_tasks twin, gsi_niter twin)
and the tracking job added to the crontab ~19:45 UTC; old crontab in `conv_C192_202609/track/crontab.before`.
Page colours: twins use reference-palette slots 4/5 (yellow, magenta), thin lines.

**D-11** 2026-12-14 · decision (user) · Corrects the framing in F-1 and F-13. How well H(x) measures the obs is
part of what is being evaluated: if JEDI's H(x) fits the obs less well than GSI's, that is a problem, not
just "a scoring difference". And JEDI interpolates from the native model fields, while GSI uses fields
interpolated to an intermediate grid, so the user would expect JEDI's H(x) to be *closer* to the obs, not
further. F-12's result (GSI's H(x) closer, e.g. satwinds 245, ship winds 280) is therefore unexpected and
is reopened as T-15. K-17 covers only small random differences from the two interpolations.

**T-15** 2026-12-14 · to-do · Find why GSI's H(x) fits the obs better than JEDI's on the same background and
the same obs (F-12; matched RMS O-F ratio JEDI-from-GSI/GSI at 00Z 2 Apr 2023: T 133 1.006, T 181 1.010,
u 245 1.009, u 280 1.017, ps 181 1.006). Check first: how u/v reach each interpolator (fv3-jedi D-grid to
A-grid vs GSI reading the model's Gaussian-grid history); GSI's analysis-grid resolution vs the model.

**D-12** 2026-12-14 · decision (user) · New statistic: O-F on only the observations that both systems
assimilated. Implemented in track.py (`matched_obs`): each experiment's reports matched to GSI's by station ID,
type, position, time and pressure (as compare.py), using the background QC; saves n and the sums of O-F and
O-F² for both, per variable and type, as `matched` in each cycle's stats. The page shows the RMS ratio, mean
difference and count over cycles, and ratios in the overview. Tested on April cycles 00Z and 06Z 2 Apr
(JEDI from GSI): matched counts agree with compare.py (e.g. T 133: 111,437); ratios 1.003–1.017.
About 30 s per experiment per cycle.

**D-13** 2026-12-14 · decision (user) · T-11 (increments from the same background differ by ~20%) and T-12
(ship ps obs values differ by up to 840 Pa) are both problems to be solved, not accepted differences. The
user has no further information on either: investigate from scratch, after T-15.

**F-14** 2026-12-14 · finding · T-15, first checks (April C384 logs and the conv_cmp source).
- Same source fields: JEDI reads the model's cubed-sphere history (`filetype: cube`, A-grid
  eastward/northward_wind), GSI the model's Gaussian-grid history (`atm.f006.nc`). So the D-grid to A-grid
  conversion is not involved.
- GSI's analysis grid at C384 is 1536 x 770 (JCAP 766), about the model's spacing; no coarse intermediate grid.
- Interpolation: JEDI uses `oops::UnstructuredInterpolator` (linear in triangles of the native points, one
  step). GSI's H(x) is two steps: the model's write component remaps cube to Gaussian, then GSI interpolates
  bilinearly to the obs.
- Hypothesis (untested): GSI's background is slightly smoother, and a smoother field has a lower RMS O-F
  (double penalty), which would give F-12's correlation without GSI being more accurate.
- Test planned: for land 2 m T (pure horizontal interpolation), compute H(x) offline from the same Sep 2026
  forecast both ways (cube file with barycentric, Gaussian file with bilinear) and compare the RMS O-F.

**F-15** 2026-12-14 · finding · T-15 test (`diagnostics/t2m_interp_test.py`), 00Z 1 Sep 2026, first C192
background (GSI experiment's cold-start forecast, f003/f006/f009), land 2 m T (181/187, QM<=3, ~66–75k obs).
H(x) computed offline from the same forecast two ways: GSI route (model's Gaussian sfc history 768x384,
bilinear) and JEDI route (cubed-sphere csg_sfc history, barycentric in triangles of the native points).
- Ratio RMS O-F cube/Gaussian: 1.014 (raw obs), 1.020 (obs adjusted to model terrain); 181: 1.012, 187: 1.016–1.026.
  Same sign and size as the GSI/JEDI gap (F-12, D-12).
- Smoothing the cube field before interpolating (each point mixed with the mean of its 8 nearest neighbours)
  removes the gap: weight 0.25 → ratio 1.001–1.002; 0.5 → 0.989–0.994; 0.75 → 0.982–0.993.
- So for 2 m T the GSI route fits better because its field is smoother (the model's cube-to-Gaussian
  remap), not because it is more accurate: RMS O-F rewards smoothing (double penalty). JEDI's H(x) is not
  wrong. Not yet tested for upper-air obs (satwinds 245, aircraft), which also need vertical interpolation.
- One cycle, one variable. Decision for the user: whether this is accepted (with K-17) or needs action.

**F-16** 2026-12-14 · finding · T-15 upper-air test (`diagnostics/upper_interp_test.py`; user asked for it, as
the 2 m test also involves a terrain adjustment, and the vertical levels are the same in both). Same
background and cycle as F-15; 30,000 random obs per group, QM<=3, 100–1000 hPa; both routes interpolate
linearly in time and in ln p between Phillips layer pressures (from the model top plus dpres).
- RMS O-F ratio cube/Gaussian: aircraft T 1.007, aircraft wind 1.008, sonde T 1.007, sonde wind 1.009,
  AMV GOES-18 1.006, Himawari-9 1.011, Meteosat 1.003. Same sign and size as the GSI/JEDI gap (D-12, F-12).
- Light smoothing of the cube fields (weight 0.25 on the mean of the 8 nearest neighbours): 1.000–1.003.
- Confirms F-15 for upper-air obs: GSI's route fits better because the model's cube-to-Gaussian remap
  smooths the background; JEDI's native-grid H(x) is not worse in any other way that this test can see.
- Side note: pressfc minus (model top + sum of dpres) is not zero in the history files: Gaussian RMS 12.6 Pa
  (max 607), cube RMS 3.8 Pa (max 22). If GSI builds pressure from ak + bk*ps and JEDI from delp, their
  layer pressures differ by about this much. Small; not followed up.

**D-14** 2026-12-14 · decision (user) · Accept F-15/F-16: GSI's lower RMS O-F from the smoothing in its
two-step interpolation is added to K-17. T-10 and T-15 are closed by this (the remaining matched-O-F gap
is explained). User asked to look into the pressure mismatch (F-16 side note): T-16.

**T-16** 2026-12-14 · to-do · Pressure mismatch: in the history files pressfc ≠ model top + Σdpres (Gaussian
RMS 12.6 Pa, max 607; cube RMS 3.8, max 22). Find why, and how GSI and JEDI each build layer pressure
(ak+bk*ps vs delp), and whether it matters for H(x).

**F-17** 2026-12-14 · finding · T-16 (pressure mismatch). Closes T-16: no effect on the GSI/JEDI comparison.
- The history files are uncompressed float32 (ideflate/quantize off), so it is not lossy compression.
- pressfc − (model top + Σdpres) is a smooth function of surface pressure, the same at f000–f009 (cube file,
  C192 forecast from 18Z 31 Aug 2026): about 0 for ps > 1000 hPa, +2 Pa at 950–1000, +9 at 800–900,
  +21 Pa at 400–600 hPa (scatter ~1 Pa). Each layer's dpres is within ~0.1 Pa of ak/bk with pressfc, but the
  small differences add up. Larger in the Gaussian file (RMS 12.6 Pa, max 607), whose fields are remapped separately.
  Where it comes from in the model's output was not traced.
- Neither system uses dpres to build pressure for H(x): GSI reads pressfc and builds interfaces from ak/bk
  (netcdfgfs_io, guess_grids); JEDI's background has air_pressure_at_surface but not delp, and vader builds
  pressure from it with fv3jedi/akbk127.nc4, which matches the model's ak/bk to 0.0005 Pa (0.001 Pa in
  interface pressure). So both build layer pressure the same way.
- Note for F-16: the offline test built pressure from dpres, the same way for both routes, so its ratios are unaffected.

**F-18** 2026-12-14 · finding · User asked whether the pressure mismatch (F-17) could change how the increments
are added. It does not differ between the systems:
- GSI's increment file has delp_inc = ps_inc × (bk(k+1) − bk(k)) (write_incr.f90). JEDI's native increment has
  only a ps increment; the fv3inc step (gdas_fv3jedi_fv3inc) adds it to the background, builds delp from ps
  with ak/bk for both background and analysis (its background input has no delp), and differences them.
- Checked in the 18Z 5 Apr 2023 increment files of both: delp_inc equals dbk × (column sum of delp_inc) to
  0.0000 Pa at every level, zero where dbk = 0, same level order. So both add the same kind of pressure
  increment: the ps change spread over the column by bk, added to the model's own delp.
- The F-17 mismatch is in the history output, not in the increment. It shifts the background ps that both
  systems read (pressfc) relative to ptop + Σdelp by the same amount, so it is not a GSI/JEDI difference.
- delz_inc is non-zero in both (RMS 0.94 m GSI, 0.80 m JEDI, different cycled backgrounds) and is computed
  differently (GSI write_incr from its hydrostatic heights; JEDI vader layer_thickness). Not compared on the
  same background yet: candidate for T-11.

**F-19** 2026-12-15 · finding · First C192 cycles (E-2). T-13 passes: sonde ps used at 00Z 1 Sep, GSI 141 vs
JEDI 143 (was 128 vs 491 before D-9). T-1 passes: O-A saved in all experiments. Twins: the round-off twin
(120 tasks) differs from GSI by T 0.003 K / u 0.007 m/s after one analysis, then 0.086 / 0.14 at 06Z and
0.128 / 0.24 at 12Z; the niter-100 twin starts at 0.0001 / 0.0004 (minimisation already converged at 50) and
follows the same curve. JEDI vs GSI: 0.035 / 0.12 at 00Z (= JEDI from GSI), 0.111 / 0.25 at 06Z. So a
round-off difference grows to most of JEDI's drift within one 6-h forecast.

**D-15** 2026-12-15 · decision (user) · Replace the niter-100 twin (effectively a second round-off twin) with
one whose single-analysis difference from GSI matches GSI vs JEDI-from-GSI. New experiment
`conv_C192_202609_gsi_bscale`: copy of the niter twin with niter(1)=50 and ANAVINFO =
`EXPDIR/global_anavinfo.l127.as085.txt` (every `as` factor × 0.85), i.e. B std × 0.85, the same analysis
as all obs errors × 1.18 (QC unchanged). Starts 00Z 1 Sep. Target at 00Z: T ~0.035 K, u ~0.12 m/s RMS
difference from GSI; adjust the factor if far off. niter twin removed from the crontab and its queued jobs
cancelled; its stats stay in track/stats/gsi_twin_niter_100. Old crontab: track/crontab.before_bscale.

**F-20** 2026-12-15 · finding · T-11, 00Z 1 Sep 2026 (C192, same background): GSI increment vs JEDI from GSI
(Gaussian increment files, area-weighted RMS of the difference / RMS of GSI's; levels 0–39 / 40–89 / 90–126):
T 0.30 (corr 0.955) / 0.10 / 0.15; u and v 0.19 / 0.18 / 0.19 (corr ~0.98 at all levels); q – / 0.14 / 0.12;
delp 0.12 (= ps); delz 0.33 / 0.21 / 0.19. delz follows T (it is derived from T), so it is not a separate
lead (F-18). Winds differ most uniformly: next lead. Convergence after 50 iterations is similar: GSI gradient
1684 → 1.27 (reduction 7.5e-4); JEDI DRPCG norm reduction 1.5e-3; JEDI J still falling (J(10) 205,921 →
J(50) 196,264). GSI's niter 100 twin changed its analysis by only 0.0001 K, so GSI is converged; whether
JEDI is converged is untested (would need a JEDI run with more iterations: needs the user's OK).

**F-21** 2026-12-15 · finding · D-15 calibration: the B × 0.85 twin's single-analysis RMS difference from GSI at
00Z 1 Sep, as a ratio of JEDI-from-GSI's: T 0.026 vs 0.035 K (0.74), u 0.077 vs 0.121 m/s (0.63), v 0.64,
q 1.03, ps 0.91. Within a factor of 2 for all variables, so the twin is kept as is (no restart).

**F-22** 2026-12-15 · finding · T-12 (ship ps values differing by up to 840 Pa) is a comparison-script artefact;
closes T-12. GSI read_prepbufr.F90 (2025-05-12, collard, lines ~2279-2283) replaces a type-180 ship pressure
with its sea-level pressure (PMO) when the report height ZOB is zero and PMO is within 200 hPa of 1000 hPa
("a zero height usually means the height is not properly reported"). The JEDI sfcshp template already
does the same (Variable Assignment of DerivedObsValue/stationPressure from ObsValue/pressureReducedToMeanSeaLevel
where MetaData/height = 0 and 800–1200 hPa; present in the convtest clone too). compare.py read
ObsValue (the raw station pressure), so it showed per-ship offsets = MSL − deck pressure (20–840 Pa,
only where GSI Height = 0, constant per ship; 25,821 zero-height type-180 reports at 00Z 1 Sep 2026, 7,327
with MSL ≠ ps). In the Sep runs JEDI's O-F (from DerivedObsValue) agrees with GSI's on matched type-180 obs:
mean difference −0.007 to −0.010 hPa, RMS ratio 1.011–1.019 (similar to 181/187, cf. K-17).

**F-23** 2026-12-15 · finding · T-1 and T-13 pass (F-19), so both are closed.

**F-24** 2026-12-15 · finding · T-11, wind lead (00Z 1 Sep 2026, GSI vs JEDI from GSI).
- B settings match: GSI's BERROR is gsibec's C192 gsi-coeffs-gfs-global.nc; vs 0.7, hzscl 1.7/0.8/0.5,
  hswgt 0.45/0.3/0.25, norsp 4, bw 0, qoption 2, cwoption 3, JCAP 382 on 768 x 386, nstrong 1,
  nvmodes_keep 8, same `as` factors. GSI's namelist lists tlnmc_option=2 then =1; it runs with 1
  (printed TLNMC_OPTION = 1), the same as gsibec. gsibec applies TLNMC only under #ifdef TLNMC; it is
  built with -DTLNMC (gsibec_compiler_flags.cmake, build flags), and the JEDI log shows l_tlnmc on.
- By scale (levels 40–126, block averages vs residual): u increments differ by 17–18% even at ~800 km;
  T and q differences are mainly small-scale (large-scale 11–12% T, 7–9% q; small-scale 18–20%). So the
  wind difference is not from interpolating the increment (cube ↔ Gaussian).
- Remaining candidates: JEDI's minimisation not converged (norm reduction 1.5e-3 at 50 iterations, J still
  falling; GSI converged, F-20); differences inside the gsibec vs GSI B code path (e.g. how sf/vp are
  converted to u/v, or the TLNMC reference state); the wind obs used. Tests need a standalone JEDI-from-GSI
  rerun of one cycle (e.g. ninner 100, or B applied to a single wind obs in both): needs the user's OK.

**F-25** 2026-12-15 · finding · T-11 lead: GSI assimilates GOES-19 AMVs that JEDI does not use, so D-4
was not applied to GSI in the Sep 2026 set. At 00Z 1 Sep GSI's uv diag has 73,570 used GOES-East
winds (type 245 48,714; 246 19,562; 247 5,294), all with station ID `IR273` (GOES-19) but written with
subtype 270. GSI matches them to the GOES-16 (270) convinfo rows, iuse 1. The experiment's convinfo
(`EXPDIR/conv_C192_202609_gsi/fix/gsi/global_convinfo.txt`) is the unmodified glopara fix file; it also
has 273 rows with iuse 1. JEDI uses no GOES-19 winds: the obsForge file `retrieval_amv_abi_goes-19.nc`
exists (602,088 locations, SAID 273), but there is no JEDI template for it (T-2), and the goes-16 file is
empty. So, from the same background, GSI uses about 13% more winds than JEDI from GSI (646,743 vs
575,768 at 00Z; 12Z: 245 175,035 vs 102,769), concentrated over the Americas and western Atlantic
(GSI 270 lon 5–95th pct −125 to −25). This likely explains much of the large-scale wind increment
difference (F-20, F-24) and adds to the cycling drift; all four running experiments carry it (the
twins are GSI, so they share it). Not changed overnight (no changes to running experiments).
Fix options for the user: (a) apply D-4 to GSI — set uv 245/246/247 rows 270 and 273 to iuse −1
(check the diag afterwards, since the 273 obs land on the 270 rows); or (b) do T-2 now — a JEDI
GOES-19 template copied from goes-18 — and keep GOES-19 in both. Either needs the four experiments
restarted from 00Z 1 Sep.
Side note (tracking tool, not a GSI/JEDI difference): the matched-O-F statistic matches far fewer
reports than both systems use for u 242, 243, 250, 252, 253 (about 40–80%) and none for 290 (ASCAT),
although the used counts agree within 1–2%. The match keys (time, pressure or station ID for these
types) need fixing before those ratios are read; to-do T-17.

**T-17** 2026-12-15 · to-do · Fix `match_keys` in track.py for AMV types 242/243/250/252/253 and ASCAT
290 (F-25 side note).

**F-26** 2026-12-15 · finding · T-17: the low matched counts are mostly a real selection difference
(thinning), not a matching bug. At 00Z 1 Sep, unmatched GSI reports of types 250 and 290 have JEDI
reports with identical keys, but JEDI rejected them and kept others; used counts agree within 1–2%
(250: 5,033 vs 6,011; 290: 26,465 vs 26,452). The low-match types are exactly those GSI thins (convinfo
ithin 1: Himawari 242/250/252 and Meteosat 243/253 at 200 km/100 hPa; ASCAT 290 at 75 km). JEDI's
templates use Gaussian Thinning at the same meshes, but its bins and tie-breaking pick different
reports. Unthinned types (e.g. GOES 245, ithin 0) match about 99%. Two real tool bugs were fixed in
track.py (backup in the session scratchpad): ASCAT (290) station IDs are now blanked like AMVs (JEDI
has none), which raised 290 matches from 0 to 1,811; and JEDI repeats for uv are now ordered by u, as
GSI's are. Statistics already saved keep the old keys; cycles collected from now on use the new ones.
The matched-O-F ratio for thinned types is still valid on the reports both used, but covers only
40–80% of them (ASCAT about 7%). Whether different thinning picks are acceptable is for the user to
decide; not added to KNOWN_DIFFERENCES. T-17 closed.

**F-27** 2026-12-15 · finding · Drift from GSI after two days (global analysis differences from
`track/stats/*/<cycle>.json`, 'diff'). RMS difference from GSI:

| cycle | var | JEDI | round-off twin (120 tasks) | B × 0.85 twin |
|---|---|---|---|---|
| 00Z 1 Sep | T (K) | 0.035 | 0.003 | 0.026 |
| 18Z 2 Sep | T (K) | 0.392 | 0.292 | 0.342 |
| 18Z 2 Sep | u (m/s) | 0.983 | 0.711 | 0.856 |
| 18Z 2 Sep | q (g/kg) | 0.181 | 0.149 | 0.171 |
| 18Z 2 Sep | ps (hPa) | 0.195 | 0.108 | 0.150 |

- A round-off difference reaches about 75% of JEDI's RMS drift in T and u within two days, and the
  B × 0.85 twin (single-analysis difference 0.6–1.0 of JEDI's, F-21) about 87%. So most of the RMS
  drift is chaotic growth that any small, acceptable analysis difference would produce. JEDI exceeds
  the B twin by about 15% in T and u, 6% in q and 30% in ps; all three curves still grow at similar
  rates (no saturation yet).
- Mean differences are small for all three: global T mean JEDI −0.011 K at 00Z 3 Sep (growing
  steadily from −0.002 at 06Z 1 Sep), round-off twin −0.001 K, but the B twin also −0.009 K at 18Z
  2 Sep. Largest level mean: JEDI 0.028 K, B twin 0.046 K, round-off 0.006 K. u, q and ps means are
  near zero for all. So a small T mean drift of this size also arises from a valid, slightly weaker
  analysis; JEDI's mean drift is not yet outside the twin range.
- JEDI's excess over the B twin is consistent with F-25: JEDI lacks about 73,600 GOES-19 winds per
  cycle that GSI and both twins use. Recheck after that is fixed.

**F-28** 2026-12-15 · finding · T-11/F-25: how much of the increment difference is GOES-19. At 00Z 1 Sep
(GSI vs JEDI-from-GSI increments, same background), split into the GOES-19 view (lon 235–335E,
|lat| ≤ 60; 24% of the area) and the rest:

| field, levels | diff/GSI RMS in box | outside | share of diff variance in box |
|---|---|---|---|
| u, 0–39 | 0.21 | 0.18 | 0.33 |
| u, 40–89 | 0.25 | 0.15 | 0.47 |
| u, 90–126 | 0.23 | 0.18 | 0.33 |
| T, 0–39 | 0.35 | 0.27 | 0.43 |
| T, 40–89 | 0.12 | 0.09 | 0.44 |

(v is like u.) The box holds 33–48% of the difference variance, against 24% of the area, most at
levels 40–89 where the AMVs are. So GOES-19 is a real part of the wind increment difference, but the
difference outside its view (15–18% of the increment) remains. T-11 stays open after F-25 is fixed;
the remaining candidates are JEDI's convergence and the gsibec vs GSI B path (F-24).

**F-29** 2026-12-15 · finding · T-11: no sign in observation space that JEDI's analysis is weaker or
unconverged. RMS O-A ÷ RMS O-F (each system over its own used obs, from the saved 'obs' stats), at 00Z
1 Sep and 00Z 2 Sep, GSI | JEDI from GSI | B × 0.85 twin:
t 120 0.776|0.779|0.807 and 0.756|0.761|0.790; t 133 0.728|0.726|0.737; q 120 0.714|0.716|0.749;
ps 181 0.810|0.807|0.822; u 220 0.713|0.715|0.737; u 233 0.851|0.849|0.857; u 245 0.811|0.806|0.823;
u 290 0.624|0.609|0.647.
JEDI from GSI draws to the obs as closely as GSI (within about ±0.01, and slightly closer for ASCAT
and some AMVs), while the B twin, a known slightly weaker analysis, is consistently 0.01–0.04 looser.
So JEDI's 50-iteration minimisation, though its gradient norm is only reduced to 1.5e-3 (F-20), fits
the obs as well as GSI's. Its increments differ in structure, not in overall strength. That points
away from convergence and towards the B path (F-24: sf/vp → u/v, TLNMC, balance), plus F-25
(GOES-19). Caveat: own-used samples, not matched (245 differs by the GOES-19 winds). A single-obs
test of B in both systems would settle it; needs the user's OK.

**F-30** 2026-12-15 · finding · T-11: the wind increment difference is not a balance or partition
difference. At 00Z 1 Sep (GSI vs JEDI-from-GSI increments, Gaussian grid, |lat| < 80, finite
differences), the difference is about the same fraction of the increment for vorticity and for
divergence: levels 0–39 0.20 / 0.29, 40–89 0.20 / 0.21, 90–126 0.21 / 0.23. The ratio of divergence to
vorticity in the increment is the same in both systems (0.59 vs 0.59 and 0.60 vs 0.60 below level 40;
3.20 vs 3.26 in levels 0–39). A difference in TLNMC, the sf/vp → u/v conversion or the balance
operators would change that ratio; it doesn't. With F-29 (JEDI draws to the obs as strongly as GSI),
this points to differences in which obs are assimilated, rather than in B: F-25 (GOES-19 winds, about
33–48% of the difference variance in their view) and F-26 (thinning keeps different Himawari, Meteosat
and ASCAT reports, worldwide). Suggested next step, for the user: fix F-25, then rerun one JEDI-from-GSI
analysis with the thinned types restricted to the reports GSI used (or GSI's thinning turned off in
both) to see how much of the remaining difference goes away; a single-obs B test is now lower priority.

**E-3** 2026-12-15 · experiment · The Sep 2026 C192 set was stopped at the user's request, to restart
with the fixes: GSI and both twins at 18Z 5 Sep, JEDI at 00Z 5 Sep. Their crontab lines and the
hourly check were removed (crontab backup `conv_C192_202609/track/crontab.before_stop`); no jobs were
queued. Statistics and the page (published through 3 Sep) are kept.

**F-31** 2026-12-15 · finding · Corrects F-25's cause. GSI did not read the glopara convinfo: the
analysis used the generated `global-workflow_conv_cmp/parm/conv_3dfgat/convinfo` (log line
`CONVINFO=.../parm/conv_3dfgat/convinfo`), which already drops the GOES-19 (273) rows as D-4 asked. But
in GSI's `read_satwnd.f90` matching loop, a convinfo row whose subtype ends in 0 (here 270, GOES-16)
also matches every subtype in its decade (271–279) that has no row of its own. So GOES-19 (273) winds
fell onto the GOES-16 rows (iuse 1) and were assimilated; their diag subtype is 270 because that is the
matched row. Fix: add explicit 273 rows with iuse −1 for types 245/246/247 (keeps the 270 rows for real
GOES-16 data in other periods).
GSI has no GOES-19-specific code: the GOES-R QC in `read_satwnd.f90` is chosen by BUFR subset and
applies to GOES-16/17/18/19 alike (QI < 85 and expected-error checks, pct1 range, obs error halved for
istype 15–20), with sattab entries shared through the `goes(20)` SAID list; `setupw.f90` has nothing
satellite-specific. So GOES-19 was treated exactly as GOES-16 (and GOES-18) would be.

**F-32** 2026-12-15 · finding · Thinning rules, GSI vs JEDI (for F-26):
- GSI (`read_satwnd.f90` for AMVs, `read_prepbufr.F90` for ASCAT 290; boxes from `convthin*.f90`):
  only reports that passed the reader QC (qm < 4) are thinned. Boxes: rmesh km on GSI's thinning grid,
  pmesh hPa layers, and, when ptime > 0, time bins of ptime hours across the 6 h window. In each box
  the report with the lowest crit1 is kept (the distance-to-centre term is commented out):
  crit1 = |time − analysis time|/6 h + 0.5, plus for Meteosat (243/253/254) 4·(1 − QI/100)·3.33, and
  for GOES 245/246 a QI and expected-error term (they have ithin 0, so unused). Himawari (242/250/252)
  and ASCAT have no QI term: GSI keeps the report closest to the analysis time. Ties keep the first one
  read.
- JEDI (Gaussian Thinning, `obs prior filters`, after the reader-QC equivalents): Himawari and Meteosat
  at 200 km, 100 hPa, 2 h bins, per ObsType, with priority `qiWithoutForecast` (the highest QI is
  kept). ASCAT: 75 km, no priority or time bins. Without a priority (and between equal priorities) UFO
  keeps the report nearest the bin centre (not checked in the UFO source yet).
- So the rules differ: (1) Himawari: GSI keeps the report nearest the analysis time, JEDI the highest
  QI (the template comment "preferring high quality index" is wrong for these types). (2) Meteosat:
  GSI scores time + QI, JEDI QI only. (3) ASCAT: GSI time, JEDI nearest the bin centre. (4) The bin
  grids are built differently (GSI's lat bands and lon counts vs UFO's reduced grid), so bin edges
  differ even at the same mesh. The time bins agree (both [−3,−1), [−1,1), [1,3] h).

**F-33** 2026-12-15 · finding · JEDI's cycling is slower because of job count, not compute. Median
over the Sep cycles (sacct): GSI's analysis is one job, `gdas_anal`, 4.5 min on 9 nodes (~40
node-min), with a 1.7 min queue wait. JEDI's is four jobs in sequence: atmanlinit 0.7 min (3 nodes),
atmanlvar 3.6 min (12 nodes, 3.3 min wait), atmanlfv3inc 0.7 min (2 nodes) and atmanlfinal 1.4 min
(1 node): about 6.4 min of run time and ~48 node-min. Each step also waits for the next rocotorun
(crontab every 5 min), so the chain adds roughly three extra polls (~7–8 min on average) per cycle.
Forecasts are identical (4.1–4.2 min). Over 20 cycles JEDI fell about 3 cycles behind GSI.

**D-16** 2026-12-15 · decision (user) · Keep the current thinning in both systems for now (F-26,
F-32); the user will discuss with a colleague how JEDI's thinning should relate to GSI's. See T-18.

**T-18** 2026-12-15 · to-do · Resolve the thinning differences for Himawari (242/250/252), Meteosat
(243/253/254) and ASCAT (290), after the user's discussion with a colleague. F-32 has the rules in each
system; the variable assimilated is the wind components u, v (IODA `windEastward`/`windNorthward`; GSI
`uv`), from the satellites' speed and direction.

**D-17** 2026-12-15 · decision (user) · Assimilate GOES-19 AMVs in both systems, with one GDASApp
template shared by all GOES satellites. Done in `global-workflow_conv_cmp`:
- `sorc/gdas.cd/parm/jcb-gdas/observations/atmosphere/retrieval_amv_abi_goes.yaml.j2` holds the body
  (the old GOES-18 file, which was identical to GOES-16's; GOES-17's lacked the 3D-FGAT block).
  `retrieval_amv_abi_goes-{16,17,18,19}.yaml.j2` are now one-line `{% include %}`s of it. All four
  render identically to the old GOES-18 template (jinja2 test). Its satellite-ID filters already cover
  250–299. Old files saved in the session scratchpad (`goes_templates_before/`).
- `sorc/gdas.cd/parm/atm/atm_obs_list_no_sats.yaml.j2`: added `retrieval_amv_abi_goes-19`.
- `parm/conv_3dfgat/convinfo`: added explicit uv 245/246/247 subtype 273 rows (copies of the 272 rows,
  iuse 1), so GOES-19 no longer depends on the 270 group match (F-31).
GOES-19 IODA exists for all 20 cycles. Supersedes the GOES-19 part of D-4; T-2 still covers the other
newer satellites.

**D-18** 2026-12-15 · decision (user) · Run `rocotorun` every minute (was 5) for these experiments, to
cut the waits between tasks (F-33). The job grouping is left to the global-workflow team: draft issue
in `gsi_jedi_tracking/drafts/gw_issue_atmanl_job_grouping.md` (T-20).

**E-4** 2026-12-15 · experiment · Sep 2026 C192 set restarted from the cold start (18Z 31 Aug) with
D-17 and D-18, same four experiments and EXPDIRs. The first run is kept: `COMROOT_run1/`, rocoto
databases `*.db.run1`, statistics `track/stats_run1/`, page `track/index_run1.html` (crontab backup
`track/crontab.before_restart`). stage_ic jobs queued for all four at about 14:25 UTC.

**T-19** 2026-12-15 · to-do · Apply the shared GOES template (D-17) to the user's other branch; ask the
user how to set this up now that the experiments have started.

**T-20** 2026-12-15 · to-do · The user to review and file the draft global-workflow issue on grouping
the JEDI analysis jobs.

**D-19** 2026-12-15 · decision (user) · The drift twins are not rerun: the first run's results (F-21,
F-27, in `track/stats_run1/`) answer the chaos-growth question. Both twins were stopped minutes after
E-4 (crontab lines removed, backup `track/crontab.before_twinstop`; their first forecast jobs
cancelled) and removed from `track/settings.yaml` (backup `settings.yaml.pre_twinstop`). The restarted
set is GSI (with JEDI from GSI) and JEDI only.

**E-5** 2026-12-15 · experiment · Run 1 of the Sep 2026 C192 set is documented as a reference for
drift between parallel cycling runs: `conv_C192_202609/track_run1/README.md` (set-up, how the twins
were made, results by day, known issues, files). It has its own tracking folder (`track_run1/`,
settings pointing at `COMROOT_run1/`; JEDI's 00Z 5 Sep cycle collected there) and its own private page,
https://claude.ai/artifact/7svZGc6i6yq1SakfVZuM7N. At 00Z 5 Sep the RMS difference from GSI is: JEDI T
0.751 K, u 1.84 m/s; round-off twin 0.613, 1.52; B × 0.85 twin 0.710, 1.73. JEDI is 5–7% above the
B twin in every variable.

**D-20** 2026-12-15 · decision (user) · Tracking page: the initial and final objective functions are now
separate charts (each with its own scale), and the "total/read in" obs counts are removed everywhere
(top chart, overview table, per-variable chart, per-type panel and table, notes), since GSI counts
after its thinning and JEDI before, so the totals are not comparable. `page.html` (backup in the session
scratchpad). Run 1's page republished; run 2's page picks it up when it is first built.

**D-21** 2026-12-15 · decision (user) · Tracking page layout for readability (`page.html`; backup
`page.html.pre_layout` in the session scratchpad): fixed 2- or 3-column rows so similar charts line up;
the top row is initial and final objective function and number assimilated; the observation charts are
the count (full width), then mean O−F beside mean O−A, then RMS O−F beside RMS O−A; the matched-obs
section is the count (full width), then ratio beside mean difference. The increment and effective
increment are now separate figures with the same layout (mean, RMS, largest magnitude; mean and RMS
profiles) and shared scales, replacing the combined dashed/solid charts. Narrow charts label dates as
"1 Sep". Run 1's page republished.

**D-22** 2026-12-15 · decision (user) · Monitor run 2 as it cycles and fix serious errors (like the
run 1 GOES-19 problem) immediately instead of running the experiment out. New `check_run.py STATS_DIR
[--all]` compares JEDI from GSI with GSI (same background) for each obs type's used count (SERIOUS if one
system uses fewer than half as many, with at least 300 used), total used and cost (SERIOUS beyond 10%),
and O-F RMS (WARN beyond 25%); for JEDI vs GSI it does the same count checks and warns when O-F RMS
drift is beyond ×1.15. On run 1 (`track_run1/stats --all`) it flags the GOES 245/246/247 counts from
06Z 1 Sep onwards, and outside those only Himawari 242 counts (WARN) and one initial-cost flag. An
hourly session check (cron, until the session closes) runs it, pauses the experiments on a new serious
problem, and fixes and restarts them.

**D-23** 2026-12-15 · decision (user) · Branch strategy. Work is layered as topic branches (one per
upstream PR) → integration ("trained", develop + topics) → comparison (+ comparison-only commits), in
g-w, GDASApp and GSI. GDASApp branches stay on NOAA-EMC (its CI fails on forks); g-w and GSI use the
`mine` forks. The GSI station-ID change is comparison-only. The four GDASApp training PRs are #2332,
#2333, #2336 and #2337 (all draft). Atmospheric 3DVar-FGAT is to be submitted to GDASApp develop as a
new PR, which the g-w cycling PR depends on. `STRATEGY.md` gives the rules, and `stack.yaml` lists the
branches, PRs, dependencies, the work still to be sorted into its layer, and what each experiment
used. Nothing in git has been changed yet.

**D-24** 2026-12-15 · decision (user) · 3DVar-FGAT goes to GDASApp develop as its own PR, as an option
(DO_FGAT, default off), and includes the `get values: time interpolation: linear` block. Without that
block oops uses the background nearest in time; GSI interpolates linearly. Built locally as
`feature/atm_3dfgat` in a new clone, gerrit-hera/GDASApp_topics (based on develop 80f3c872; staged, not
committed). The block is a shared `model/atmosphere/atmosphere_obs_get_values.yaml.j2`, included at the
end of every atmosphere obs template; it can't go in `observations/atmosphere`, where the
`all_observations` test would treat it as an observer. Also added `atmosphere_3dfgat_outer_loop_2`,
since develop defaults to 2 outer loops. Tests (jcb, GDASApp client test config): with FGAT off the
3DVar render is identical to develop's (observers compared by name); with it on, 3D-FGAT has linear
time interpolation in all 67 observers and 2 outer loops; background staging gives 2 files off and 8 on.
The user also wants the JEDI-from-GSI change (with NO_SATS) as its own g-w branch and PR; the proposed
split of g-w 10cacbaca is in stack.yaml.

**D-25** 2026-12-15 · decision (user) · `feature/atm_3dfgat` committed (219288d5) and pushed to
NOAA-EMC/GDASApp; opened as draft PR #2365, "Add atmospheric 3DVar-FGAT as an option".

**D-26** 2026-12-15 · decision (user) · FGAT_FINAL_EVAL goes with JEDI from GSI. Built locally (not
pushed):
- jcb-algorithms `feature/fgat_final_evaluation` (6bf9124): one line in `3dfgat.yaml.j2`. oops on GDASApp
  develop already supports "fgat final evaluation".
- GDASApp `feature/jedi_from_gsi` (d1a0f2dd), based on 90e64216, the GDASApp commit g-w develop pins:
  - `atm_obs_list_no_sats.yaml.j2`, now built when rendered from `atm_obs_list.yaml.j2` by dropping radiance,
    GNSS-RO and ozone entries, so it follows the obs PRs without its own edits. Checked with wxflow: on
    develop's list it drops `radiance_atms_n20`; on `feature/testconv`'s list it gives run 2's hand-written
    list, minus GOES-19.
  - the `fgat_final_evaluation` key.
- g-w `feature/jedi_from_gsi` (57706969a, on develop 4c514f0ea): DO_JEDI_COMPARE, NO_SATS and
  FGAT_FINAL_EVAL from 10cacbaca. Every added line is identical to the tested branch. create_experiment
  and setup_workflow on C96_atm3DVar give 32 tasks with the options off and 34 with them on.
- `DO_FGAT` and BKG_TSTEP stay out of this branch; they are a planned g-w companion of GDASApp #2365.

**D-27** 2026-12-15 · decision (user) · Pushed and opened as draft PRs: NOAA-EMC/jcb-algorithms#24 (fgat
final evaluation), NOAA-EMC/GDASApp#2366 (no-sats obs list + fgat_final_evaluation key), and
NOAA-EMC/global-workflow#5504 from `mine` (JEDI analysis in a GSI experiment: DO_JEDI_COMPARE, NO_SATS,
FGAT_FINAL_EVAL). They are cross-linked. #5504 has no associated issue yet; the g-w template expects one.

**D-28** 2026-12-15 · decision (user) · global-workflow#5504 now resolves the user's existing issue
NOAA-EMC/global-workflow#5494 ("Add option to call JEDI from cycling GSI experiment"). The drafted issue
was not needed (kept as `drafts/gw_issue_jedi_from_gsi.unused.md`).

**D-29** 2026-12-15 · decision (user) · jcb-algorithms#24 CI needs a branch with the same name in
NOAA-EMC/jcb. Created `feature/fgat_final_evaluation` there, identical to jcb develop (93fa13cd); no PR.
The "JCB Client Integration Tests" check then passed on rerun. Delete the jcb branch after #24 merges.

**F-34** 2026-12-15 · finding · The larger JEDI O-A for T and q (e.g. 00Z 1 Sep, all types: T 0.945 vs 0.883 K,
q 1.295 vs 1.022 g/kg) comes entirely from land 2 m T and q (types 181, 187). For these, JEDI's reported
O-A equals its O-F exactly (ratio 1.000), in both JEDI runs and in run 1; all other types agree with GSI
(F-29).
- The cause is a diagnostic one. JEDI's nonlinear 2 m operator reads the model 2 m fields
  (tmp2m/spfh2m). Its linear operator maps to the air_temperature and humidity increments. So the
  obs are assimilated, but the 2 m fields are not analysis variables and the final H(x) reads them
  unchanged.
- GSI, with `hofx_2m_sfcfile`, adds the lowest-level T and q increments to its 2 m guess in
  `update_guess` (`gsd_update_t2m`, `gsd_update_q2`) before computing O-A.
- Test (`diagnostics/t2m_oa_test.py`, JEDI-from-GSI obs, 00Z 1 Sep and 00Z 2 Sep): O-A estimated as
  O-F minus the lowest-level increment interpolated to the obs. With GSI's increment it reproduces
  GSI's own ratios (0.766/0.642/0.535/0.435 vs 0.773/0.678/0.518/0.422 for T181/T187/q181/q187), which
  checks the method. With JEDI's increment it gives the same within 0.01 (00Z 1 Sep:
  0.764/0.644/0.537/0.440; 00Z 2 Sep: 0.802/0.659/0.603/0.494 vs GSI-incr 0.803/0.659/0.598/0.484).
- So JEDI's analysis fits the 2 m obs as closely as GSI's. Only the reported O-A, the page's O-A
  totals for T and q, and JEDI's final objective function (whose 2 m Jo is evaluated on the unchanged
  2 m fields) are affected.

**T-21** 2026-12-15 · to-do · Decide how to handle F-34 (user). Options: (a) in tracking, replace JEDI's
2 m O-A with the GSI-style estimate (O-F minus the lowest-level increment), labelled as such; (b) leave
JEDI's O-A as reported but exclude 181/187 T/q from the O-A comparisons and totals on the page; (c) on
the JEDI side, update the 2 m fields with the lowest-level increments before the final evaluation, as
GSI does (needs fv3-jedi/UFO work, so an upstream issue).

**D-30** 2026-12-15 · decision (user) · For F-34, option (b): the page leaves land 2 m T and q (181, 187) out of
O-A (totals, time series and per-type panels) for every experiment, with a note; O-F and counts still
include them. `page.html` (`NO_OA` in `combine`; backup in the session scratchpad).

**F-35** 2026-12-15 · finding · check_run.py flagged 12Z 3 Sep: JEDI-from-GSI initial objective function 12%
below GSI's (330,169 vs 373,437; run 1 had the same flag at the same cycle, with identical GSI numbers).
It isn't a run 2 fault: that cycle's dump has an unusual surge of radiosonde data. Sonde T used: GSI
120,239 and JEDI 146,460, against about 71–74k at every other 12Z cycle (q 120: 54,483 vs 67,891, against
about 30k). GSI's initial J terms jump (temperature 164k vs 117–137k at other 12Z cycles; humidity 33k vs
about 20k; wind 539k vs 386–469k), while JEDI's adpupa Jo is 123,862 for 526,868 obs. The two systems
keep different numbers of the extra reports, and GSI's normalised departures for them are larger.
Experiments not paused. Likely duplicate or high-resolution sonde reports; see T-22.

**T-22** 2026-12-15 · to-do · Look at the 12Z 3 Sep sonde surge (F-35): which stations and report types
are extra in the dump, whether they are duplicates (TAC vs BUFR, or repeated launches), and how GSI's
and JEDI's duplicate handling and QC treat them, since the counts differ by about 26k.

**D-31** 2026-12-15 · decision (user) · Move the unsorted fixes into their PRs and push (user: "no need to show
me the diff"). GDASApp #2336 → b656594f: shared `retrieval_amv_abi_goes.yaml.j2` (the goes-16 body without
the FGAT block), goes-16/17/18/19 include it, goes-19 added to `atm_obs_list` after goes-18; closes **T-19**.
#2333 → 66687041: `water_vapor_mixing_ratio_wrt_moist_air_at_2m` in `_sfcDA_vars` and io name `spfh2m`.
#2337 → b2778e35: `min_exclusive: true` on the 273 K skin temperature Bounds Check (GSI `read_prepbufr.F90`
skips `tsavg <= 273`); replied to the Copilot comment. The UFO stopgap filters were already absent from all
topic branches; #2332 and #2333 PR bodies now say they need ufo#4555 (not in GDASApp develop's ufo pin
ac180da1). GDASApp a62e3a60 (dropsonde removal, aircraft VarBC off, aircraft inflation) was not moved: it
contradicts the PR descriptions, so it waits for the user (see stack.yaml `unsorted`).

**D-32** 2026-12-15 · decision · g-w FGAT companion (`gw-atm-3dfgat`): branch `feature/atm_3dfgat` pushed to
ClaraDraper-NOAA/global-workflow (a125b4b72 on develop 61839900e): `DO_FGAT` (default NO) in
`config.atmanl.j2`, and `BKG_TSTEP` PT3H when `DO_FGAT` in `atm_analysis.py`. No PR yet: GDASApp #2365
cannot be rebased onto g-w's GDASApp pin 90e64216 (`atm_det_stage_bkg.yaml.j2` and
`atmosphere_jcb_keys.yaml.j2` don't exist there), so the PR waits until #2365 merges and g-w updates its
GDASApp hash. Checks at end of day: all 8 PRs (GDASApp 2332/2333/2336/2337/2365/2366, jcb-algorithms 24,
g-w 5504) are drafts, all automatic checks pass, no merge conflicts. Hand-off written in HANDOFF.md.

**E-6** 2026-12-16 · experiment · Run 2 finished (00Z 1 Sep to 18Z 5 Sep; GSI, JEDI from GSI, JEDI). No failed
jobs; JEDI-vs-GSI no drift warnings; the only SERIOUS check_run flag was F-35. The user then asked to extend
it by 5 days: IODA obs for 00Z 6 Sep to 18Z 10 Sep made with make_ioda.sh (obsForge ad34ebc9, same build;
job 29216145, all 20 cycles completed; same 30 files per cycle, counts like the earlier days) into
`conv_inputs/OBSFORGE`. Both EXPDIRs extended to 18Z 10 Sep (XML `gdas` cycledef and config.base EDATE;
`.pre_extend` copies), cycling on from the 18Z 5 Sep forecasts. Tracking `last_cycle` → 2026091018 and its
crontab line re-added (`crontab.before_extend`).

**D-33** 2026-12-16 · decision (user) · Summary statistics from rstprod observations (counts, costs, RMS) may be
public; the observations themselves may not. The ledger and this repository were pushed to the public
GitHub repository on that basis. Added `make_page.py` (the page from saved statistics only; Python 3 and
PyYAML, no netCDF4 or rstprod group, so it runs off Ursa; `track.py` now imports its page code from it),
`pack_stats.sh` and PAGE.md (how to make the page on Ursa or on another machine, with a prompt for Claude).
make_page.py gives the same index.html as `track.py --page`.

**F-36** 2026-12-16 · finding · Answers most of T-22 (F-35, 12Z 3 Sep). At that cycle about half of the
radiosonde stations reported their profile twice: 276 stations have two reports at 500 hPa, against 2 at
12Z 2 Sep, so the dump has 148,609 sonde T (type 120) against 74,617. Within that, 23,832 groups of
reports have the same lat/lon/pressure, and 23,799 of them also have the same value and time: exact
duplicates. GSI rejects one of each pair. Its duplicate check in setupt (lat/lon/pressure match for
non-surface types) keeps only the report closest to the analysis time, because the comparison sets
`l_closeobs=.true.` (MATCH_GSI_JEDI, config.anal). 26,403 of GSI's 28,370 rejected sonde T are in these
groups; the rest are ordinary QC (prep QC 13–15, gross check). The diags give these use = −1 with prep QC 2
and setup QC 0. JEDI has no duplicate check across reports for T/q/winds (filter_sonde_ps.py only does
ps, D-9), so it assimilates both copies: about 24k T and 26k wind levels at double weight. Not the HD-raob
rule (GSI found 0 HD stations). The near-duplicates that are left (second reports with different
positions or levels) are kept by both systems. Still open from F-35: why JEDI-from-GSI's initial cost is
12% *below* GSI's, given that JEDI has more obs. Only this cycle in 1–6 Sep has the surge. Possible
fix: a duplicate filter for prepbufr_adpupa in JEDI (UFO thinning by station/pressure/time, or extend
filter_sonde_ps.py to T/q/uv). That's a design choice for the user.

**D-34** 2026-12-16 · decision (user) · Publish the page automatically, so it keeps updating without
Claude: GitHub Pages from the `gh-pages` branch of ClaraDraper-NOAA/gsi_jedi_tracking. `publish_pages.sh
TRACK_DIR` runs from the crontab line after `track.py`, and pushes only when the page changes. A new
`pages: true` setting makes `track.py --cron` add the script to the line. conv_C192_202609 is at
https://claradraper-noaa.github.io/gsi_jedi_tracking/conv_C192_202609/ (crontab backup
`track/crontab.before_pages`; settings backup `settings.yaml.pre_pages`). The claude.ai page stays as
it is, updated only by Claude.

**D-35** 2026-12-16 · decision (user) · Duplicate sonde reports (F-36, 12Z 3 Sep): ignore them for now. If
another cycle (a different day) has the same surge of duplicated profiles, fix it by extending
`filter_sonde_ps.py` (the D-9 script run after obsForge) to remove the duplicate T/q/uv reports as GSI
does with `l_closeobs`, rather than adding a UFO filter. Closes T-22, except that the 12% initial-cost
difference at that cycle is still unexplained (it's left as it is).

**E-7** 2026-12-17 · experiment · Run 2, extended (E-6), finished: all 40 cycles (00Z 1 Sep to 18Z 10 Sep) for
GSI, JEDI from GSI and JEDI. No failed jobs. The new IODA obs (6–10 Sep) gave counts like 1–5 Sep, and the
systems agreed. JEDI vs GSI had no drift warnings at any cycle. The only check_run SERIOUS flag in the
whole run is 12Z 3 Sep (F-35, F-36, D-35); the WARNs are the known Himawari 242 counts. The tracking
crontab line removed itself after the last cycle; the final page is on GitHub Pages and claude.ai.

**F-37** 2026-12-17 · finding · Ship/buoy (180) T, run 2: JEDI uses about 260 fewer per cycle than GSI (about
1,200 against 1,470, 18%, steady in every cycle; JEDI from GSI the same, so it is QC, not the background).
q and ps differ by only about 1%. At 00Z 6 Sep, matching reports by station, position and time: 333 that
GSI used were rejected by JEDI (all prepbufr QM 2), and 124 that JEDI used were not used by GSI.
- 255 have flag 17 (diffref) from the `Difference Check` in `prepbufr_sfcshp.yaml.j2`, which rejects T and
  Tv where |MetaData/pressure − GeoVaLs/air_pressure_at_surface| > 10 hPa. In global GSI (setupt.f90) the
  10 hPa test applies only with `twodvar_regional`; otherwise an obs below the model surface is kept with
  its error inflated (rlow/ramp), and rejected only if more than 4 model levels away (drpx). The rejected
  reports are coastal (Italian buoys 61002xx, the German Bight and Elbe, the Mediterranean, Norway), where
  the C192 surface is raised by land. Stations with a diffref rejection account for 244 of the 210-report
  net gap at that cycle (the remainder is offset by reports JEDI uses and GSI does not).
- 78 have Tv flag 16 (thinned): `Temporal Thinning` keeps one report per station ID in the window. GSI
  (`l_closeobs`) removes duplicates only at the same position, so it keeps a moving ship's reports at
  different positions, or a second report at the same time. Mostly this changes which report is kept
  rather than the count (per station, the net count difference is 1 for 259 stations, −1 for 53).

**T-23** 2026-12-17 · to-do · Ship/buoy T (F-37): decide whether JEDI should follow global GSI, i.e. drop or
widen the 10 hPa `Difference Check` for T in `prepbufr_sfcshp.yaml.j2` and inflate the error below the
model surface instead, and whether ship T thinning should be by station and position, as GSI's is. For
the user to decide.

**F-38** 2026-12-17 · finding · GSI obs errors for the ship T that JEDI's 10 hPa check rejects (F-37, 00Z 6 Sep,
255 reports): all have input error 2.5 K, but in GSI's final error 234 have 1e10 K (the `drpx` term in
setupt.f90) and the other 21 have 20 to 39 K (the below-surface ramp). Together they contribute 0.0% of the
type-180 T Jo and of the summed 1/error², so they have no effect on GSI's analysis; GSI keeps
Analysis_Use_Flag = 1 for them, which is why they count as "used". For comparison, the ship T used by both
systems have a median final error of 2.9 K. So the F-37 count gap is bookkeeping, not a difference in the
analysis. The tracker's GSI "used" counts (Analysis_Use_Flag) include such zero-weight obs (248 of the 1,471
GSI-used type-180 T at that cycle have final error > 100 K). The 77 thinned reports are not like this: they
have ordinary errors (median 2.8 K) and 11% of the type-180 T Jo.

**F-39** 2026-12-17 · finding · Sonde O-F and O-A spike at 06Z 8 Sep (T O-F 2.7 K, q 4.2 g/kg, against about
1.2 and 1.0 usually; O-A barely lower), in all three experiments alike. It is one station: 60096 (Dakhla,
23.7N 16.0W), 88% of the type-120 T and 94% of the q sum of squared O-F; without it the cycle's RMS is
0.9 K and 1.0 g/kg. It reported two ascents. The first (about 04:35Z) is a short profile from the
surface to 851 hPa with impossible values between 940 and 990 hPa (T up to 364 K, q up to 50 g/kg); the
second (about 05:10Z) is normal (O-F RMS 1.6 K). Both systems rejected the worst levels by the gross check
but used the rest of the first ascent with inflated errors (5–9 K): GSI 29 T levels with |O-F| > 10 K,
JEDI from GSI 29 (22 Tv, 7 T). They were not fitted (O-A still 30–38 K), but GSI's analysis has a +2 to +4 K
T increment in the lowest 16 levels at the station. Not a GSI/JEDI difference: the same data error in both.
