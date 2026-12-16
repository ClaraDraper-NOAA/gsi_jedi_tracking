#!/usr/bin/env python3
"""
Track GSI and JEDI conventional obs experiments: save statistics for each cycle, and make a web page.

    track.py settings.yaml            save statistics for any new cycles, and update the page. Once
                                      the last cycle is saved, remove the --cron line from the crontab
    track.py settings.yaml --page     only update the page
    track.py settings.yaml --cron     print the crontab line to run this every 30 minutes
    track.py settings.yaml --day      print the last day that all of the experiments have completed

It must run regularly during an experiment, as the workflow deletes most of the files it needs after
24 hours of cycling. Cycles are re-read if their files are replaced (e.g., when a cycle is rerun).
"""
import argparse
import datetime as dt
import fcntl
import gzip
import json
import re
import shutil
import subprocess
import sys
import tarfile
import time
from html import escape
from os import chmod, replace, umask
from pathlib import Path

import netCDF4 as nc
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
MIN_AGE = 180   # seconds since a file was written, to avoid reading partly written files

# JEDI variable names
JEDI_VARS = {'airTemperature': 't', 'virtualTemperature': 't', 'airTemperatureAt2M': 't',
             'specificHumidity': 'q', 'specificHumidityAt2M': 'q', 'stationPressure': 'ps',
             'windEastward': 'u', 'windNorthward': 'v'}
JEDI_SCALE = {'t': 1., 'q': 1000., 'ps': 0.01, 'u': 1., 'v': 1.}   # to K, g/kg, hPa, m/s
GSI_SCALE = {'t': 1., 'q': 1000., 'ps': 1., 'u': 1., 'v': 1.}
ANL_VARS = {'t': 'tmp', 'q': 'spfh', 'u': 'ugrd', 'v': 'vgrd'}
INC_VARS = {'t': ('T_inc', 1.), 'q': ('sphum_inc', 1000.), 'u': ('u_inc', 1.), 'v': ('v_inc', 1.)}


# ---- Observations ----

class ObsStats:
    """Sums for each variable and report type: total, then [n, sum, sum of squares] for O-F and O-A"""

    def __init__(self):
        self.stats = {}

    def _entry(self, var, typ):
        return self.stats.setdefault(f'{var}|{int(typ)}', {'total': 0, 'used': 0, 'of': [0, 0., 0.],
                                                           'oa': [0, 0., 0.]})

    def count(self, var, types, used):
        for typ in np.unique(types):
            entry = self._entry(var, typ)
            entry['total'] += int((types == typ).sum())
            entry['used'] += int((types[used] == typ).sum())

    def departures(self, name, var, types, dep):
        ok = np.isfinite(dep)
        for typ in np.unique(types[ok]):
            x = dep[ok & (types == typ)]
            sums = self._entry(var, typ)[name]
            sums[0] += int(x.size)
            sums[1] += float(x.sum())
            sums[2] += float((x**2).sum())


def filled(variable):
    return np.ma.filled(np.ma.asarray(variable[:], dtype=float), np.nan)


def gsi_obs(tar_path):
    """Statistics from cnvstat.tar. O-A is only available if it has the analysis (anl) diags."""
    out, have_oa = ObsStats(), False
    with tarfile.open(tar_path) as tar:
        for member in tar.getmembers():
            match = re.match(r'(?:\./)?diag_conv_(ps|t|q|uv)_(ges|anl)\.', member.name)
            if not match:
                continue
            kind, loop = match.groups()
            data = tar.extractfile(member).read()
            data = gzip.decompress(data) if member.name.endswith('.gz') else data
            with nc.Dataset('gsi', memory=data) as ds:
                types = np.asarray(ds['Observation_Type'][:]).astype(int)
                used = np.asarray(ds['Analysis_Use_Flag'][:]) == 1
                for var in ('u', 'v') if kind == 'uv' else (kind,):
                    name = f'{var}_Obs_Minus_Forecast_adjusted' if kind == 'uv' \
                        else 'Obs_Minus_Forecast_adjusted'
                    if loop == 'ges':
                        out.count(var, types, used)
                    dep = filled(ds[name])[used] * GSI_SCALE[var]
                    out.departures('of' if loop == 'ges' else 'oa', var, types[used], dep)
            have_oa = have_oa or loop == 'anl'
    return out.stats, have_oa


