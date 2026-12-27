# -*- coding: utf-8 -*-
"""Check that IMVY patcher archives contain no IMVU files or profile data.

Run with Python 2.7 and PyInstaller 3.6 installed:

    python2.7 scripts/check_patcher_archive.py \
        --patcher release-local/build/IMVY-Patcher.exe \
        --helper release-local/build/imvy-py3-helper.exe
"""
from __future__ import print_function

import argparse
import re
import sys

from PyInstaller.archive.readers import CArchiveReader

BAD_PATTERNS = [
    r'(^|[\\/])ui[\\/]+profile([\\/]|$)',
    r'\.sqlite($|-journal|-wal|-shm)',
    r'cert8\.db',
    r'cert9\.db',
    r'key3\.db',
    r'key4\.db',
    r'secmod\.db',
    r'signons',
    r'formhistory',
    r'(^|[\\/])prefs\.js$',
    r'cookies',
    r'parent\.lock',
    r'blocklist\.xml',
    r'XPC\.mfl',
    r'IMVUClient\.exe$',
    r'(^|[\\/])library\.zip$',
    r'imvuContent\.jar$',
    r'checksum\.txt$',
    r'zero\.dll$',
    r'SceneWindow\.dll$',
    r'devicefingerprint',
    r'(^|[\\/])imvu[\\/]',
]
BAD_REGEX = [re.compile(p, re.IGNORECASE) for p in BAD_PATTERNS]


def list_archive(path):
    archive = CArchiveReader(path)
    with archive.lib:
        archive.checkmagic()
        archive.loadtoc()
        return [entry[5] for entry in archive.toc.data]


def check_archive(path, label):
    names = list_archive(path)
    bad = [name for name in names
           if any(rx.search(name) for rx in BAD_REGEX)]
    if bad:
        print('REFUSING: {} archive has blocked entries: {}'.format(
            label, ', '.join(sorted(bad))))
        return False
    print('OK: {}.exe archive entries ({}): {}'.format(
        label, len(names), ', '.join(sorted(names))))
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--patcher', required=True,
                        help='IMVY-Patcher.exe to check')
    parser.add_argument('--helper', required=False,
                        help='imvy-py3-helper.exe to check')
    args = parser.parse_args()

    ok = check_archive(args.patcher, 'IMVY-Patcher')
    if args.helper:
        ok = check_archive(args.helper, 'imvy-py3-helper') and ok
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
