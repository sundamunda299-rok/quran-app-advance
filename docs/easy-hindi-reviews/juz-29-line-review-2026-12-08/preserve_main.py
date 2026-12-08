#!/usr/bin/env python3
"""Authenticate the accepted Git tree and the narrow live Para 29 changes."""
from __future__ import annotations
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE='a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e'
TREE='c0ae4f6645de433da1baa0b2beeade9f15a5f0e9'
DIRECTORY=HERE.relative_to(ROOT).as_posix()
NATIVE='docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'
WORKFLOW='.github/workflows/verify-offline-content.yml'
BUILDER='tools/build_easy_hindi.py'
MANIFESTS={'data/easy-hindi/manifest.json','app/src/main/assets/easy-hindi/manifest.json'}
CONTENT={f'{directory}/{prefix}{surah:03}.json'
         for directory,prefix in [('source-vault/easy-hindi','surah-'),('data/easy-hindi',''),('app/src/main/assets/easy-hindi','')]
         for surah in range(67,78)}
LEGACY={f'docs/easy-hindi-reviews/{directory}/{kind}-cases.json'
        for directory,kinds in [('juz-29-30-review',('literal','reverse','note')),
                                ('juz-29-deep-review-2026-12-08',('literal','reverse','note','clause','clause-note','continuation','neutral'))]
        for kind in kinds}
GENERATED='app/src/main/assets/content-manifest.json'
ALLOWED=CONTENT|MANIFESTS|LEGACY|{NATIVE,WORKFLOW,BUILDER,GENERATED}
ADDED_METHODS={
 'paraTwentyNineLineReviewLiteralTargetsAtBothWidths',
 'paraTwentyNineLineReviewReverseTargetsAtBothWidthsAndLayouts',
 'paraTwentyNineLineReviewWordMeaningsAtBothWidths',
 'paraTwentyNineLineReviewClausesKeepBoundariesAndVisibleNotes',
}
# Frozen after independent review; protects all shared helpers, not just @Test bodies.
HELPERS_SHA256='5759e4127b858b702791f6806f08bd06d86b48081d428bbc32112a080cde6dd5'
INLINE_EXPRESSIONS={
 'o(74,45,2,p("और हम","हम"),p("बेबुनियाद बातों में"),p("साथ पड़ते थे","पड़ते")),':
 'o(74,45,2,p("और हम","हम"),p("ऐसी ही बातें करते")),',
 'o(74,45,1,p("और हम"),p("साथ पड़ते थे","थे")),':
 'o(74,45,1,p("और हम"),p("बातें करते थे","थे")),',
 'o(74,45,3,p("पड़ने वालों के साथ","के साथ")),':
 'o(74,45,3,p("करने वालों के साथ","के साथ")),',
 'o(74,45,4,p("बेबुनियाद बातों में पड़ने वालों")),':
 'o(74,45,4,p("बेबुनियाद बातें करने वालों")),',
}


def require(value,message):
    if not value: raise ValueError(message)


def git(*arguments):
    return subprocess.check_output(['git','-C',str(ROOT),*arguments])


def blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def native_methods(raw):
    text=raw.decode()
    code=re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                lambda match:' '*len(match.group()),text,flags=re.S)
    methods={};ranges=[]
    for match in re.finditer(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(',code):
        start=code.find('{',match.end());require(start>=0,'Missing native method body')
        end=start+1;depth=1
        while end<len(code) and depth:
            depth+=(code[end]=='{')-(code[end]=='}');end+=1
        require(depth==0 and match[1] not in methods,'Duplicate/incomplete native method')
        methods[match[1]]=text[match.start():end];ranges.append((match.start(),end))
    require(len(methods)==len(re.findall(r'@Test\b',code)),'Unrecognized native annotation')
    helpers=text
    for start,end in reversed(ranges):helpers=helpers[:start]+helpers[end:]
    helpers='\n'.join(line.strip() for line in helpers.splitlines() if line.strip())
    return methods,hashlib.sha256(helpers.encode()).hexdigest()


def verify_native(before,after,reconciliations):
    old,_=native_methods(before);new,helpers=native_methods(after)
    require(len(old)==204 and set(new)==set(old)|ADDED_METHODS,'Native inventory changed')
    require(len(reconciliations)==4,'Exactly four 74:45 inline expressions may change')
    require({case['before']:case['after'] for case in reconciliations}==INLINE_EXPRESSIONS,
            'Only the four independently authored 74:45 literal replacements are allowed')
    expected=dict(old)
    for case in reconciliations:
        require(case['method']=='juzTwentyToThirtyKeepsCompleteHindiMeanings' and case['ref']=='74:45',
                'Inline reconciliation outside 74:45')
        require(case['before'].startswith('o(74,45,') and case['after'].startswith('o(74,45,')
                and case['reason'].strip(),'Inline reconciliation must retain a reviewed literal')
        body=expected[case['method']]
        require(body.count(case['before'])==1,'Original inline expression differs')
        expected[case['method']]=body.replace(case['before'],case['after'],1)
    require(all(new[name]==body for name,body in expected.items()),
            'Accepted native method/assertions changed outside four exact 74:45 expressions')
    require(helpers==HELPERS_SHA256,'Shared native helper changed after review freeze')
    return len(new)


def verify_builder(before,after):
    original,current=ast.parse(before),ast.parse(after)
    for tree in (original,current):
        assignments=[node for node in ast.walk(tree) if isinstance(node,ast.Assign)
                     and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
                     and node.targets[0].id=='manifest']
        require(len(assignments)==1 and isinstance(assignments[0].value,ast.Dict),'Builder manifest shape changed')
        assignments[0].value=ast.Constant(value='REVIEW_METADATA')
    require(ast.dump(original)==ast.dump(current),'Hindi builder logic changed outside review metadata')


def verify_manifest(before,after):
    old,new=json.loads(before),json.loads(after)
    mutable={'version','reviewStatus','surahs','latestAudit'}
    require(all(new.get(key)==value for key,value in old.items() if key not in mutable),
            'Accepted audit metadata changed')
    require(set(old['reviewStatus'].split('; '))<=set(new['reviewStatus'].split('; ')),
            'Accepted review status removed')
    require(len(old['surahs'])==len(new['surahs']),'Manifest surah inventory changed')
    for a,b in zip(old['surahs'],new['surahs']):
        require(a['surah']==b['surah'] and (a==b or 67<=a['surah']<=77),
                'Manifest entry outside Para 29 changed')
    require(old['latestAudit'] in new.values(),'Previous latest-audit receipt not retained')
    require(tuple(map(int,new['version'].split('.')))>=tuple(map(int,old['version'].split('.'))),
            'Hindi edition moved backwards')


def verify_legacy(before,after,path,ledger):
    old,new=json.loads(before),json.loads(after)
    require(len(old)==len(new),'Inherited fixture inventory changed')
    expected=list(old);seen=set()
    for row in ledger:
        if row['path']!=path:continue
        index=row['index'];require(index not in seen and 0<=index<len(old),'Duplicate/outside reconciliation index')
        seen.add(index)
        require(old[index]==row['before'] and row['reason'].strip(),'Original fixture or reason differs')
        a,b=row['before'],row['after']
        require(a['ref']==b['ref'] and 67<=int(a['ref'].split(':')[0])<=77,
                'Fixture outside Para 29 changed')
        require(a.get('word')==b.get('word'),'Inherited fixture word identity changed')
        expected[index]=b
    require(new==expected,'Unrecorded inherited fixture change')
    return len(seen)


def expected_workflow(before):
    text=before.decode()
    trigger="      - 'docs/easy-hindi-reviews/juz-29-deep-review-2026-12-08/**'\n"
    require(text.count(trigger)==2,'Accepted review trigger shape changed')
    text=text.replace(trigger,trigger+"      - '"+DIRECTORY+"/**'\n")
    anchor='      - name: Rebuild and verify all evidence with networking disabled\n'
    step=('      - name: Fetch the accepted Para 29 review base\n'
          '        run: |\n'
          '          set -euo pipefail\n'
          '          accepted='+BASE+'\n'
          '          git fetch --no-tags --depth=1 origin "$accepted"\n'
          '          test "$(git rev-parse "$accepted^{tree}")" = '+TREE+'\n')
    require(text.count(anchor)==1,'Accepted offline step shape changed')
    text=text.replace(anchor,step+anchor)
    anchor='          python3 tools/build_easy_hindi.py\n'
    require(text.count(anchor)==1,'Accepted live builder shape changed')
    additions=''.join('          python3 '+DIRECTORY+'/'+name+'.py\n'
                      for name in ('verify_review','test_review_gate'))
    text=text.replace(anchor,anchor+additions)
    anchor=('          # SQLite serialization varies by host; core checks authenticate the\n'
            '          # current generated pack and manifest together after this rebuild.\n'
            '          python3 tools/build_content.py\n')
    require(text.count(anchor)==1,'Accepted live SQLite builder shape changed')
    return text.replace(anchor,anchor+'          python3 '+DIRECTORY+'/preserve_main.py\n').encode()


def verify_workflow(before,after):
    require(after==expected_workflow(before),'Inherited workflow steps/arguments changed')


def verify(root=ROOT):
    require(git('rev-parse',BASE+'^{tree}').decode().strip()==TREE,'Accepted Git base/tree differs')
    entries={}
    for record in git('ls-tree','-r','-z',BASE).split(b'\0'):
        if not record:continue
        metadata,name=record.split(b'\t',1);mode,kind,sha=metadata.decode().split()
        require(kind=='blob' and mode in ('100644','100755'),'Unsupported accepted Git object')
        entries[name.decode()]=(mode,sha)
    require(len(entries)==2626,'Accepted Git inventory incomplete')
    ledger=json.loads((HERE/'legacy-reconciliation.json').read_text())
    require(all(row['path'] in LEGACY for row in ledger),'Reconciliation names a non-fixture path')
    changes=[];fixture_changes={}
    for path,(mode,sha) in entries.items():
        target=root/path
        require(target.is_file() and not target.is_symlink(),'Accepted file missing or redirected: '+path)
        require(('100755' if target.stat().st_mode&0o111 else '100644')==mode,'Accepted file mode changed: '+path)
        after=target.read_bytes()
        if blob(after)==sha:continue
        require(path in ALLOWED,'Accepted file outside Para 29 changed: '+path)
        before=git('show',BASE+':'+path)
        if path in CONTENT:
            a,b=json.loads(before),json.loads(after)
            if path.startswith('app/'):
                require({k:v for k,v in a.items() if k!='verses'}=={k:v for k,v in b.items() if k!='verses'}
                        and list(a['verses'])==list(b['verses']),'Runtime/source inventory changed')
            else:require([r['ref'] for r in a]==[r['ref'] for r in b],'Source/export inventory changed')
        elif path in MANIFESTS:verify_manifest(before,after)
        elif path in LEGACY:fixture_changes[path]=verify_legacy(before,after,path,ledger)
        elif path==BUILDER:verify_builder(before,after)
        elif path==WORKFLOW:verify_workflow(before,after)
        elif path==GENERATED:
            a,b=json.loads(before),json.loads(after)
            require({k:v for k,v in a.items() if k!='sqlite_sha256'}=={k:v for k,v in b.items() if k!='sqlite_sha256'}
                    and b['sqlite_sha256']==hashlib.sha256((root/'app/src/main/assets/quran.sqlite').read_bytes()).hexdigest(),
                    'Unauthenticated generated Quran content manifest')
        changes.append(path)
    for path in LEGACY:
        verify_legacy(git('show',BASE+':'+path),(root/path).read_bytes(),path,ledger)
    native_count=verify_native(git('show',BASE+':'+NATIVE),(root/NATIVE).read_bytes(),
                              json.loads((HERE/'native-inline-reconciliation.json').read_text()))
    # Only the new review folder may introduce tracked publication inputs.
    tracked=set(git('ls-files','--cached','--others','--exclude-standard','-z').decode().split('\0'))-{''}
    require(all(path in entries or path.startswith(DIRECTORY+'/') for path in tracked),
            'New tracked input outside the Para 29 review')
    return {'status':'PASS','acceptedCommit':BASE,'acceptedTree':TREE,'acceptedFiles':len(entries),
            'changedAcceptedPaths':changes,'legacyReconciliations':fixture_changes,
            'unchangedAcceptedMethodBodies':203,'exactFourExpression74_45Reconciliation':True,
            'nativeMethods':native_count}


if __name__=='__main__':
    print(json.dumps(verify(),ensure_ascii=False,indent=2))