def jedi_obs(tar_path, have_oa):
    out = ObsStats()
    with tarfile.open(tar_path) as tar:
        for member in tar:
            if not member.name.endswith('.nc'):
                continue
            with nc.Dataset('jedi', memory=tar.extractfile(member).read()) as ds:
                if 'hofx0' not in ds.groups:
                    continue
                names = {}
                for name in ds['hofx0'].variables:
                    if name in JEDI_VARS:
                        names.setdefault(JEDI_VARS[name], []).append(name)
                for var, jedi_names in names.items():
                    jedi_obs_var(ds, var, jedi_names, out, have_oa)
    return out.stats


def jedi_obs_var(ds, var, names, out, have_oa):
    """One variable in a JEDI file. For t, there can be two (airTemperature and virtualTemperature)"""
    types = ds['ObsType']
    type_name = next((n for n in names if n in types.variables), None) or \
        ('pressure' if 'pressure' in types.variables else next(iter(types.variables)))
    types = np.ma.filled(np.ma.asarray(types[type_name][:]), -1).astype(int)
    present = np.zeros(types.size, bool)
    used = np.zeros(types.size, bool)
    dep = {'of': np.full(types.size, np.nan), 'oa': np.full(types.size, np.nan)}
    for name in names:
        used_here = np.ma.filled(ds['EffectiveQC0'][name][:], 1) == 0
        # Derived variables have no ObsValue
        present |= used_here
        if name in ds['ObsValue'].variables:
            present |= np.isfinite(filled(ds['ObsValue'][name]))
        used |= used_here
        for key, group in (('of', 'ombg'), ('oa', 'oman')):
            dep[key][used_here] = filled(ds[group][name])[used_here]
    out.count(var, types[present], used[present])
    out.departures('of', var, types[used], dep['of'][used] * JEDI_SCALE[var])
    if have_oa:
        out.departures('oa', var, types[used], dep['oa'][used] * JEDI_SCALE[var])


# ---- O-F on the observations that both experiments assimilated ----
# Each report is matched to the reference's (GSI's) by station ID, type, position, time and (above the
# surface) pressure, as in conv_3dfgat/compare/tools/compare.py. Repeats of a key are paired in order of
# the observed value.

SURFACE_TYPES = lambda typ: ((typ >= 180) & (typ < 200)) | ((typ >= 280) & (typ < 300))
SATWIND_TYPES = lambda typ: (typ >= 240) & (typ <= 260)
JEDI_ORDER = {'t': ['virtualTemperature', 'airTemperature', 'airTemperatureAt2M'],
              'q': ['specificHumidity', 'specificHumidityAt2M'], 'ps': ['stationPressure'],
              'uv': ['windEastward']}


def match_keys(var, sid, typ, lat, lon, pres, hours, value):
    """Keys to match reports between systems. pres in hPa, hours from the analysis time"""
    import pandas as pd
    typ = typ.astype(int)
    # JEDI has one ID for 130, and none for AMVs or ASCAT (290)
    sid = np.where(np.isin(typ, [130, 230, 290]) | SATWIND_TYPES(typ), '', sid)
    hours = np.round(np.round(hours * 60) / 60, 3)
    key = pd.Series(sid).str.cat([pd.Series(typ.astype(str)), pd.Series(np.round(lat, 2).astype(str)),
                                  pd.Series((np.round(lon % 360, 2) % 360).astype(str)),
                                  pd.Series(np.where(SATWIND_TYPES(typ), '', hours.astype(str)))], sep='|')
    if var != 'ps':
        key = key.where(SURFACE_TYPES(typ), key + '|' + pd.Series(np.round(pres, 1).astype(str)))
    frame = pd.DataFrame({'key': key, 'value': value})
    return key, frame.sort_values('value').groupby('key').cumcount().sort_index().to_numpy()


def sid_strings(chars):
    return np.array([b''.join(x).decode(errors='ignore').strip() for x in np.ma.filled(chars, b' ')])


