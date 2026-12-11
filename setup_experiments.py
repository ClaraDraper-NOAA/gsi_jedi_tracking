#!/usr/bin/env python3
"""
Set up a set of GSI and JEDI conventional obs experiments, with tracking.

    setup_experiments.py NAME --gw GLOBAL_WORKFLOW_CLONE --dir DIR [--crontab]

It creates two experiments in DIR/NAME:
    NAME_gsi     cycles GSI. Also runs JEDI from the same backgrounds at each cycle ("JEDI from GSI")
    NAME_jedi    cycles JEDI
and the tracking settings, in DIR/NAME/track. Without --crontab, nothing is started: the lines to add
to the crontab are printed instead.
"""
import argparse
import datetime as dt
import re
import subprocess
import sys
import tempfile
from os import umask
from pathlib import Path

import yaml

from track import private_dir

HERE = Path(__file__).resolve().parent
CASES = 'dev/ci/cases/weekly/C384_conv_3dfgat_{}.yaml'
YAMLS = 'dev/ci/cases/yamls/conv_3dfgat_{}.yaml'
GROUP = 'rstprod'


def fail(message):
    sys.exit(f'ERROR: {message}')


def check_gw(gw, jedi_from_gsi):
    for system in ('gsi', 'jedi'):
        for name in (CASES, YAMLS):
            if not (gw / name.format(system)).exists():
                fail(f'{gw} does not have {name.format(system)}')
    for exe in ('gsi.x', 'gdas.x'):
        if not (gw / 'exec' / exe).exists():
            fail(f'{gw}/exec/{exe} is missing: build and link global-workflow first')
    if jedi_from_gsi and 'DO_JEDI_COMPARE' not in (gw / YAMLS.format('gsi')).read_text():
        fail(f'{gw} can not run JEDI from GSI (DO_JEDI_COMPARE). Use --no-jedi-from-gsi to leave it out')


def replace_line(text, pattern, new):
    text, count = re.subn(pattern, new, text, flags=re.M)
    if count != 1:
        fail(f'expected one line matching {pattern}, found {count}')
    return text


