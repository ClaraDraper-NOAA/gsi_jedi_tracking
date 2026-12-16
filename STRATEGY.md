# Branch strategy for the JEDI conventional-obs work

How the JEDI training, the GSI/JEDI comparison and the upstream PRs fit together across
global-workflow (g-w), GDASApp, GSI and jcb-algorithms. The live list of branches, PRs and
unfinished moves is [stack.yaml](stack.yaml); findings are in [LEDGER.md](LEDGER.md).

## The workflow

1. **Train.** JEDI learns to assimilate a new set of obs on topic branches, one per upstream PR.
2. **Integrate.** The topics are merged onto develop to give the "trained" system.
3. **Compare.** Comparison-only changes go on top, so GSI and JEDI use the same, simplified method.
   Long cycling tests run from this layer.
4. **Submit.** Alongside the testing, the topic branches are cleaned up and their PRs submitted.
   Anything learned in testing that belongs in a PR goes back into its topic branch.

## Three layers in every repository

| Layer | What it is | g-w (fork `mine`) | GDASApp (NOAA-EMC only) | GSI (fork `mine`) |
|---|---|---|---|---|
| topic | one branch per upstream PR, based on develop | the JEDI/GSI cycling PR branch | `feature/conv_*`, `feature/atm_3dfgat` | none |
| integration | develop + all topics merged | `int/conv_trained` | `feature/testconv` | develop |
| comparison | integration + comparison-only commits | `exp/conv_compare` | `feature/conv_compare` | `exp/conv_compare` |

GDASApp branches stay on NOAA-EMC because its CI fails on forks. GSI changes are only for the
comparison, so GSI has no topics. jcb-algorithms (a GDASApp submodule) gets a topic only when a
GDASApp topic needs it.

## Rules

1. **A change goes into the lowest layer it belongs to.** PR material goes into its topic branch,
   and comparison-only settings go into the comparison layer. Nothing is edited only in an
   integration branch.
2. **Integration and comparison branches are rebuilt, not edited.** Reset to develop, merge the
   topics in the order in stack.yaml, then put the comparison commits on top. Keep `git rerere` on,
   so a conflict that has been resolved once stays resolved. Rebuild when develop moves on or a topic
   changes.
3. **Commits, not patch files.** A fix first made in a test tree is committed there and moved with
   `git cherry-pick -x`, which records where it came from. Patch files don't record their base and
   break without warning.
4. **Pins follow the layers.** g-w's integration branch pins GDASApp's integration branch. Its
   comparison branch pins GDASApp's and GSI's comparison branches. A g-w topic that needs a GDASApp
   change pins that GDASApp topic until the GDASApp PR merges, then develop.
5. **Every experiment runs from clean, tagged commits.** Before a run, tag the g-w commit (e.g.
   `exp/C192_202609_run3`) and record the GDASApp and GSI hashes in stack.yaml. Before a branch an
   experiment used is rebuilt, tag its old commit so the run stays reproducible.
6. **Findings link to fixes.** A ledger entry that leads to a change names the topic or comparison
   commit that holds it. stack.yaml's `unsorted` list holds work that isn't yet in its layer, until it
   is moved.
7. **When a PR merges,** its topic is removed from stack.yaml and the integration branch shrinks
   towards develop.

## Clones

| Clone | Branch | Built | Used for |
|---|---|---|---|
| g-w topics (worktrees) | topic branches | only to test one PR | writing and tidying PRs |
| g-w trained | `int/conv_trained` | yes | training and longer JEDI tests |
| g-w compare | `exp/conv_compare` | yes | GSI vs JEDI comparisons |

global-workflow_convtest and global-workflow_convtest_samebkg hold the April 2023 runs. They stay
untouched until those results are archived, and are then retired.

## Checking the state

`gh` is logged in on Ursa, so PR states can be checked. Planned: `stack.py` with three commands:
- `status`: each topic against develop and its PR; commits in integration or comparison branches
  that aren't in any topic;
- `rebuild`: regenerate the integration and comparison branches in submodule order;
- `record`: tag an experiment and write its hashes into stack.yaml.
