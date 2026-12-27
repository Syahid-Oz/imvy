# -*- coding: utf-8 -*-
"""Python 3 helper for the IMVY patcher.

Commands:
    decompile <source.pyo> <output.py>
    emoji <imvu-dir>
"""
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if not getattr(sys, 'frozen', False) and SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import apply_emoji  # noqa: E402
import decompile_file  # noqa: E402


def main():
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == 'decompile':
        decompile_file.main(args[1], args[2])
        return 0
    if len(args) == 2 and args[0] == 'emoji':
        sys.argv = ['apply_emoji.py', '--imvu-dir', args[1]]
        return apply_emoji.main()
    print('usage: imvy-py3-helper.exe decompile <src.pyo> <dst.py> | emoji <imvu-dir>', file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main())
