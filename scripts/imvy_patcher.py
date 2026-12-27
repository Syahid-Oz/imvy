# -*- coding: utf-8 -*-
"""Standalone IMVY patcher.

Verifies a user's official IMVU Classic 554.10 install by file hashes, copies
only the verified files to the target folder, applies IMVY patches to that
copy, and leaves the official install unchanged.
"""
from __future__ import print_function

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import traceback

if not getattr(sys, 'frozen', False):
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)

from t5de.patchers import InterfacePatcher, PythonPatcher, ChecksumPatcher, BinaryPatcher
from t5de.version import __version__


class PatcherError(Exception):
    pass


class LogTee(object):
    def __init__(self, stream, logfile):
        self.stream = stream
        self.logfile = logfile

    def write(self, data):
        if self.stream is not None:
            try:
                self.stream.write(data)
                self.stream.flush()
            except Exception:
                pass
        try:
            self.logfile.write(data)
            self.logfile.flush()
        except Exception:
            pass

    def flush(self):
        if self.stream is not None:
            try:
                self.stream.flush()
            except Exception:
                pass
        try:
            self.logfile.flush()
        except Exception:
            pass


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def resource_path(*parts):
    if getattr(sys, 'frozen', False):
        base = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
    else:
        base = ROOT
    return os.path.join(base, *parts)


def load_manifest():
    path = resource_path('t5de', 'imvu_554_10_manifest.json')
    if not os.path.isfile(path):
        raise PatcherError('Missing IMVU manifest: {}'.format(path))
    with open(path, 'rb') as handle:
        data = json.load(handle)
    if data.get('imvu_version') != '554.10' or not data.get('files'):
        raise PatcherError('Invalid IMVU 554.10 manifest')
    return data


def find_helper():
    configured = os.environ.get('IMVY_PY3_HELPER')
    if configured and os.path.isfile(configured):
        return configured
    candidates = []
    if getattr(sys, 'frozen', False):
        base = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
        candidates.append(os.path.join(base, 'imvy-py3-helper.exe'))
        candidates.append(os.path.join(os.path.dirname(sys.executable), 'imvy-py3-helper.exe'))
    else:
        candidates.append(os.path.join(ROOT, 'release-local', 'build', 'imvy-py3-helper.exe'))
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    raise PatcherError('Missing IMVY Python 3 helper (imvy-py3-helper.exe)')


def verify_source(source, files):
    errors = []
    for rel in sorted(files):
        path = os.path.join(source, *rel.split('/'))
        if not os.path.isfile(path):
            errors.append('MISSING: {}'.format(rel))
            continue
        actual = sha256_file(path)
        if actual != files[rel]:
            errors.append('HASH MISMATCH: {}'.format(rel))
    if errors:
        for error in errors[:50]:
            print('ERROR: {}'.format(error))
        if len(errors) > 50:
            print('ERROR: ... {} more mismatch(es)'.format(len(errors) - 50))
        raise PatcherError(
            'IMVU 554.10 verification failed: {} file(s) missing or different'.format(len(errors))
        )
    print('VERIFIED: IMVU Classic 554.10 ({} files match)'.format(len(files)))


def prepare_target(source, target):
    source_abs = os.path.normcase(os.path.abspath(source))
    target_abs = os.path.normcase(os.path.abspath(target))
    if source_abs == target_abs:
        raise PatcherError('Source and target must be different folders')
    if os.path.exists(target):
        if not os.path.isdir(target):
            raise PatcherError('Target is not a folder: {}'.format(target))
        if os.listdir(target):
            raise PatcherError(
                'Target folder is not empty: {}. Uninstall the old IMVY first.'.format(target)
            )
    else:
        os.makedirs(target)
    return os.path.abspath(target)


def copy_client(source, target, files):
    for rel in sorted(files):
        src = os.path.join(source, *rel.split('/'))
        dst = os.path.join(target, *rel.split('/'))
        parent = os.path.dirname(dst)
        if not os.path.isdir(parent):
            os.makedirs(parent)
        shutil.copy2(src, dst)
        if sha256_file(dst) != files[rel]:
            raise PatcherError('Copy verification failed: {}'.format(rel))
    print('COPIED: {} files to {}'.format(len(files), target))


def create_profile_dir(target):
    profile_dir = os.path.join(target, 'ui', 'profile')
    if not os.path.isdir(profile_dir):
        os.makedirs(profile_dir)
    print('PROFILE: created empty ui/profile folder')


