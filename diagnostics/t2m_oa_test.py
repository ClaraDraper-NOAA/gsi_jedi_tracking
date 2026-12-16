#!/usr/bin/env python3
"""O-A for land 2 m T and q (types 181, 187), estimated the way GSI computes it.

GSI (hofx_2m_sfcfile) adds the lowest-model-level T and q increments to its 2 m guess before
computing O-A. JEDI's analysis does not change its 2 m fields (tmp2m, spfh2m: not analysis
variables), so its reported O-A equals O-F. Here, for the 2 m obs JEDI used, O-A is estimated as
O-F minus the lowest-level increment interpolated (bilinearly) to the obs, for JEDI's increment and
for GSI's. The GSI estimate should match GSI's own O-A ratios, which checks the method.

Usage: t2m_oa_test.py COM_ANALYSIS_DIR CYCLE      (COM .../gdas.YYYYMMDD/HH/analysis)
"""
import sys, tarfile
import numpy as np
import netCDF4 as nc

com, cycle = sys.argv[1], sys.argv[2]
hh = cycle[8:10]
VARS = {'airTemperatureAt2M': ('T_inc', 1., 'K'), 'specificHumidityAt2M': ('sphum_inc', 1000., 'g/kg')}


def lowest_level(path, name):
    with nc.Dataset(path) as d:
        v = np.squeeze(d[name][:])            # (lev, lat, lon), top of atmosphere first
        lat, lon = d['lat'][:], d['lon'][:]
        if 'pfull' in d.variables and d['pfull'][0] > d['pfull'][-1]:
            return v[0], lat, lon
    return v[-1], lat, lon


def interp(field, lat, lon, olat, olon):
    """Bilinear on a regular-longitude, increasing-latitude grid"""
    olon = np.mod(olon, 360.)
    dlon = lon[1] - lon[0]
    i0 = np.floor(olon / dlon).astype(int) % lon.size
    i1 = (i0 + 1) % lon.size
    wx = (olon - lon[i0]) / dlon
    wx = np.where(wx < 0, wx + 360. / dlon, wx)
    j0 = np.clip(np.searchsorted(lat, olat) - 1, 0, lat.size - 2)
    wy = np.clip((olat - lat[j0]) / (lat[j0 + 1] - lat[j0]), 0, 1)
    return ((1 - wx) * (1 - wy) * field[j0, i0] + wx * (1 - wy) * field[j0, i1] +
            (1 - wx) * wy * field[j0 + 1, i0] + wx * wy * field[j0 + 1, i1])


tar = tarfile.open(f'{com}/atmos_jedi/gdas.t{hh}z.atmos_analysis.ioda_hofx.tar.gz')
member = next(m for m in tar if 'prepbufr_adpsfc' in m.name)
ds = nc.Dataset('adpsfc', memory=tar.extractfile(member).read())
olat, olon = ds['MetaData/latitude'][:], ds['MetaData/longitude'][:]
incs = {'JEDI': f'{com}/atmos_jedi/gdas.t{hh}z.increment.atm.i006.nc',
        'GSI': f'{com}/atmos/gdas.t{hh}z.increment.atm.i006.nc'}

print(f'{cycle}  land 2 m obs used by JEDI; RMS, and RMS(O-A)/RMS(O-F)')
for var, (inc_name, scale, unit) in VARS.items():
    used = np.ma.filled(ds['EffectiveQC0'][var][:], 1) == 0
    types = np.ma.filled(ds['ObsType'][var][:], -1).astype(int) if var in ds['ObsType'].variables \
        else np.ma.filled(ds['ObsType/stationPressure'][:], -1).astype(int)
    of = np.ma.filled(ds['ombg'][var][:], np.nan)
    oa = np.ma.filled(ds['oman'][var][:], np.nan)
    est = {}
    for who, path in incs.items():
        f, lat, lon = lowest_level(path, inc_name)
        est[who] = of - interp(f, lat, lon, olat, olon)
    for t in (181, 187):
        s = used & (types == t) & np.isfinite(of)
        r = lambda x: np.sqrt(np.mean(x[s] ** 2)) * scale
        print(f'  {var[:-2]:22s} {t}  n={s.sum():5d}  O-F {r(of):.3f} {unit} | O-A reported by JEDI {r(oa):.3f} '
              f'({r(oa)/r(of):.3f}) | est. with JEDI incr {r(est["JEDI"]):.3f} ({r(est["JEDI"])/r(of):.3f}) '
              f'| est. with GSI incr {r(est["GSI"]):.3f} ({r(est["GSI"])/r(of):.3f})')
