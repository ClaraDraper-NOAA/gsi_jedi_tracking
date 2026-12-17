# Hand-off: state on 2026-12-15 and what to do next without Claude

Read with [stack.yaml](stack.yaml) (what is on which branch), [STRATEGY.md](STRATEGY.md) (the rules) and
the Open list in [LEDGER.md](LEDGER.md).

## 1. Pull requests

At the end of 2026-12-15 all eight PRs are **drafts**. Every automatic check passes, and none has merge
conflicts. GDASApp's Hera/Orion regression tests are run by maintainers and reported as labels
(`hera-RT-Passed`/`hera-RT-Failed`). Only #2332 and #2333 have older runs.

| PR | Branch (head) | What it does | Blocked by | Ready for your review? |
|---|---|---|---|---|
| GDASApp #2332 | feature/conv_aircraft (277f6fe0) | aircraft yaml to approximate GSI | ufo#4555 not in GDASApp's ufo pin (label DO NOT MERGE) | yes, keep the label |
| GDASApp #2333 | feature/conv_sonde_surface_v2 (66687041) | humidity for sfcshp/adpsfc, humidity and winds for sondes; 2 m q (spfh2m) | ufo#4555 (label DO NOT MERGE) | yes, keep the label |
| GDASApp #2336 | feature/conv_satwind_templates_v2 (b656594f) | satwind templates; shared GOES ABI template; GOES-19 | none | yes |
| GDASApp #2337 | feature/conv_ascat_osw_v2 (b2778e35) | ASCAT winds, MetOp BC, 273 K check as GSI | none | yes |
| GDASApp #2365 | feature/atm_3dfgat (219288d5) | 3DVar-FGAT as an option (DO_FGAT, default off) | none | yes |
| jcb-algorithms #24 | feature/fgat_final_evaluation (6bf9124) | `fgat final evaluation` key in 3dfgat.yaml.j2 | none | yes |
| GDASApp #2366 | feature/jedi_from_gsi (d1a0f2dd) | no-sats obs list; `fgat_final_evaluation` key | jcb #24 (pin bump) | yes, after #24 merges |
| g-w #5504 | feature/jedi_from_gsi on your fork (57706969a) | DO_JEDI_COMPARE, NO_SATS, FGAT_FINAL_EVAL; resolves #5494 | GDASApp #2366 (pin) | after #2366 merges |

The four obs PRs are 11 commits behind GDASApp develop, but still merge cleanly. #2366 is based on
90e64216 (g-w's GDASApp pin), not on GDASApp develop. That's on purpose, so g-w #5504 can pin it.

### Merge order and what to do after each merge

1. **jcb-algorithms #24 merges:**
   - delete the helper branch `feature/fgat_final_evaluation` in NOAA-EMC/jcb. It exists only so the
     jcb-algorithms client test can find a same-named jcb branch.
   - in GDASApp #2366, bump `parm/jcb-algorithms` to the merge commit:
     `git -C parm/jcb-algorithms checkout <merge sha>`, commit, push.
2. **GDASApp #2366 merges:** in g-w #5504, set `sorc/gdas.cd` to a GDASApp develop hash that includes
   it. Rerun `create_experiment.py` / `setup_workflow.py` on C96_atm3DVar with the options off and on,
   as in the PR's testing section. Then mark #5504 ready for review.
3. **ufo#4555 reaches GDASApp develop's ufo pin** (the pin is ac180da1 on 2026-12-15; check
   `git -C sorc/ufo log -1` in a fresh GDASApp develop): remove DO NOT MERGE from #2332 and #2333. Merge
   develop into the branch if needed, then ask for the Hera/Orion tests.
4. **GDASApp #2365 merges and g-w updates its GDASApp hash past it:** open the g-w FGAT companion PR
   from the branch that is already pushed. It holds DO_FGAT in `config.atmanl.j2` and BKG_TSTEP PT3H in
   `atm_analysis.py`:
   `gh pr create -R NOAA-EMC/global-workflow --draft --head ClaraDraper-NOAA:feature/atm_3dfgat --base develop`.
   Rebase it on develop first, and set its `sorc/gdas.cd` if g-w hasn't yet. The g-w PR template needs
   an issue, so make one first.
5. **Still to split out of the g-w bundle** (`jedi/conv_test_trained`; see stack.yaml `proposed_split`):
   - GSI diagnostic options (DIAG_ANL_LOOP, MAKE_PREPBUFR, NSST_UNCOUPLED);
   - Ursa memory for atmanlvar/atmanlfv3inc;
   - the conv_3dfgat CI cases, last, after the others.

   These are not opened yet. Each needs its own issue.

### Still needs your decision