def gsi_records(tar_path):
    """{var: DataFrame(key, n, typ, used, of)}, from the background (ges) diags"""
    import pandas as pd
    out = {}
    with tarfile.open(tar_path) as tar:
        for member in tar.getmembers():
            match = re.match(r'(?:\./)?diag_conv_(ps|t|q|uv)_ges\.', member.name)
            if not match:
                continue
            kind = match.group(1)
            data = tar.extractfile(member).read()
            data = gzip.decompress(data) if member.name.endswith('.gz') else data
            with nc.Dataset('gsi', memory=data) as ds:
                if ds.dimensions['nobs'].size == 0:
                    continue
                g = lambda n: filled(ds[n])
                o1 = g('u_Observation' if kind == 'uv' else 'Observation')
                frame = pd.DataFrame({'sid': sid_strings(ds['Station_ID'][:]), 'typ': g('Observation_Type'),
                                      'lat': g('Latitude'), 'lon': g('Longitude'), 'p': g('Pressure'),
                                      'hours': g('Time'), 'o1': o1,
                                      'used': np.asarray(ds['Analysis_Use_Flag'][:]) == 1})
                if kind == 'uv':
                    frame['of_u'] = g('u_Obs_Minus_Forecast_adjusted')
                    frame['of_v'] = g('v_Obs_Minus_Forecast_adjusted')
                else:
                    frame[f'of_{kind}'] = g('Obs_Minus_Forecast_adjusted') * GSI_SCALE[kind]
            out.setdefault(kind, []).append(frame)
    result = {}
    for kind, frames in out.items():
        frame = pd.concat(frames, ignore_index=True)
        # the same report can be in the diags of several PEs
        frame = frame.drop_duplicates(['sid', 'typ', 'lat', 'lon', 'p', 'hours', 'o1'], ignore_index=True)
        scale = 100. if kind == 'ps' else 1.    # sort on the same units as JEDI
        frame['key'], frame['n'] = match_keys(kind, frame.sid.to_numpy(), frame.typ.to_numpy(),
                                              frame.lat.to_numpy(), frame.lon.to_numpy(), frame.p.to_numpy(),
                                              frame.hours.to_numpy(), frame.o1.to_numpy() * scale)
        result[kind] = frame
    return result


def jedi_records(tar_path, cycle):
    """{var: DataFrame(key, n, typ, used, of)}, using the background QC (EffectiveQC0) as for O-F"""
    import pandas as pd
    t0 = cycle.replace(tzinfo=dt.timezone.utc).timestamp()
    out = {}
    with tarfile.open(tar_path) as tar:
        for member in tar:
            if not member.name.endswith('.nc'):
                continue
            with nc.Dataset('jedi', memory=tar.extractfile(member).read()) as ds:
                if 'hofx0' not in ds.groups:
                    continue
                meta = ds['MetaData']
                for kind, names in JEDI_ORDER.items():
                    names = [n for n in names if n in ds['hofx0'].variables]
                    if not names:
                        continue
                    tname = next((n for n in names if n in ds['ObsType'].variables), None) or \
                        next(t for t in ('windEastward', 'stationPressure', 'pressure')
                             if t in ds['ObsType'].variables)
                    size = ds['ObsType'][tname].size
                    sid = np.array([str(x).strip() for x in meta['stationIdentification'][:]]) \
                        if 'stationIdentification' in meta.variables else np.full(size, '')
                    pres = filled(meta['pressure']) / 100. if 'pressure' in meta.variables else np.full(size, np.nan)
                    frame = pd.DataFrame({'typ': np.ma.filled(ds['ObsType'][tname][:], -1).astype(float),
                                          'used': False})
                    # T: virtual where it was used, otherwise sensible; one per report
                    o1, of = np.full(size, np.nan), np.full(size, np.nan)
                    for name in names:
                        used_here = (np.ma.filled(ds['EffectiveQC0'][name][:], 1) == 0) & ~frame.used.to_numpy()
                        # for uv, order repeats by u as in gsi_records
                        if name in ds['ObsValue'].variables and not (kind == 'uv' and name != 'windEastward'):
                            value = filled(ds['ObsValue'][name])
                            o1 = np.where(np.isnan(o1) | used_here, value, o1)
                        of = np.where(used_here, filled(ds['ombg'][name]), of)
                        frame['used'] = frame.used.to_numpy() | used_here
                    if kind == 'uv':
                        frame['used'] &= np.ma.filled(ds['EffectiveQC0']['windNorthward'][:], 1) == 0
                        frame['of_u'] = filled(ds['ombg']['windEastward'])
                        frame['of_v'] = filled(ds['ombg']['windNorthward'])
                    else:
                        frame[f'of_{kind}'] = of * JEDI_SCALE[kind]
                    frame['key'], frame['n'] = match_keys(
                        kind, sid, frame.typ.to_numpy(), filled(meta['latitude']), filled(meta['longitude']),
                        pres, (filled(meta['dateTime']) - t0) / 3600., o1)
                    out.setdefault(kind, []).append(frame)
    return {kind: pd.concat(frames, ignore_index=True) for kind, frames in out.items()}


