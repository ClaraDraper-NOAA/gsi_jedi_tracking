#!/usr/bin/env python3
"""
T-15 test: does the two-step GSI route (model cube -> Gaussian history, then bilinear) give a better
RMS O-F for land 2 m T than one-step barycentric interpolation from the cubed sphere (JEDI)?

usage: t2m_interp_test.py HISTORY_DIR PREFIX IODA_ADPSFC CYCLE(YYYYMMDDHH)
  HISTORY_DIR has PREFIX.sfc.f00H.nc (Gaussian) and PREFIX.csg_sfc.f00H.nc (cubed sphere), H = 3, 6, 9.
Prints aggregate statistics only.
"""
import datetime as dt
import sys
from pathlib import Path

import netCDF4 as nc
import numpy as np
from scipy.spatial import ConvexHull, cKDTree

hist, prefix, ioda, cycle = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
cyc = dt.datetime.strptime(cycle, '%Y%m%d%H').replace(tzinfo=dt.timezone.utc)
LAPSE = 0.0045
HOURS = (3, 6, 9)


def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)


def var(ds, names):
    for n in names:
        if n in ds.variables:
            return np.squeeze(np.ma.filled(ds[n][:].astype(float), np.nan))
    raise KeyError(f'none of {names} in {list(ds.variables)}')


T2M, OROG = ['tmp2m', 't2m'], ['orog', 'hgtsfc', 'zsurf']

# ---- observations: land stations, 2 m T, good QM ----
with nc.Dataset(ioda) as d:
    g = lambda grp, n: np.ma.filled(d[grp][n][:].astype(float), np.nan)
    typ = g('ObsType', 'airTemperatureAt2M')
    qm = g('QualityMarker', 'airTemperatureAt2M')
    ob = g('ObsValue', 'airTemperatureAt2M')
    lat, lon = g('MetaData', 'latitude'), g('MetaData', 'longitude') % 360
    elev = g('MetaData', 'stationElevation')
    hrs = (g('MetaData', 'dateTime') - cyc.timestamp()) / 3600.
keep = np.isin(typ, [181, 187]) & (qm <= 3) & np.isfinite(ob) & np.isfinite(elev) & (np.abs(hrs) <= 3)
lat, lon, ob, elev, hrs, typ = lat[keep], lon[keep], ob[keep], elev[keep], hrs[keep], typ[keep]
print(f'{keep.sum()} land 2 m T obs (181/187, QM<=3)')


