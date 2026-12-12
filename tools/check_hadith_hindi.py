#!/usr/bin/env python3
"""Validate the optional Hindi pack with the production reader and pinned host-test libraries."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'app/src/main/java/com/aaris/quran'
TEST = ROOT / 'tools/hadith-hindi-tests/HadithHindiCheck.java'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path, required=True)
    parser.add_argument('--apk', type=Path)
    parser.add_argument('--download', action='store_true', help='also check the published HTTPS revision')
    args = parser.parse_args()
    jars = []
    for entry in json.loads((ROOT / 'tools/host-search/dependencies.json').read_text())['artifacts']:
        jar = args.dependencies.resolve() / entry['file']
        if hashlib.sha256(jar.read_bytes()).hexdigest() != entry['sha256']:
            raise SystemExit('Unexpected dependency: ' + str(jar))
        jars.append(str(jar))
    with tempfile.TemporaryDirectory() as tmp:
        cache = Path(tmp) / 'cache'
        cache.mkdir()
        sources = [*APP.glob('HadithHindi*.java'), TEST]
        subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-cp', ':'.join(jars),
                        '-d', tmp, *sources], cwd=ROOT, check=True)
        subprocess.run(['java', '-cp', ':'.join([tmp, *jars]), 'com.aaris.quran.HadithHindiCheck',
                        cache, *(['--download'] if args.download else [])], cwd=ROOT, check=True)
    if args.apk:
        pack = (ROOT / 'data/hadith/easy-hi/bukhari-v1.jsonl').read_bytes()
        with zipfile.ZipFile(args.apk) as apk:
            for entry in apk.infolist():
                if ('bukhari' in entry.filename.lower() or entry.filename.endswith('.jsonl')
                        or (entry.file_size == len(pack) and apk.read(entry) == pack)):
                    raise SystemExit(f'Bundled Hindi pack: {entry.filename}')
        print('PASS no Bukhari Hindi pack in APK')


if __name__ == '__main__':
    main()