def matched_obs(own, reference):
    """
    For each variable and report type: n, and [sum, sum of squares] of O-F for this experiment ('of')
    and for the reference ('ref'), over the reports that both assimilated.
    """
    stats = {}
    for kind, frame in own.items():
        if kind not in reference:
            continue
        ref = reference[kind]
        both = frame[frame.used].merge(ref[ref.used], on=['key', 'n'], suffixes=('', '_ref'))
        for var in ('u', 'v') if kind == 'uv' else (kind,):
            a, b = both[f'of_{var}'].to_numpy(), both[f'of_{var}_ref'].to_numpy()
            ok = np.isfinite(a) & np.isfinite(b)
            for typ in np.unique(both.typ_ref.to_numpy()[ok]):
                sel = ok & (both.typ_ref.to_numpy() == typ)
                stats[f'{var}|{int(typ)}'] = {'n': int(sel.sum()),
                                              'of': [float(a[sel].sum()), float((a[sel]**2).sum())],
                                              'ref': [float(b[sel].sum()), float((b[sel]**2).sum())]}
    return stats


_RECORDS = {}


def records(exp, path, cycle):
    """Matching records for one file, kept while the file is unchanged"""
    key = (str(path), path.stat().st_mtime)
    if key not in _RECORDS:
        _RECORDS.clear() if len(_RECORDS) > 4 else None
        _RECORDS[key] = gsi_records(path) if exp['system'] == 'gsi' else jedi_records(path, cycle)
    return _RECORDS[key]


# ---- Objective function ----

def gsi_cost(path):
    """From gsistat. GSI's J is halved, to be the same as JEDI's"""
    first = last = None
    terms = []
    lines = path.read_text(errors='replace').splitlines()
    for i, line in enumerate(lines):
        if 'cost,grad,step,b,step?' in line:
            words = line.split('=')[1].split()
            last = (int(words[1]), float(words[2]) / 2)
            first = first or last
        elif line.startswith(' J= '):
            # Contributions from each term. The first is Jb
            terms = line.split()[1:]
    if not last:
        return None
    return {'initial': first[1], 'final': last[1], 'iterations': last[0],
            'jb': float(terms[0]) / 2 if terms else None}


def jedi_cost(path):
    values = {}
    for line in path.read_text(errors='replace').splitlines():
        match = re.search(r'Quadratic cost function: (\w+)\s*\(\s*(\d+)\) = (\S+)', line)
        if match:
            values[match.group(1), int(match.group(2))] = float(match.group(3))
    if ('J', 0) not in values:
        return None
    n = max(i for name, i in values if name == 'J')
    return {'initial': values['J', 0], 'final': values['J', n], 'iterations': n,
            'jb': values.get(('Jb', n))}


# ---- Increments ----

def field_stats(get_level, get_ps, lats, nlev):
    """Area-weighted mean and RMS, and the largest magnitude, by model level and overall"""
    weight = np.cos(np.deg2rad(lats))
    weight = weight / weight.sum()

    def stats(x):
        return (float(weight @ x.mean(1)), float(weight @ (x**2).mean(1)), float(abs(x).max()))

    out = {}
    for var, (_, scale) in INC_VARS.items():
        mean, square, largest = zip(*(stats(get_level(var, k) * scale) for k in range(nlev)))
        out[var] = {'mean': float(np.mean(mean)), 'rms': float(np.sqrt(np.mean(square))),
                    'max': max(largest), 'lev_mean': [float(f'{x:.4g}') for x in mean],
                    'lev_rms': [float(f'{x**0.5:.4g}') for x in square]}
    mean, square, largest = stats(get_ps())
    out['ps'] = {'mean': mean, 'rms': square**0.5, 'max': largest}
    return out


def read_level(ds, name, k):
    v = ds[name]
    return np.asarray(v[0, k] if v.ndim == 4 else v[k], dtype=float)