# ---- time weights (backgrounds at -3, 0, +3 h) ----
def time_weights(h):
    w = np.zeros((h.size, 3))
    t = np.clip(h + 3, 0, 6)       # 0..6 hours from the first background
    i = np.minimum((t // 3).astype(int), 1)
    f = (t - 3 * i) / 3
    w[np.arange(h.size), i] = 1 - f
    w[np.arange(h.size), i + 1] = f
    return w


tw = time_weights(hrs)

# ---- Gaussian route: bilinear in index space (as GSI tintrp2a) ----
def gaussian():
    vals, z = [], None
    for h in HOURS:
        with nc.Dataset(hist / f'{prefix}.sfc.f{h:03d}.nc') as d:
            glat = var(d, ['grid_yt', 'lat'])
            glon = var(d, ['grid_xt', 'lon'])
            if glat.ndim == 2:
                glat, glon = glat[:, 0], glon[0, :]
            f = var(d, T2M)
            if z is None:
                z = var(d, OROG)
        vals.append(f)
    order = np.argsort(glat)
    glat = glat[order]
    vals = [v[order] for v in vals]
    z = z[order]
    dlon = glon[1] - glon[0]
    x = (lon - glon[0]) / dlon
    i0 = np.floor(x).astype(int) % glon.size
    i1 = (i0 + 1) % glon.size
    fx = x - np.floor(x)
    j0 = np.clip(np.searchsorted(glat, lat) - 1, 0, glat.size - 2)
    fy = np.clip((lat - glat[j0]) / (glat[j0 + 1] - glat[j0]), 0, 1)

    def interp(a):
        return ((1 - fx) * (1 - fy) * a[j0, i0] + fx * (1 - fy) * a[j0, i1] +
                (1 - fx) * fy * a[j0 + 1, i0] + fx * fy * a[j0 + 1, i1])
    hx = sum(tw[:, k] * interp(vals[k]) for k in range(3))
    return hx, interp(z), glat.size, glon.size


# ---- cubed-sphere route: barycentric in triangles of the native points (as oops UnstructuredInterpolator) ----
def cube():
    vals, z, clat, clon = [], None, None, None
    for h in HOURS:
        with nc.Dataset(hist / f'{prefix}.csg_sfc.f{h:03d}.nc') as d:
            if clat is None:
                clat = var(d, ['lat', 'grid_yt']).ravel()
                clon = var(d, ['lon', 'grid_xt']).ravel()
                z = var(d, OROG).ravel()
            vals.append(var(d, T2M).ravel())
    P = xyz(clat, clon)
    smooth = float(__import__('os').environ.get('SMOOTH', '0'))   # weight given to the 8 nearest neighbours
    if smooth:
        _, nb = cKDTree(P).query(P, k=9)
        vals = [(1 - smooth) * v + smooth * v[nb[:, 1:]].mean(1) for v in vals]
        z = (1 - smooth) * z + smooth * z[nb[:, 1:]].mean(1)
    hull = ConvexHull(P)
    tri = hull.simplices
    # vertex -> triangles
    vt = [[] for _ in range(P.shape[0])]
    for k, t in enumerate(tri):
        for v in t:
            vt[v].append(k)
    tree = cKDTree(P)
    Q = xyz(lat, lon)
    _, near = tree.query(Q, k=4)
    W = np.zeros((Q.shape[0], 3))
    I = np.zeros((Q.shape[0], 3), int)
    ok = np.zeros(Q.shape[0], bool)
    for n in range(Q.shape[0]):
        q = Q[n]
        for v in near[n]:
            for k in vt[v]:
                a, b, c = P[tri[k]]
                # ray from origin through q, intersect plane of triangle; barycentric on the plane
                nrm = np.cross(b - a, c - a)
                t = np.dot(nrm, a) / np.dot(nrm, q)
                if t <= 0:
                    continue
                p = t * q
                v0, v1, v2 = b - a, c - a, p - a
                d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
                d20, d21 = v2 @ v0, v2 @ v1
                den = d00 * d11 - d01 * d01
                wb = (d11 * d20 - d01 * d21) / den
                wc = (d00 * d21 - d01 * d20) / den
                wa = 1 - wb - wc
                if min(wa, wb, wc) >= -1e-9:
                    W[n], I[n], ok[n] = (wa, wb, wc), tri[k], True
                    break
            if ok[n]:
                break
    interp = lambda a: (W * a[I]).sum(1)
    hx = sum(tw[:, k] * interp(vals[k]) for k in range(3))
    return hx, interp(z), ok, clat.size


hg, zg, nlat, nlon = gaussian()
hc, zc, okc, ncube = cube()
print(f'Gaussian grid {nlon} x {nlat}; cubed sphere {ncube} points')
ok = okc & np.isfinite(hg) & np.isfinite(hc)
for name, adj in (('no terrain adjustment', False), ('obs adjusted to model terrain (4.5 K/km)', True)):
    og = ob + (LAPSE * (elev - zg) if adj else 0)
    oc = ob + (LAPSE * (elev - zc) if adj else 0)
    dg, dc = og - hg, oc - hc
    sel = ok & (np.abs(dg) < 7) & (np.abs(dc) < 7)
    if adj:
        sel &= (np.abs(elev - zg) < 300) & (np.abs(elev - zc) < 300)
    print(f'\n{name}: n={sel.sum()}')
    for t in (181, 187, None):
        s = sel if t is None else sel & (typ == t)
        rg, rc = np.sqrt(np.mean(dg[s] ** 2)), np.sqrt(np.mean(dc[s] ** 2))
        print(f'  {t or "all"}: RMS O-F Gaussian {rg:.4f}  cube {rc:.4f}  ratio cube/Gaussian {rc / rg:.4f}'
              f'  | mean {dg[s].mean():+.4f} {dc[s].mean():+.4f}  | RMS H(x) diff {np.sqrt(np.mean((hc[s] - hg[s]) ** 2)):.4f}'
              f'  | corr(O-F_G, H_G-H_C) {np.corrcoef(dg[s], hg[s] - hc[s])[0, 1]:+.3f}')
