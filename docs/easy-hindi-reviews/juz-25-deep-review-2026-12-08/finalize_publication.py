#!/usr/bin/env python3
"""Seal reviewed bytes against fixed accepted main; never run this in a gate."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASELINE='ff72bb15fc462d1f83ea4fdd48703e4284871b50'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def main():
    raw=(HERE/'accepted-main.json.gz').read_bytes()
    identity=json.loads(gzip.decompress(raw))
    assert identity['commit']==BASELINE
    transitions={};before={}
    for path,previous in identity['files'].items():
        current=(ROOT/path).read_bytes();pair=[sha(current),blob(current)]
        if pair==previous:continue
        original=subprocess.check_output(['git','show',BASELINE+':'+path],cwd=ROOT)
        assert [sha(original),blob(original)]==previous,path
        transitions[path]=[previous,pair];before[path]=original.decode()
    archive=dict(baselineCommit=BASELINE,baselineTree='411b4c66e4a801d13b989202a6bd2546f3325608',
                 transitions=transitions,before=before,historical={})
    packed=gzip.compress(json.dumps(archive,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode(),mtime=0)
    (ROOT/'tools/para25_predecessors.json.gz').write_bytes(packed)
    helper=ROOT/'tools/para25_publication.py'
    text,count=re.subn(r"ARCHIVE_SHA256 = '[^']+'",f"ARCHIVE_SHA256 = '{sha(packed)}'",helper.read_text())
    assert count==1;helper.write_text(text)
    new={}
    for p in sorted(HERE.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts and p.name!='scope.json':
            new[p.relative_to(ROOT).as_posix()]=sha(p.read_bytes())
    for p in [helper,ROOT/'tools/para25_predecessors.json.gz']:
        new[p.relative_to(ROOT).as_posix()]=sha(p.read_bytes())
    scope=dict(baselineCommit=BASELINE,readingBaseline='f13af502fe8d548843f4d1f4b8dbe600d68237b4',
               edition='1.3.60',acceptedMainArchiveSha256=sha(raw),changedAcceptedFiles=sorted(transitions),
               newFilesSha256=new)
    (HERE/'scope.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2)+'\n')
    print(f'Sealed {len(transitions)} exact transitions, {len(identity["files"])} accepted files and {len(new)} new review inputs')
if __name__=='__main__':main()
