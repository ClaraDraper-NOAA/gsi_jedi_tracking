# Known differences between GSI and JEDI

Differences between GSI and JEDI that remain in these comparisons (the experiments as set up here)
and that the user has said are OK, so that they are not rediscovered and re-investigated each time.
Check here before investigating a mismatch.

Differences that still need looking into are to-dos in the ledger, not entries here.

Only differences that affect these experiments belong here. Differences that the set-up removes (e.g.
the GSI fork's station-ID matching, or the `MATCH_GSI_JEDI` settings) don't; the ledger records those
(D-7). Unlike [LEDGER.md](LEDGER.md), entries here are edited to stay current; the ledger holds the
history and evidence (F-, D-, E-, T- numbers). IDs are not reused.

**Entries need the user's approval.** Add new entries with "proposed" in the Approved column; only the
user changes it to "yes". Until then, treat a proposed entry as a lead, not as known.

| ID | Difference | Notes | Approved |
|---|---|---|---|
| K-3 | South Pole radiosondes: GSI rejects them (a GSI bug), JEDI keeps them | Not to be reproduced in JEDI | yes |
| K-17 | Horizontal interpolation for H(x): JEDI interpolates from the native cubed-sphere grid, GSI from its intermediate Gaussian analysis grid, so H(x) differs slightly | Small differences on the same background are expected (ledger F-12, D-10). GSI's route is two steps (the model remaps cube to Gaussian, then GSI interpolates bilinearly), which smooths the background, so GSI's RMS O-F is lower by about 0.3–2% (2 m T up to 2%, upper air 0.3–1.1% at C192) without being more accurate; light smoothing of the cube field removes the gap (F-15, F-16). Accepted by the user 2026-12-14. Larger differences from terrain adjustment, near-surface wind scaling or vertical interpolation are not covered by this, and are to be fixed (T-14) | yes |
