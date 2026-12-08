#!/usr/bin/env python3
"""Verify actual Para 25 reading receipts, independent oracles and exact scope.

This gate checks reproducible evidence. It does not substitute generated output
for either reader's Arabic/Hindi semantic reading.
"""
import copy
import gzip
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from validate_easy_hindi import canonical_words,check_runtime_pack
from easy_hindi_clauses import refine
from easy_hindi_notes import enrich
from build_easy_hindi import expanded,runtime_clause
from para25_publication import read_archive,ADDED_NATIVE_METHODS

REFS=([f'41:{n}' for n in range(47,55)]+[f'42:{n}' for n in range(1,54)]
      +[f'43:{n}' for n in range(1,90)]+[f'44:{n}' for n in range(1,60)]
      +[f'45:{n}' for n in range(1,38)])
BASELINE='6a36f6e8c7b39085a868179df40db60900ca5509'
BASELINE_TREE='ca13e60048ccfdb28d0f591574be1fab929b5b55'
READING_BASELINE='f13af502fe8d548843f4d1f4b8dbe600d68237b4'
NATIVE='docs/easy-hindi-reviews/native-reader/ReaderHitTest.java'

def require(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def tree_sha(identity):
    tree={}
    for path,pair in identity['files'].items():
        parts=Path(path).parts
        require(parts and not Path(path).is_absolute() and '..' not in parts,'Safe baseline path')
        node=tree
        for part in parts[:-1]:node=node.setdefault(part,{})
        mode=identity['modes'][path]
        require(mode in ('100644','100755'),'Regular accepted file mode')
        require(parts[-1] not in node,'Unique baseline path')
        node[parts[-1]]=(mode,pair[1])
    def digest(node):
        entries=[]
        for name,child in node.items():
            if isinstance(child,dict):entries.append((name+'/',b'40000 '+name.encode()+b'\0'+bytes.fromhex(digest(child))))
            else:entries.append((name,child[0].encode()+b' '+name.encode()+b'\0'+bytes.fromhex(child[1])))
        raw=b''.join(value for _,value in sorted(entries))
        return hashlib.sha1(b'tree '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    return digest(tree)
def row_sha(row):return sha(json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def lexical(c):return unicodedata.category(c)[0] in 'LMN'
def runs(s):return sum(bool(x) for x,_ in itertools.groupby(s,lexical))
def rows(raw,path):
    a=json.loads(raw)
    return ({f"{a['surah']}:{n}":r for n,r in a['verses'].items()}
            if path.startswith('app/') else {r['ref']:r for r in a})

def read_layers(repo=ROOT):
    result={}
    for name,directory,prefix in [('source','source-vault/easy-hindi','surah-'),
                                  ('expanded','data/easy-hindi',''),
                                  ('runtime','app/src/main/assets/easy-hindi','')]:
        result[name]={}
        for s in range(41,46):
            p=f'{directory}/{prefix}{s:03}.json'
            result[name].update({r:a for r,a in rows((repo/p).read_bytes(),p).items() if r in REFS})
        require(list(result[name])==REFS,'Complete canonical Para 25 order: '+name)
    return result

def owned_ranges(row):
    offset=0
    for c in row['clauses']:
        groups={l[0]:tuple(range(l[0],l[1]+1)) for l in c['links']}
        for p in c['hindi']:
            additional=p[2] if len(p)==3 and isinstance(p[2],list) else []
            owners=set(itertools.chain.from_iterable(groups.get(n,()) for n in [p[0]]+additional))
            yield offset,offset+len(p[1]),groups.get(p[0],()),owners,p
            offset+=len(p[1])
        offset+=1
    require(offset-1==len(row['fullAyahEasy']),'Hindi paragraph offsets')

def locate(text,anchor,fragment):
    require(text.count(anchor)==1,'Unique anchor: '+anchor)
    require(anchor.count(fragment)==1,'Unique fragment: '+fragment)
    start=text.index(anchor)+anchor.index(fragment)
    return start,start+len(fragment)

def verify_literal(row,case):
    text=row['fullAyahEasy'];wanted=set()
    for p in case['pieces']:
        a,b=locate(text,p['anchor'],p['text'])
        wanted.update(i for i in range(a,b) if lexical(text[i]))
    actual={i for a,b,_,owners,_ in owned_ranges(row) if case['word'] in owners
            for i in range(a,b) if lexical(text[i])}
    require(actual==wanted and wanted,f"Exact Hindi selection {case['ref']} w{case['word']}")

def verify_reverse(row,case):
    require(any(case['anchor'] in ''.join(p[1] for p in c['hindi']) for c in row['clauses']),
            'Reverse anchor must survive expanded clauses')
    a,b=locate(row['fullAyahEasy'],case['anchor'],case['text']);found=0
    for left,right,primary,_,part in owned_ranges(row):
        for i in range(max(a,left),min(b,right)):
            if not lexical(row['fullAyahEasy'][i]):continue
            found+=1
            if 'expectedWordId' in case:
                require(not primary and len(part)==3 and part[2]==case['expectedWordId'],'Exact previous-ayah source')
            else:require(primary==(case['word'],),f"Exact primary owner {case['ref']} {case['text']}")
    require(found>0,'Nonempty reverse target')

def verify_oracles(layers,repo=ROOT):
    directory=repo/HERE.relative_to(ROOT)
    cases={kind:json.loads((directory/f'{kind}-cases.json').read_text())
           for kind in ('literal','reverse','note','base','continuation')}
    require(all(cases.values()),'Every independent case set required')
    for layer in ('source','runtime'):
        for kind,check in [('literal',verify_literal),('reverse',verify_reverse),('continuation',verify_reverse)]:
            for case in cases[kind]:
                require(case['ref'] in REFS,'Case outside reviewed scope')
                check(layers[layer][case['ref']],case)
    canonical=canonical_words(repo)
    cards={};local=continued=neutral=0;continuations=[]
    for ref,row in layers['runtime'].items():
        require(row['wordCount']==len(canonical[ref]),'Word count '+ref)
        for c in row['clauses']:
            visible=set()
            for p in c['hindi']:
                if p[0]:
                    local+=runs(p[1]);visible.add(p[0])
                    if len(p)==3:visible.update(p[2])
                elif len(p)==3:
                    continued+=runs(p[1]);continuations.append((ref,p[1].strip(),p[2]))
                else:neutral+=runs(p[1])
            for first,last,context,note,base in c['links']:
                require(first==last,'Neighbor Arabic word grouped: '+ref)
                require(first in visible,'Arabic word has no visible Hindi characters: '+ref)
                require((ref,first) not in cards,'Duplicate Arabic word')
                cards[ref,first]=dict(baseMeaning=base,contextMeaning=context,teacherNote=note)
    require(len(cards)==2668,'All 2,668 body word cards required')
    require(neutral==0,'Unlinked meaningful Hindi remains')
    require(continuations==[('42:53','की ओर,','Q:42:52:W:25'),
                            ('45:5','में,','Q:45:4:W:1'),('45:5','में','Q:45:4:W:1'),
                            ('45:5','में,','Q:45:4:W:1')],'Exact four continued segments')
    words={(ref,int(w['id'][1:])):w for ref,row in layers['expanded'].items()
           for c in row['clauses'] for w in c['arTokens']}
    require(words.keys()==cards.keys(),'Full export/card coverage')
    for (ref,w),card in cards.items():
        token=words[ref,w]
        require(token['text']==canonical[ref][w-1],'Canonical Arabic changed')
        require('groupId' not in token,'Grouped expanded identity')
        for field,value in card.items():require(value.strip() and token[field]==value,f'Card mismatch {ref} {w} {field}')
    # Rebuild each row in memory: two matching stale outputs are insufficient.
    for ref,source in layers['source'].items():
        rebuilt=enrich(refine(copy.deepcopy(source)),canonical[ref])
        require(expanded(rebuilt,canonical[ref])==layers['expanded'][ref],'Stale expanded row '+ref)
        runtime=layers['runtime'][ref]
        for key in ('fullAyahEasy','teacherSummary'):require(runtime[key]==rebuilt[key],'Stale runtime text '+ref)
        require(runtime['clauses']==[runtime_clause(c,rebuilt.get('wordMeanings',{}),canonical[ref])
                                    for c in rebuilt['clauses']],'Stale runtime mapping '+ref)
    for kind in ('base','note'):
        for c in cases[kind]:
            card=cards[c['ref'],c['word']]
            require(card['baseMeaning']==c['base'],f"Independent base {c['ref']} w{c['word']}")
            if kind=='note':
                require(card['contextMeaning']==c['context'],f"Independent context {c['ref']} w{c['word']}")
                require(c['noteContains'] in card['teacherNote'],f"Independent lesson {c['ref']} w{c['word']}")
    for ref,needle in [('42:53','42:52'),('43:88','43:85'),('45:5','45:4')]:
        require(all(needle in c['note'] for c in layers['runtime'][ref]['clauses']),'Lost visible continuation lesson '+ref)
    opening=json.loads((repo/'app/src/main/assets/fatiha-hindi.json').read_text())['verses']['1']
    require(sum(len(c['links']) for c in opening)==4,'Four opening word identities')
    opening_runs=sum(runs(p[1]) for c in opening for p in c['hindi'] if p[0])*4
    return dict(ayahs=246,bodyWords=2668,openingWords=16,localHindiBodyTargets=local,
                openingHindiTargets=opening_runs,totalLocalHindiTargets=local+opening_runs,
                continuedHindiTargets=continued,neutralHindiTargets=neutral,
                **{k+'Cases':len(v) for k,v in cases.items()})

def verify_lineage(repo=ROOT):
    directory=repo/HERE.relative_to(ROOT)
    original=json.loads(gzip.decompress((directory/'accepted-fixtures.json.gz').read_bytes()))
    lineage=json.loads((directory/'fixture-lineage.json').read_text())
    require(lineage['baselineCommit']==READING_BASELINE,'Exact fixture predecessor')
    changes={(c['kind'],c['index']):c for c in lineage['changes']}
    require(len(changes)==len(lineage['changes']),'Duplicate lineage changes')
    used=set()
    for kind,raw in original.items():
        old=json.loads(raw);now=json.loads((repo/f'docs/easy-hindi-reviews/juz-25-26-review/{kind}-cases.json').read_text())
        require(len(old)==len(now),'Accepted fixture dropped')
        for i,(before,after) in enumerate(zip(old,now)):
            key=kind,i
            if key in changes:
                entry=changes[key];used.add(key)
                require(entry['before']==before and entry['after']==after and entry['reason'],'Exact explained fixture transition')
                require(before['ref'] in REFS,'Para 26 fixture changed')
            else:require(before==after,'Unreviewed inherited expectation changed')
    require(used==set(changes),'Unused expectation exception')
    return len(changes)

def verify_inline_lineage(layers,repo=ROOT,native=None):
    directory=repo/HERE.relative_to(ROOT)
    lineage=json.loads((directory/'inline-fixture-lineage.json').read_text())
    require(lineage['baselineCommit']==BASELINE,'Exact inline fixture predecessor')
    original=read_archive(repo)['before'][NATIVE]
    current=(repo/NATIVE).read_text() if native is None else native
    def method(text,name):
        start=text.index('    @Test public void '+name+'(')
        end=text.index('\n    }',start)+len('\n    }')
        return text[start:end]
    expected={}
    for entry in lineage['changes']:
        old=expected.get(entry['method'],method(original,entry['method']))
        require(old.count(entry['before'])==1 and entry['reason'],'Exact explained inline transition')
        expected[entry['method']]=old.replace(entry['before'],entry['after'])
        for case in entry['cases']:
            require(case['ref'] in REFS,'Inline expectation outside Para 25')
            if 'pieces' in case:
                for layer in ('source','runtime'):verify_literal(layers[layer][case['ref']],case)
            else:
                card=next(l for c in layers['runtime'][case['ref']]['clauses'] for l in c['links']
                          if l[0]==l[1]==case['word'])
                require(case['noteContains'] in card[3],'Retained inline explanation changed')
    for name,wanted in expected.items():
        require(method(current,name)==wanted,
                'Inherited native method changed beyond its reviewed inline expectation')
    require(len(lineage['changes'])==3 and len(expected)==2,'Exact three inline expectation transitions')
    return len(lineage['changes'])

def retained_cases(repo=ROOT):
    return {kind:json.loads((repo/f'docs/easy-hindi-reviews/juz-25-26-review/{kind}-cases.json').read_text())
            for kind in ('literal','reverse','base','note')}

def verify_retained_expectations(layers,repo=ROOT,cases=None):
    cases=retained_cases(repo) if cases is None else cases
    cards={(ref,l[0]):l for ref,row in layers['runtime'].items() for c in row['clauses'] for l in c['links']}
    checked=0
    for kind,entries in cases.items():
        for case in entries:
            if case['ref'] not in REFS:continue
            checked+=1
            card=cards[case['ref'],case['word']]
            if kind=='literal':
                for layer in ('source','runtime'):verify_literal(layers[layer][case['ref']],case)
                for reverse in case.get('reverse',[]):
                    verify_reverse(layers['runtime'][case['ref']],dict(ref=case['ref'],**reverse))
            if kind=='reverse':verify_reverse(layers['runtime'][case['ref']],case)
            if 'base' in case:require(case['base']==card[4],'Retained fixture base metadata changed')
            if kind=='note':
                require(case['context']==card[2] and case['noteContains'] in card[3],
                        'Retained fixture context/note changed')
    require(checked==659,'Complete retained Para 25 JSON expectation coverage')
    return checked

def verify_publication(layers,repo=ROOT):
    directory=repo/HERE.relative_to(ROOT)
    scope=json.loads((directory/'scope.json').read_text())
    require(scope['baselineCommit']==BASELINE,'Accepted main baseline')
    archive=read_archive(repo)
    raw=(directory/'accepted-main.json.gz').read_bytes()
    require(sha(raw)==scope['acceptedMainArchiveSha256'],'Accepted main identity changed')
    identity=json.loads(gzip.decompress(raw))
    require(identity['commit']==BASELINE,'Baseline tree binding')
    require(tree_sha(identity)==BASELINE_TREE,'Exact accepted Git tree')
    for path,before in identity['files'].items():
        actual=repo/path
        require(actual.is_file() and not actual.is_symlink(),'Missing/redirected accepted input: '+path)
        mode='100755' if actual.stat().st_mode&0o111 else '100644'
        require(mode==identity['modes'][path],'Accepted file mode changed: '+path)
        data=actual.read_bytes();expected=archive['transitions'].get(path,[before,before])
        require(expected[0]==before,'Unknown publication predecessor: '+path)
        require([sha(data),blob(data)]==expected[1],'Preserved/reviewed accepted file changed: '+path)
    require(set(archive['transitions'])==set(scope['changedAcceptedFiles']),'Exact changed-path allowlist')
    for path,expected in scope['newFilesSha256'].items():require(sha((repo/path).read_bytes())==expected,'New reviewed input changed: '+path)
    for path,text in archive['before'].items():
        if not re.fullmatch(r'(?:source-vault/easy-hindi/surah-|data/easy-hindi/|app/src/main/assets/easy-hindi/)04[1-5]\.json',path):continue
        old=rows(text.encode(),path);now=rows((repo/path).read_bytes(),path)
        require(list(old)==list(now),'Canonical row order changed')
        require(all(ref in REFS or old[ref]==now[ref] for ref in old),'Outside Para 25 changed: '+path)
    ledger=json.loads((directory/'reading-ledger.json').read_text())
    require([a['ref'] for a in ledger]==REFS,'Two complete reading receipts')
    for a in ledger:
        require(a['readers']==['root','para25_independent_review'],'Two distinct actual readers')
        require(a['finalSourceRowSha256']==row_sha(layers['source'][a['ref']]),'Stale final rereading: '+a['ref'])
    second=json.loads((directory/'independent-reading.json').read_text())
    require(second['status']=='independent_semantic_and_alignment_review_complete'
            and not second['remainingSemanticFindings'],'Independent semantic reading unfinished')
    require([a['ref'] for a in second['coverage']]==REFS,'Independent full coverage')
    for a in second['coverage']:
        for layer,key in [('source','sourceRowSha256'),('expanded','expandedRowSha256'),('runtime','runtimeRowSha256')]:
            require(row_sha(layers[layer][a['ref']])==a[key],'Independent rereading changed: '+a['ref'])
    methods=re.findall(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(',(repo/NATIVE).read_text())
    require(len(methods)==len(set(methods)) and set(methods)==set(identity['nativeMethods'])|ADDED_NATIVE_METHODS,'Complete native inventory; no skipped method')
    require('HUMAN_SCHOLAR_REVIEW_NOT_PERFORMED' in json.loads((repo/'data/easy-hindi/manifest.json').read_text())['reviewStatus'],'Accurate review provenance')
    return dict(preservedAcceptedFiles=len(identity['files']),exactTransitions=len(archive['transitions']),nativeMethods=len(methods))

def main():
    check_runtime_pack(ROOT)
    layers=read_layers()
    result=verify_oracles(layers)
    result.update(verify_publication(layers))
    result['inheritedExpectationUpdates']=verify_lineage()
    result['inheritedInlineExpectationUpdates']=verify_inline_lineage(layers)
    result['retainedJsonExpectations']=verify_retained_expectations(layers)
    print('PASS: '+json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