def increments(path, minus=None):
    """Statistics for the increments, or for their difference from the increments in minus"""
    signs = [(nc.Dataset(path), 1.)] + ([(nc.Dataset(minus), -1.)] if minus else [])
    first = signs[0][0]
    lats = np.asarray(first['lat'][:])
    nlev = first['T_inc'].shape[-3]

    def level(name, k):
        return sum(sign * read_level(ds, name, k) for ds, sign in signs)

    try:
        if minus and not np.allclose(lats, signs[1][0]['lat'][:], atol=1e-3):
            raise ValueError('the grids differ')
        return field_stats(lambda var, k: level(INC_VARS[var][0], k),
                           lambda: 0.01 * sum(level('delp_inc', k) for k in range(nlev)),
                           lats, nlev)
    finally:
        for ds, _ in signs:
            ds.close()


def analysis_difference(path, minus):
    """Statistics for the difference between two analyses"""
    with nc.Dataset(path) as a, nc.Dataset(minus) as b:
        lats = np.asarray(a['grid_yt'][:])
        if not np.allclose(lats, b['grid_yt'][:], atol=1e-3):
            raise ValueError('the grids differ')
        return field_stats(lambda var, k: read_level(a, ANL_VARS[var], k)
                           - read_level(b, ANL_VARS[var], k),
                           lambda: 0.01 * (np.asarray(a['pressfc'][0], dtype=float)
                                           - np.asarray(b['pressfc'][0], dtype=float)),
                           lats, a['tmp'].shape[1])


def effective_files(exp, cycle):
    """
    Files for the effective increment: the model state at the start of the forecast, and the
    background. Not the analysis file, as the workflow makes that by adding the increment to the
    background. There is no forecast from atmos_jedi.
    """
    run = exp.get('run', 'gdas')

    def path(time, hour):
        return Path(exp['path']) / f'{run}.{time:%Y%m%d}' / f'{time:%H}' / 'model' / 'atmos' / \
            'history' / f'{run}.t{time:%H}z.atm.f{hour:03d}.nc'

    return path(cycle, 0), path(cycle - dt.timedelta(hours=6), 6)


# ---- Saving the statistics ----

def ready(path):
    return path.exists() and time.time() - path.stat().st_mtime > MIN_AGE


def difference_files(exp, reference, cycle):
    """
    Files to compare to the reference (GSI), and whether they are analyses or increments. For
    atmos_jedi, the backgrounds are the same as GSI's, so the increments are compared.
    """
    run = exp.get('run', 'gdas')

    def path(root, anl, name):
        return Path(root) / f'{run}.{cycle:%Y%m%d}' / f'{cycle:%H}' / 'analysis' / anl / \
            f'{run}.t{cycle:%H}z.{name}'

    anl = exp.get('analysis', 'atmos')
    if anl != 'atmos':
        name = 'increment.atm.i006.nc'
        return increments, path(exp['path'], anl, name), path(exp['path'], 'atmos', name)
    name = 'analysis.atm.a006.nc'
    return analysis_difference, path(exp['path'], anl, name), path(reference['path'], anl, name)