- **GDASApp a62e3a60** (only on feature/testconv): drops dropsondes (132/232 from adpupa, 182 from
  sfcshp), turns aircraft VarBC off, and sets aircraft error inflation x1.2 (x10 for type 130 at or
  above 500 hPa). This contradicts the #2332/#2333 descriptions, so it looks comparison-only. It wasn't
  moved.
- **T-20:** file the g-w issue on atmanl job grouping. The draft is in
  [drafts/gw_issue_atmanl_job_grouping.md](drafts/gw_issue_atmanl_job_grouping.md).

## 2. Clones (all in /scratch4/BMC/gsienkf/Clara.Draper/gerrit-hera)

| Clone | Use |
|---|---|
| GDASApp_topics | GDASApp topic branches (origin NOAA-EMC; rerere on) |
| jcb-algorithms_topics | jcb-algorithms #24 |
| global-workflow_topics | g-w topics; remote `mine` = your fork. Branches feature/jedi_from_gsi (#5504) and feature/atm_3dfgat (companion) |
| global-workflow_conv_pr | tested copy of the bundle; uncommitted ufo/ioda/oops pins in sorc/gdas.cd |
| global-workflow_conv_cmp | comparison tree used by the C192 runs (jedi/conv_compare + uncommitted conv_branch_settings.patch). Don't change it while run 2 is going |
| global-workflow_convtest, _samebkg | old; never edit |

The integration and comparison branches (g-w `int/conv_trained`, `exp/conv_compare`; GDASApp
`feature/conv_compare`; GSI `exp/conv_compare`) are **planned, not built**. Before you rebuild
anything, tag the commits run 2 used: `exp/C192_202609_run2` on global-workflow_conv_cmp HEAD and
GDASApp 9ff87cac. The patch and the uncommitted GOES template aren't in any commit, so save
`git diff` from both trees next to the tag.

## 3. Run 2 (conv_C192_202609): extended to 18Z 10 Sep 2026, finished 2026-12-17 (ledger E-7)

The first 5 days (00Z 1 Sep to 18Z 5 Sep) finished on 2026-12-16. JEDI vs GSI had no drift warnings, and
the only serious check_run flag was F-35 (sonde surge at 12Z 3 Sep), which isn't a fault. The same day
the run was extended to 18Z 10 Sep, with new IODA obs for 6–10 Sep (ledger E-6). These run without
Claude:

- the rocotorun crontab lines for conv_C192_202609_gsi and _jedi run the cycles;
- the `track.py` crontab line collects the statistics every 30 minutes, and removes itself when
  18Z 10 Sep is saved for all three experiments.

When it's done, remove the two rocotorun lines. GSI runs about 6 cycles ahead of JEDI.

Commands (PY = /scratch4/BMC/gsienkf/Clara.Draper/pw/software/.miniconda3c/bin/python3, P = this repo,
T = /scratch4/BMC/gsienkf/Clara.Draper/conv_C192_202609/track):

```
$PY $P/track.py $T/settings.yaml          # collect new cycles (crontab does this)
$PY $P/track.py $T/settings.yaml --day    # last complete day
$PY $P/track.py $T/settings.yaml --page   # rebuild $T/index.html
$PY $P/check_run.py $T/stats              # serious errors (counts, cost, fit) by cycle; --all for every cycle
rocotostat -d <EXPDIR>/conv_C192_202609_gsi/conv_C192_202609_gsi.db -w <...>.xml | tail
```

**The page.** The crontab publishes it to GitHub Pages after each collection:
https://claradraper-noaa.github.io/gsi_jedi_tracking/conv_C192_202609/ (PAGE.md, section 0). The
claude.ai link (https://claude.ai/artifact/Cs82MFSADmsHWgwM4s7HPX) only updates when Claude republishes
it. PAGE.md also explains how to rebuild the page by hand, on Ursa or elsewhere.

A SERIOUS line from check_run.py on a new cycle means the two systems' counts or costs differ by more than
the thresholds (counts under half the other side's, totals or costs off by more than 10%). The GOES problem
in run 1 looked like that. Look at that cycle's per-type counts before letting it run on.

## 4. This repository

The tracking repo (ClaraDraper-NOAA/gsi_jedi_tracking) has had no commits since cbeb1f4 (T-8). Everything
since lives only in this directory:

- new: LEDGER.md, KNOWN_DIFFERENCES.md, check_run.py, stack.yaml, STRATEGY.md, HANDOFF.md, diagnostics/, drafts/;
- changed: README.md, page.html, setup_experiments.py, skill/SKILL.md, track.py.

Commit and push it when convenient.

## 5. Open ledger to-dos

See the Open list in LEDGER.md: T-2, T-4, T-5, T-6, T-7, T-8, T-11, T-18 (thinning, for you to discuss),
T-20, T-21 (page done), T-22 (sonde surge at 12Z 3 Sep). KNOWN_DIFFERENCES.md holds only entries you
approved. New differences go in the ledger as to-dos first.
