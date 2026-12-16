#!/usr/bin/env python3
"""
T-15 test for upper-air obs: from the same forecast, compute H(x) two ways and compare the RMS O-F.
  GSI route:  the model's Gaussian-grid history (atm.fHHH.nc), bilinear in index space.
  JEDI route: the model's cubed-sphere history (csg_atm.fHHH.nc), barycentric in triangles of the
              native points (as oops::UnstructuredInterpolator).
Both then: linear in time between the backgrounds at -3, 0, +3 h, and linear in ln p between the model
layer pressures (Phillips formula, as GSI and vader). The vertical levels are the same in both.

usage: upper_interp_test.py HISTORY_DIR PREFIX OBS_DIR CYCLE(YYYYMMDDHH)
  SMOOTH=w (env): before interpolating, mix each cube point with weight w of the mean of its 8 nearest
  neighbours. Prints aggregate statistics only.
"""
import datetime as dt
import os
import sys
from pathlib import Path

import netCDF4 as nc
import numpy as np
from scipy.spatial import ConvexHull, cKDTree

hist, prefix, obsdir, cycle = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
cyc = dt.datetime.strptime(cycle, '%Y%m%d%H').replace(tzinfo=dt.timezone.utc)
SMOOTH = float(os.environ.get('SMOOTH', '0'))
HOURS = (3, 6, 9)
KAP = 287.05 / 1004.6
OBS = {  # (file, obs types, variables)
    'aircraft': (f'gdas.t{cyc:%H}z.prepbufr_aircraft.nc', None, ['airTemperature', 'windEastward']),
    'radiosonde': (f'gdas.t{cyc:%H}z.prepbufr_adpupa.nc', None, ['airTemperature', 'windEastward']),
    'AMV GOES-18': (f'gdas.t{cyc:%H}z.retrieval_amv_abi_goes-18.nc', None, ['windEastward']),
    'AMV Himawari-9': (f'gdas.t{cyc:%H}z.retrieval_amv_ahi_h9.nc', None, ['windEastward']),
    'AMV Meteosat': (f'gdas.t{cyc:%H}z.retrieval_amv_seviri_m10.nc', None, ['windEastward']),
}


def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)


def arr(ds, name):
    return np.squeeze(np.ma.filled(ds[name][:].astype(np.float64), np.nan))


# ---- observations ----
def load_obs():
    out = []
    for label, (fname, _, variables) in OBS.items():
        path = obsdir / fname
        if not path.exists():
            continue
        with nc.Dataset(path) as d:
            g = lambda grp, n: np.ma.filled(d[grp][n][:].astype(float), np.nan) if n in d[grp].variables else None
            lat, lon = g('MetaData', 'latitude'), g('MetaData', 'longitude') % 360
            p = g('MetaData', 'pressure')
            hrs = (g('MetaData', 'dateTime') - cyc.timestamp()) / 3600.
            for v in variables:
                if v not in d['ObsValue'].variables:
                    continue
                o = g('ObsValue', v)
                qm = g('QualityMarker', v) if 'QualityMarker' in d.groups and v in d['QualityMarker'].variables \
                    else np.zeros_like(o)
                o2 = g('ObsValue', 'windNorthward') if v == 'windEastward' else None
                ok = np.isfinite(o) & np.isfinite(p) & (qm <= 3) & (np.abs(hrs) <= 3) & (p > 10000) & (p < 100000)
                if o2 is not None:
                    ok &= np.isfinite(o2)
                if ok.sum() > 30000:     # a random sample, to limit memory
                    keep = np.zeros_like(ok)
                    keep[np.random.default_rng(1).choice(np.flatnonzero(ok), 30000, replace=False)] = True
                    ok = keep
                out.append(dict(label=label, var='t' if v == 'airTemperature' else 'uv', lat=lat[ok], lon=lon[ok],
                                p=p[ok], hrs=hrs[ok], o=o[ok], o2=None if o2 is None else o2[ok]))
    return out