def collect_cycle(exp, reference, cycle, stats_path):
    """Save the statistics for one cycle. Each section is (re)read if its file is new."""
    saved = json.loads(stats_path.read_text()) if stats_path.exists() else {}
    com = Path(exp['path'])
    run = exp.get('run', 'gdas')
    anl = com / f'{run}.{cycle:%Y%m%d}' / f'{cycle:%H}' / 'analysis' / exp.get('analysis', 'atmos')
    prefix = f'{run}.t{cycle:%H}z.'
    jedi_log = com / 'logs' / f'{cycle:%Y%m%d%H}' / f'{run}_atmanlvar.log'
    if exp['system'] == 'gsi':
        files = {'obs': anl / f'{prefix}cnvstat.tar', 'cost': anl / f'{prefix}gsistat.txt'}
    else:
        files = {'obs': anl / f'{prefix}atmos_analysis.ioda_hofx.tar.gz', 'cost': jedi_log}
    files['inc'] = anl / f'{prefix}increment.atm.i006.nc'

    changed = []
    for section, path in files.items():
        if not ready(path):
            continue
        mtime = path.stat().st_mtime
        if saved.get('mtime', {}).get(section) == mtime:
            continue
        try:
            if section == 'obs' and exp['system'] == 'gsi':
                saved['obs'], saved['have_oa'] = gsi_obs(path)
            elif section == 'obs':
                # JEDI only calculates H(x) at the observation times if set to (FGAT_FINAL_EVAL)
                have_oa = jedi_log.exists() and 'FGAT final evaluation: background trajectory' in \
                    jedi_log.read_text(errors='replace')
                saved['obs'], saved['have_oa'] = jedi_obs(path, have_oa), have_oa
            elif section == 'cost':
                cost = gsi_cost(path) if exp['system'] == 'gsi' else jedi_cost(path)
                if cost is None:    # the job hasn't got that far, or failed
                    continue
                saved['cost'] = cost
            else:
                saved['inc'] = increments(path)
        except Exception as error:   # carry on with the other files
            print(f'WARNING: could not read {path}: {error!r}', file=sys.stderr)
            continue
        saved.setdefault('mtime', {})[section] = mtime
        changed.append(section)
    if exp is not reference:
        ref_obs = Path(reference['path']) / f'{run}.{cycle:%Y%m%d}' / f'{cycle:%H}' / 'analysis' / \
            reference.get('analysis', 'atmos') / f'{prefix}cnvstat.tar'
        if ready(files['obs']) and ready(ref_obs):
            mtime = [files['obs'].stat().st_mtime, ref_obs.stat().st_mtime]
            if saved.get('mtime', {}).get('matched') != mtime:
                try:
                    saved['matched'] = matched_obs(records(exp, files['obs'], cycle),
                                                   records(reference, ref_obs, cycle))
                    saved.setdefault('mtime', {})['matched'] = mtime
                    changed.append('matched')
                except Exception as error:
                    print(f'WARNING: could not match {files["obs"]} to {ref_obs}: {error!r}',
                          file=sys.stderr)
        function, path, minus = difference_files(exp, reference, cycle)
        if ready(path) and ready(minus):
            mtime = [path.stat().st_mtime, minus.stat().st_mtime]
            if saved.get('mtime', {}).get('diff') != mtime:
                try:
                    saved['diff'] = function(path, minus)
                    saved.setdefault('mtime', {})['diff'] = mtime
                    changed.append('diff')
                except Exception as error:
                    print(f'WARNING: could not compare {path} and {minus}: {error!r}',
                          file=sys.stderr)
    if exp.get('analysis', 'atmos') == 'atmos':
        # The forecast files are only kept for a day or so
        start, background = effective_files(exp, cycle)
        if ready(start) and ready(background):
            mtime = [start.stat().st_mtime, background.stat().st_mtime]
            if saved.get('mtime', {}).get('eff') != mtime:
                try:
                    saved['eff'] = analysis_difference(start, background)
                    saved.setdefault('mtime', {})['eff'] = mtime
                    changed.append('eff')
                except Exception as error:
                    print(f'WARNING: could not compare {start} and {background}: {error!r}',
                          file=sys.stderr)
    if changed:
        temporary = stats_path.with_suffix('.tmp')
        temporary.write_text(json.dumps(saved))
        replace(temporary, stats_path)
        print(f"{exp['label']} {cycle:%Y%m%d%H}: saved {', '.join(changed)}", flush=True)


# ---- Web page ----

def level_pressures():
    """Nominal pressure (hPa) of the 127 model levels, from the top"""
    return [float(x) for x in (HERE / 'levels.txt').read_text().split()]


def make_page(settings, cycles, out_dir):
    exps = []
    for exp in settings['experiments']:
        data = {}
        for cycle in cycles:
            path = stats_file(out_dir, exp, cycle)
            if path.exists():
                data[f'{cycle:%Y%m%d%H}'] = json.loads(path.read_text())
                data[f'{cycle:%Y%m%d%H}'].pop('mtime', None)
        exps.append({'label': exp['label'], 'system': exp['system'], 'data': data})
    page = {'title': settings['title'], 'made': f'{dt.datetime.now(dt.timezone.utc):%H:%M UTC %d %b %Y}',
            'cycles': [f'{c:%Y%m%d%H}' for c in cycles], 'exps': exps, 'levels': level_pressures()}
    text = json.dumps(page, separators=(',', ':')).replace('</', '<\\/')
    html = (HERE / 'page.html').read_text().replace('/*DATA*/null', text)
    html = html.replace('/*TITLE*/', escape(settings['title']))
    temporary = out_dir / 'index.tmp'
    temporary.write_text(html)
    replace(temporary, out_dir / 'index.html')
    print(out_dir / 'index.html')


