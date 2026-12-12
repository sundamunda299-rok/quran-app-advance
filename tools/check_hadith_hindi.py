#!/usr/bin/env python3
"""Validate the optional Hindi pack with the production reader and pinned host-test libraries."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'app/src/main/java/com/aaris/quran'
TEST = ROOT / 'tools/hadith-hindi-tests/HadithHindiCheck.java'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path, required=True)
    parser.add_argument('--apk', type=Path, action='append', default=[])
    parser.add_argument('--tap-fixture', type=Path, help='write verified Arabic and pack rows for Robolectric')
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
    packs = [path.read_bytes() for path in sorted((ROOT / 'data/hadith/easy-hi').glob('bukhari-v1*.jsonl'))]
    if args.tap_fixture:
        db = ROOT / 'app/src/main/assets/hadith.sqlite'
        with sqlite3.connect(db.as_uri() + '?mode=ro', uri=True) as connection, \
                args.tap_fixture.open('w', encoding='utf-8') as fixture:
            for line in (line for pack in packs for line in pack.decode('utf-8').splitlines()):
                n = json.loads(line)[0]
                key = f'H:bukhari:open-hadith-data-1515f6cba21e:0:{n}'
                ar, = connection.execute('SELECT arabic FROM hadith WHERE id=?', (key,)).fetchone()
                fixture.write(ar + '\t' + line + '\n')
    for path in args.apk:
        with zipfile.ZipFile(path) as apk:
            for entry in apk.infolist():
                if ('bukhari' in entry.filename.lower() or entry.filename.endswith('.jsonl')
                        or any(entry.file_size == len(pack) and apk.read(entry) == pack for pack in packs)):
                    raise SystemExit(f'Bundled Hindi pack: {entry.filename}')
        print('PASS no Bukhari Hindi pack in', path.name)


if __name__ == '__main__':
    main()