def create_experiment(gw, root, pslot, system, args, tmp):
    """Make copies of the case files with our changes, and create the experiment from them"""
    case = (gw / CASES.format(system)).read_text()
    settings = (gw / YAMLS.format(system)).read_text()
    if system == 'gsi' and args.jedi_from_gsi:
        settings = replace_line(settings, r'^(  DO_JEDI_COMPARE:).*$', r'\1 "YES"')
    settings_file = tmp / f'{system}.yaml'
    settings_file.write_text(settings)
    case = replace_line(case, r'^(  yaml:).*$', rf'\1 {settings_file}')
    if args.last_cycle:
        case = replace_line(case, r'^(  edate:).*$', rf'\1 {args.last_cycle}')
    case_file = tmp / f'case_{system}.yaml'
    case_file.write_text(case)

    command = (f'cd {gw}/dev/workflow && source ../ush/gw_setup.sh && '
               f'./create_experiment.py --yaml {case_file}')
    result = subprocess.run(
        ['bash', '-lc', f'export RUNTESTS={root} pslot={pslot} HPC_ACCOUNT={args.account}; {command}'],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if result.returncode or not (root / 'EXPDIR' / pslot / f'{pslot}.xml').exists():
        fail(f'could not create {pslot}:\n{result.stdout[-3000:]}')


def analysis_dates(gw, last_cycle):
    """First and last analysis. The first is 6 hours after idate, which only has a forecast"""
    case = (gw / CASES.format('gsi')).read_text()
    dates = {key: re.search(rf'^  {key}: (\d+)', case, re.M).group(1) for key in ('idate', 'edate')}
    first = dt.datetime.strptime(dates['idate'], '%Y%m%d%H') + dt.timedelta(hours=6)
    return f'{first:%Y%m%d%H}', last_cycle or dates['edate']


def check_obs(gw, first, last):
    match = re.search(r'^  IODADIR: "?([^"\n]+)', (gw / YAMLS.format('jedi')).read_text(), re.M)
    cycle, end = (dt.datetime.strptime(c, '%Y%m%d%H') for c in (first, last))
    missing = []
    while cycle <= end:
        obs = Path(match.group(1)) / f'gdas.{cycle:%Y%m%d}' / f'{cycle:%H}' / 'atmos'
        if not obs.is_dir() or not any(obs.iterdir()):
            missing.append(f'{cycle:%Y%m%d%H}')
        cycle += dt.timedelta(hours=6)
    if missing:
        fail(f'no IODA files in {match.group(1)} for {", ".join(missing)}')


def check_oa_settings(root, name):
    for pslot, config, setting in ((f'{name}_gsi', 'config.analdiag', 'DIAG_ANL_LOOP="02"'),
                                   (f'{name}_jedi', 'config.atmanl', 'FGAT_FINAL_EVAL="YES"')):
        if setting not in (root / 'EXPDIR' / pslot / config).read_text():
            print(f'WARNING: {pslot} does not have {setting} in {config}, so will have no O-A')


def write_settings(root, name, args, first, last):
    com = root / 'COMROOT'
    exps = [{'label': 'GSI', 'system': 'gsi', 'path': f'{com}/{name}_gsi'}]
    if args.jedi_from_gsi:
        exps.append({'label': 'JEDI from GSI', 'system': 'jedi', 'path': f'{com}/{name}_gsi',
                     'analysis': 'atmos_jedi'})
    exps.append({'label': 'JEDI', 'system': 'jedi', 'path': f'{com}/{name}_jedi'})
    track = root / 'track'
    private_dir(track, GROUP)
    path = track / 'settings.yaml'
    path.write_text(yaml.safe_dump(
        {'title': args.title or f'GSI and JEDI: {name}', 'output': str(track), 'group': GROUP,
         'first_cycle': int(first), 'last_cycle': int(last), 'experiments': exps}, sort_keys=False))
    return path


def crontab_lines(root, name, settings):
    lines = []
    for system in ('gsi', 'jedi'):
        pslot = f'{name}_{system}'
        text = (root / 'EXPDIR' / pslot / f'{pslot}.crontab').read_text()
        lines += [f'#### {pslot}'] + [line for line in text.splitlines() if 'rocotorun' in line]
    track = subprocess.run([sys.executable, str(HERE / 'track.py'), str(settings), '--cron'],
                           check=True, stdout=subprocess.PIPE, text=True).stdout.strip()
    return '\n'.join(lines + [f'#### {name} tracking', track]) + '\n'


def add_to_crontab(lines, root):
    old = subprocess.run(['crontab', '-l'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if old.returncode and 'no crontab' not in old.stderr:
        fail(f'could not read the crontab: {old.stderr}')
    (root / 'track' / 'crontab.before').write_text(old.stdout)
    new = old.stdout.rstrip('\n') + '\n\n' + lines
    subprocess.run(['crontab', '-'], input=new, text=True, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('name', help='letters, numbers and underscores')
    parser.add_argument('--gw', type=Path, required=True, help='global-workflow clone, built and linked')
    parser.add_argument('--dir', type=Path, required=True, help='the experiments go in DIR/NAME')
    parser.add_argument('--account', default='gsienkf')
    parser.add_argument('--title', help='title for the web page')
    parser.add_argument('--last-cycle', help='YYYYMMDDHH (default: from the case files)')
    parser.add_argument('--no-jedi-from-gsi', dest='jedi_from_gsi', action='store_false')
    parser.add_argument('--crontab', action='store_true', help='start the experiments and tracking')
    args = parser.parse_args()
    if not re.fullmatch(r'\w+', args.name):
        fail('NAME can only have letters, numbers and underscores')
    if args.last_cycle and not re.fullmatch(r'\d{8}(00|06|12|18)', args.last_cycle):
        fail('--last-cycle must be YYYYMMDDHH')
    gw, root = args.gw.resolve(), args.dir.resolve() / args.name
    if root.exists():
        fail(f'{root} already exists')
    check_gw(gw, args.jedi_from_gsi)
    first, last = analysis_dates(gw, args.last_cycle)
    check_obs(gw, first, last)

    umask(0o027)
    private_dir(root, GROUP)
    with tempfile.TemporaryDirectory() as tmp:
        for system in ('gsi', 'jedi'):
            create_experiment(gw, root, f'{args.name}_{system}', system, args, Path(tmp))
            print(f'Created {args.name}_{system}')
    check_oa_settings(root, args.name)
    settings = write_settings(root, args.name, args, first, last)
    print(f'Analyses from {first} to {last}. Tracking settings: {settings}')
    lines = crontab_lines(root, args.name, settings)
    if args.crontab:
        add_to_crontab(lines, root)
        print(f'Started: added to the crontab (the old one is in {root}/track/crontab.before)')
    else:
        print('To start, add to the crontab:')
    print(lines)


if __name__ == '__main__':
    main()