def apply_patches(target, helper):
    work = tempfile.mkdtemp(prefix='imvy-patch-')
    os.environ['IMVY_CLIENT_DIR'] = target
    os.environ['IMVY_PY3_HELPER'] = helper
    try:
        for PatcherClass in (InterfacePatcher, PythonPatcher, ChecksumPatcher, BinaryPatcher):
            print('PATCHER: {}'.format(PatcherClass.__name__))
            patcher = PatcherClass(work)
            patcher.setup()
            patcher.patch(dry_run=False)
            patcher.cleanup()
        print('PATCHER: EmojiPatch')
        status = subprocess.call([helper, 'emoji', target])
        if status != 0:
            raise PatcherError('Emoji patch failed (exit code {})'.format(status))
    finally:
        shutil.rmtree(work, ignore_errors=True)
        os.environ.pop('IMVY_CLIENT_DIR', None)
        os.environ.pop('IMVY_PY3_HELPER', None)


def verify_patched(source, target):
    required = [
        'IMVUClient.exe',
        'library.zip',
        'checksum.txt',
        'ui/chrome/imvuContent.jar',
        'zero.dll',
        'devicefingerprint.exe',
    ]
    for rel in required:
        path = os.path.join(target, *rel.split('/'))
        if not os.path.isfile(path):
            raise PatcherError('Patched client is missing {}'.format(rel))
    if os.path.exists(os.path.join(target, 'devicefingerprint.pyd')):
        raise PatcherError('Unexpected devicefingerprint.pyd in patched client')
    profile_dir = os.path.join(target, 'ui', 'profile')
    if not os.path.isdir(profile_dir):
        raise PatcherError('Patched client is missing the ui/profile folder')
    if os.listdir(profile_dir):
        raise PatcherError('Patched client ui/profile folder is not empty')

    import zipfile
    with zipfile.ZipFile(os.path.join(source, 'library.zip'), 'r') as src_zip:
        with zipfile.ZipFile(os.path.join(target, 'library.zip'), 'r') as dst_zip:
            src_fp = src_zip.read('imvu/devicefingerprint.pyo')
            dst_fp = dst_zip.read('imvu/devicefingerprint.pyo')
    if src_fp != dst_fp:
        raise PatcherError('Official devicefingerprint module was changed')
    if sha256_file(os.path.join(target, 'devicefingerprint.exe')) != sha256_file(
            os.path.join(source, 'devicefingerprint.exe')):
        raise PatcherError('Official devicefingerprint.exe was changed')
    print('FINGERPRINTING: official module and devicefingerprint.exe preserved')


def main(argv=None):
    parser = argparse.ArgumentParser(prog='IMVY-Patcher', description='Apply IMVY to a copy of IMVU Classic 554.10')
    parser.add_argument('--source', default=os.path.join(os.environ.get('APPDATA', ''), 'IMVUClient'),
                        help='Official IMVU Classic 554.10 folder (default: %%APPDATA%%\\IMVUClient)')
    parser.add_argument('--target', default=os.path.join(os.environ.get('LOCALAPPDATA', ''), 'IMVY'),
                        help='IMVY install folder (default: %%LOCALAPPDATA%%\\IMVY)')
    parser.add_argument('--log', default=None, help='Log file path')
    parser.add_argument('--verify-only', action='store_true', help='Only verify the official IMVU folder')
    args = parser.parse_args(argv)

    log_path = args.log or os.environ.get('IMVY_PATCHER_LOG') or os.path.join(
        os.environ.get('TEMP') or tempfile.gettempdir(), 'IMVY-Patcher.log')
    log_handle = None
    try:
        log_handle = open(log_path, 'w')
        sys.stdout = LogTee(sys.stdout, log_handle)
        sys.stderr = LogTee(sys.stderr, log_handle)
    except Exception:
        log_handle = None

    target = None
    target_ready = False
    try:
        print('IMVY Patcher {}'.format(__version__))
        manifest = load_manifest()
        files = manifest['files']
        source = os.path.abspath(args.source)
        target_arg = os.path.abspath(args.target)
        print('SOURCE: {}'.format(source))
        print('TARGET: {}'.format(target_arg))
        if not os.path.isdir(source):
            raise PatcherError('Official IMVU folder not found: {}'.format(source))
        verify_source(source, files)
        if args.verify_only:
            print('VERIFY_ONLY_OK')
            return 0
        target = prepare_target(source, target_arg)
        target_ready = True
        copy_client(source, target, files)
        create_profile_dir(target)
        helper = find_helper()
        print('HELPER: {}'.format(helper))
        apply_patches(target, helper)
        verify_patched(source, target)
        print('IMVY_INSTALL_OK')
        return 0
    except Exception as exc:
        print('FAILED: {}'.format(exc))
        traceback.print_exc(file=sys.stderr)
        if target_ready and target:
            shutil.rmtree(target, ignore_errors=True)
            print('CLEANED: removed incomplete target {}'.format(target))
        return 1
    finally:
        if log_handle is not None:
            log_handle.close()


if __name__ == '__main__':
    sys.exit(main())