def stats_file(out_dir, exp, cycle):
    name = re.sub(r'\W+', '_', exp['label'].lower())
    return out_dir / 'stats' / name / f'{cycle:%Y%m%d%H}.json'


def private_dir(path, group):
    path.mkdir(parents=True, exist_ok=True)
    if group:
        shutil.chown(path, group=group)
    chmod(path, 0o2750)


def to_cycle(value):
    return dt.datetime.strptime(str(value), '%Y%m%d%H')


def all_cycles(settings):
    cycle = to_cycle(settings['first_cycle'])
    cycles = []
    while cycle <= to_cycle(settings['last_cycle']):
        cycles.append(cycle)
        cycle += dt.timedelta(hours=6)
    return cycles


def last_day(settings, out_dir):
    """Last day for which all of the experiments have saved statistics for 18Z"""
    last = 'none'
    for cycle in all_cycles(settings):
        if cycle.hour != 18:
            continue
        complete = []
        for i, exp in enumerate(settings['experiments']):
            path = stats_file(out_dir, exp, cycle)
            saved = json.loads(path.read_text()) if path.exists() else {}
            complete.append(all(x in saved for x in ('obs', 'inc') + (('diff',) if i else ())))
        if all(complete):
            last = f'{cycle:%Y%m%d}'
    return last


def finished(settings, out_dir):
    """Whether all of the statistics are saved for the last cycle of every experiment"""
    cycle = to_cycle(settings['last_cycle'])
    for i, exp in enumerate(settings['experiments']):
        expected = {'obs', 'cost', 'inc'}
        if i:
            expected.add('diff')
        if exp.get('analysis', 'atmos') == 'atmos':
            expected.add('eff')
        path = stats_file(out_dir, exp, cycle)
        if not path.exists() or not expected <= set(json.loads(path.read_text())):
            return False
    return True


def remove_from_crontab(settings_path, out_dir):
    """Remove the crontab line that runs this script for these settings, and the comment above it"""
    old = subprocess.run(['crontab', '-l'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if old.returncode:
        print(f'WARNING: could not read the crontab: {old.stderr.strip()}', file=sys.stderr)
        return
    keep, removed = [], []
    for line in old.stdout.splitlines():
        if not line.lstrip().startswith('#') and 'track.py' in line and str(settings_path) in line:
            removed.append(line)
            if keep and keep[-1].lstrip().startswith('#') and 'tracking' in keep[-1]:
                removed.insert(0, keep.pop())
            continue
        keep.append(line)
    if not removed:
        return
    backup = out_dir / 'crontab.before_removal'
    backup.write_text(old.stdout)
    subprocess.run(['crontab', '-'], input='\n'.join(keep) + '\n', text=True, check=True)
    print('All cycles saved: removed from the crontab (the old one is in '
          f'{backup}):\n' + '\n'.join(removed), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('settings', type=Path)
    parser.add_argument('--page', action='store_true')
    parser.add_argument('--cron', action='store_true')
    parser.add_argument('--day', action='store_true')
    args = parser.parse_args()
    settings = yaml.safe_load(args.settings.read_text())
    out_dir = Path(settings['output'])
    if args.cron:
        print(f"*/30 * * * * {sys.executable} {Path(__file__).resolve()} {args.settings.resolve()}"
              f" >> {out_dir}/track.log 2>&1")
        return

    if args.day:
        print(last_day(settings, out_dir))
        return

    # The obs are restricted, so keep the statistics restricted too
    umask(0o027)
    group = settings.get('group')
    private_dir(out_dir, group)
    lock = open(out_dir / '.lock', 'w')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print('Already running')
        return

    cycles = all_cycles(settings)
    if not args.page:
        for exp in settings['experiments']:
            for cycle in cycles:
                path = stats_file(out_dir, exp, cycle)
                for directory in (path.parent.parent, path.parent):
                    private_dir(directory, group)
                collect_cycle(exp, settings['experiments'][0], cycle, path)
    make_page(settings, cycles, out_dir)
    if not args.page and finished(settings, out_dir):
        remove_from_crontab(args.settings.resolve(), out_dir)


if __name__ == '__main__':
    main()