obs = load_obs()
LAT = np.concatenate([x['lat'] for x in obs])
LON = np.concatenate([x['lon'] for x in obs])
HRS = np.concatenate([x['hrs'] for x in obs])
PRS = np.concatenate([x['p'] for x in obs])
print({x['label'] + ' ' + x['var']: x['lat'].size for x in obs})


def time_weights(h):
    w = np.zeros((h.size, 3))
    t = np.clip(h + 3, 0, 6)
    i = np.minimum((t // 3).astype(int), 1)
    f = (t - 3 * i) / 3
    w[np.arange(h.size), i] = 1 - f
    w[np.arange(h.size), i + 1] = f
    return w


TW = time_weights(HRS)


# ---- horizontal stencils: (index into the flattened horizontal grid, weights) ----
def gaussian_stencil(glat, glon):
    order = np.argsort(glat)       # index of the k-th smallest latitude
    slat = glat[order]
    x = (LON - glon[0]) / (glon[1] - glon[0])
    i0 = np.floor(x).astype(int) % glon.size
    i1 = (i0 + 1) % glon.size
    fx = x - np.floor(x)
    j0 = np.clip(np.searchsorted(slat, LAT) - 1, 0, slat.size - 2)
    fy = np.clip((LAT - slat[j0]) / (slat[j0 + 1] - slat[j0]), 0, 1)
    r0, r1 = order[j0], order[j0 + 1]
    nx = glon.size
    idx = np.stack([r0 * nx + i0, r0 * nx + i1, r1 * nx + i0, r1 * nx + i1], 1)
    w = np.stack([(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy], 1)
    return idx, w


def cube_stencil(P):
    hull = ConvexHull(P)
    tri = hull.simplices
    vt = [[] for _ in range(P.shape[0])]
    for k, t in enumerate(tri):
        for v in t:
            vt[v].append(k)
    Q = xyz(LAT, LON)
    _, near = cKDTree(P).query(Q, k=4)
    W = np.full((Q.shape[0], 3), np.nan)
    I = np.zeros((Q.shape[0], 3), int)
    for n in range(Q.shape[0]):
        q, found = Q[n], False
        for v in near[n]:
            for k in vt[v]:
                a, b, c = P[tri[k]]
                nrm = np.cross(b - a, c - a)
                t = np.dot(nrm, a) / np.dot(nrm, q)
                if t <= 0:
                    continue
                v0, v1, v2 = b - a, c - a, t * q - a
                d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
                den = d00 * d11 - d01 * d01
                wb, wc = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
                if min(1 - wb - wc, wb, wc) >= -1e-9:
                    W[n], I[n], found = (1 - wb - wc, wb, wc), tri[k], True
                    break
            if found:
                break
    return I, W


def columns(route):
    """Time-interpolated columns at the obs: dict of (nlev, nobs) for tmp, ugrd, vgrd, and layer pressure"""
    out = None
    nb = None
    for k, h in enumerate(HOURS):
        f = hist / f'{prefix}.{"csg_atm" if route == "cube" else "atm"}.f{h:03d}.nc'
        with nc.Dataset(f) as d:
            if k == 0:
                if route == 'cube':
                    P = xyz(arr(d, 'lat').ravel(), arr(d, 'lon').ravel())
                    idx, w = cube_stencil(P)
                    if SMOOTH:
                        _, nb = cKDTree(P).query(P, k=9)
                else:
                    idx, w = gaussian_stencil(arr(d, 'grid_yt'), arr(d, 'grid_xt'))
            fields = {}
            for name in ('tmp', 'ugrd', 'vgrd', 'dpres'):
                a = arr(d, name)
                a = np.moveaxis(a, -3, 0).reshape(a.shape[-3], -1) if route == 'cube' else a.reshape(a.shape[0], -1)
                fields[name] = a
            ps = arr(d, 'pressfc').ravel()
            ptop = float(np.atleast_1d(d.getncattr('ak'))[0])    # Pa
        if nb is not None:
            for name in fields:
                for lev in range(fields[name].shape[0]):
                    f0 = fields[name][lev]
                    fields[name][lev] = (1 - SMOOTH) * f0 + SMOOTH * f0[nb[:, 1:]].mean(1)
            ps = (1 - SMOOTH) * ps + SMOOTH * ps[nb[:, 1:]].mean(1)
        # layer pressures (Pa), top to bottom, from the interfaces: model top plus the layers above
        pint = ptop + np.concatenate([np.zeros((1, ps.size)), np.cumsum(fields['dpres'], 0)], 0)
        a, b = pint[:-1], pint[1:]
        b1 = KAP + 1
        play = ((b ** b1 - a ** b1) / (b1 * (b - a))) ** (1 / KAP)
        cols = {'tmp': fields['tmp'], 'ugrd': fields['ugrd'], 'vgrd': fields['vgrd'], 'lnp': np.log(play)}
        at = {n: (c[:, idx] * w[None]).sum(2) * TW[None, :, k] for n, c in cols.items()}
        out = at if out is None else {n: out[n] + at[n] for n in out}
    return out


def vertical(col, lnp_obs):
    lnp = col['lnp']                   # (nlev, nobs), increasing downward
    assert np.isfinite(lnp).all(), 'non-finite layer pressure'
    k = np.clip((lnp < lnp_obs[None]).sum(0) - 1, 0, lnp.shape[0] - 2)
    j = np.arange(lnp_obs.size)
    f = (lnp_obs - lnp[k, j]) / (lnp[k + 1, j] - lnp[k, j])
    inside = (f >= 0) & (f <= 1)
    return {n: (1 - f) * col[n][k, j] + f * col[n][k + 1, j] for n in ('tmp', 'ugrd', 'vgrd')}, inside


lnpo = np.log(PRS)
hx = {}
for route in ('gaussian', 'cube'):
    hx[route], inside = vertical(columns(route), lnpo)
    hx[route]['inside'] = inside

start = 0
print(f'SMOOTH={SMOOTH}')
for x in obs:
    s = slice(start, start + x['lat'].size)
    start += x['lat'].size
    g, c = hx['gaussian'], hx['cube']
    ok = g['inside'][s] & c['inside'][s]
    if x['var'] == 't':
        dg, dc = x['o'] - g['tmp'][s], x['o'] - c['tmp'][s]
        sel = ok & np.isfinite(dg) & np.isfinite(dc) & (np.abs(dg) < 10) & (np.abs(dc) < 10)
        rg, rc = np.sqrt(np.mean(dg[sel] ** 2)), np.sqrt(np.mean(dc[sel] ** 2))
        hd = np.sqrt(np.mean((g['tmp'][s] - c['tmp'][s])[sel] ** 2))
    else:
        dg = np.hypot(x['o'] - g['ugrd'][s], x['o2'] - g['vgrd'][s])
        dc = np.hypot(x['o'] - c['ugrd'][s], x['o2'] - c['vgrd'][s])
        sel = ok & np.isfinite(dg) & np.isfinite(dc) & (dg < 20) & (dc < 20)
        rg, rc = np.sqrt(np.mean(dg[sel] ** 2) / 2), np.sqrt(np.mean(dc[sel] ** 2) / 2)
        hd = np.sqrt(np.mean(((g['ugrd'] - c['ugrd'])[s][sel] ** 2 + (g['vgrd'] - c['vgrd'])[s][sel] ** 2) / 2))
    print(f'{x["label"]:15s} {x["var"]:2s} n={sel.sum():7d}  RMS O-F Gaussian {rg:.4f}  cube {rc:.4f}  '
          f'ratio cube/Gaussian {rc / rg:.4f}  | RMS H(x) diff {hd:.4f}')
