#! /usr/bin/env python3
"""Make the comparison web page (index.html) from the saved statistics.

Needs only Python 3 and PyYAML, so it runs on Ursa or on any other machine with a copy of the
statistics (see PAGE.md).

    make_page.py SETTINGS                     # write OUTPUT/index.html from OUTPUT/stats (OUTPUT from SETTINGS)
    make_page.py SETTINGS --dir DIR           # use DIR/stats and write DIR/index.html instead
    make_page.py SETTINGS [--dir DIR] --day   # print the last day with 18Z statistics for every experiment
"""

import argparse
import datetime as dt
import json
import re
from html import escape
from os import replace
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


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


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('settings', type=Path)
    parser.add_argument('--dir', type=Path, help='directory with stats/ (default: output in SETTINGS)')
    parser.add_argument('--day', action='store_true')
    args = parser.parse_args()
    settings = yaml.safe_load(args.settings.read_text())
    out_dir = args.dir or Path(settings['output'])
    if not (out_dir / 'stats').is_dir():
        raise SystemExit(f'No statistics in {out_dir / "stats"}')
    if args.day:
        print(last_day(settings, out_dir))
    else:
        make_page(settings, all_cycles(settings), out_dir)


if __name__ == '__main__':
    main()
