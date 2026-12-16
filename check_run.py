#!/usr/bin/env python3
"""Flag serious GSI/JEDI mismatches in a tracked run, cycle by cycle.

Usage: check_run.py STATS_DIR [--all]
STATS_DIR holds gsi/, jedi_from_gsi/ and jedi/ with <cycle>.json from track.py.
Prints one line per problem; exit status 1 if any cycle has a SERIOUS problem.
By default only the latest cycle each pair has in common is checked.

Checks (JEDI from GSI vs GSI, same background, so they should agree closely):
  - an obs type used by one system (>= MIN_N) but with < COUNT_LO of that count
    in the other (the run 1 GOES-19 problem looked like this);
  - total number used differing by more than TOTAL_TOL;
  - initial or final objective function differing by more than COST_TOL;
  - O-F RMS for a type differing by more than RMS_TOL (enough obs only).
JEDI vs GSI (separate cycling): the same count checks, plus the ratio of
O-F RMS per variable, reported as drift (WARN, not SERIOUS).
"""
import json, os, sys, glob
from collections import defaultdict

MIN_N = 300        # ignore types with fewer used obs than this
COUNT_LO = 0.5     # serious if the other system uses < half as many
COUNT_WARN = 0.8
TOTAL_TOL = 0.10
COST_TOL = 0.10
RMS_TOL = 0.25
DRIFT_WARN = 1.15


def load(d, cyc):
    f = os.path.join(d, cyc + '.json')
    return json.load(open(f)) if os.path.exists(f) else None


def used(s):
    return {k: v.get('used', 0) or 0 for k, v in (s.get('obs') or {}).items()}


def rms_of(v):
    of = v.get('of')  # [n, sum, sum of squares]
    return (of[2] / of[0]) ** 0.5 if of and of[0] else None


def by_var(s):
    """Obs-weighted O-F RMS per variable."""
    acc = defaultdict(lambda: [0, 0.0])
    for k, v in (s.get('obs') or {}).items():
        of = v.get('of')
        if of and of[0]:
            a = acc[k.split('|')[0]]
            a[0] += of[0]; a[1] += of[2]
    return {k: (a[1] / a[0]) ** 0.5 for k, a in acc.items() if a[0]}


def compare(cyc, name, a, b, out, same_bkg):
    ua, ub = used(a), used(b)
    for k in sorted(set(ua) | set(ub)):
        na, nb = ua.get(k, 0), ub.get(k, 0)
        big = max(na, nb)
        if big < MIN_N:
            continue
        r = min(na, nb) / big
        who = 'GSI' if na > nb else name.split(' vs ')[0]
        if r < COUNT_LO:
            out.append(('SERIOUS', cyc, name, f'{k}: used GSI {na} vs {nb} (only {who} assimilates most of these)'))
        elif r < COUNT_WARN:
            out.append(('WARN', cyc, name, f'{k}: used GSI {na} vs {nb}'))
    ta, tb = sum(ua.values()), sum(ub.values())
    if ta and tb and abs(tb / ta - 1) > TOTAL_TOL:
        out.append(('SERIOUS' if same_bkg else 'WARN', cyc, name, f'total used GSI {ta} vs {tb} ({tb/ta-1:+.0%})'))
    if same_bkg:
        for t in ('initial', 'final'):
            ca, cb = (a.get('cost') or {}).get(t), (b.get('cost') or {}).get(t)
            if ca and cb and abs(cb / ca - 1) > COST_TOL:
                out.append(('SERIOUS', cyc, name, f'{t} cost GSI {ca:.0f} vs {cb:.0f} ({cb/ca-1:+.0%})'))
        oa, ob = a.get('obs') or {}, b.get('obs') or {}
        for k in set(oa) & set(ob):
            ra, rb = rms_of(oa[k]), rms_of(ob[k])
            if ra and rb and min(ua.get(k, 0), ub.get(k, 0)) >= MIN_N and abs(rb / ra - 1) > RMS_TOL:
                out.append(('WARN', cyc, name, f'{k}: O-F RMS GSI {ra:.3g} vs {rb:.3g}'))
    else:
        va, vb = by_var(a), by_var(b)
        for k in sorted(set(va) & set(vb)):
            if vb[k] / va[k] > DRIFT_WARN:
                out.append(('WARN', cyc, name, f'drift: {k} O-F RMS GSI {va[k]:.3g} vs JEDI {vb[k]:.3g} (x{vb[k]/va[k]:.2f})'))


def main():
    sd = sys.argv[1]
    allc = '--all' in sys.argv
    g = os.path.join(sd, 'gsi')
    cycles = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(g, '*.json')))
    out = []
    for other, name, same in (('jedi_from_gsi', 'JEDI from GSI vs GSI', True), ('jedi', 'JEDI vs GSI', False)):
        common = [c for c in cycles if (load(os.path.join(sd, other), c) or {}).get('obs')
                  and (load(g, c) or {}).get('obs')]
        for c in (common if allc else common[-1:]):
            compare(c, name, load(g, c), load(os.path.join(sd, other), c), out, same)
        if not common:
            out.append(('INFO', '-', name, 'no cycle with obs statistics in both yet'))
    for lev, c, n, m in out:
        print(f'{lev:7s} {c} {n}: {m}')
    if not out:
        print('OK: no problems found')
    sys.exit(1 if any(o[0] == 'SERIOUS' for o in out) else 0)


if __name__ == '__main__':
    main()
