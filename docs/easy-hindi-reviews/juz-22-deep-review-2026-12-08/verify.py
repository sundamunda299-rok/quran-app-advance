#!/usr/bin/env python3
"""Verify Para 22's reviewed data and independent ownership expectations offline.

This is a reproducibility/coverage gate, not an automated semantic reading.
The two actual readings and the Arabic/Hindi reasoning are in the review notes.
"""
import copy
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from validate_easy_hindi import canonical_words, check_runtime_pack
from para29_publication import CURRENT_ADDED_METHODS as PARA29_ADDED_METHODS, published_digest, validate_publication as validate_successor_publication
from para22_29_publication import published_edition
from para18_publication import ADDED_METHODS as PARA18_ADDED_METHODS
CURRENT_ADDED_METHODS = PARA29_ADDED_METHODS | PARA18_ADDED_METHODS

REFS=([f'33:{v}' for v in range(31,74)]+[f'34:{v}' for v in range(1,55)]
      +[f'35:{v}' for v in range(1,46)]+[f'36:{v}' for v in range(1,28)])
BASELINE='452e5d322be2a7f0f904bad8ca4215003c4c2fe7'
ACCEPTED_MAIN='da72868e700a417f613155590fb3a2441bf17ccb'
KINDS=('literal','reverse','note','clause','continuation','ellipsis','quotation')

def require(ok,message):
    if not ok: raise ValueError(message)

def sha(raw): return hashlib.sha256(raw).hexdigest()
def row_sha(row): return sha(json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def lexical(c): return unicodedata.category(c)[0] in 'LMN'
def runs(text): return sum(bool(flag) for flag,_ in itertools.groupby(text,lexical))

def rows(raw,path):
    x=json.loads(raw)
    return ({f"{x['surah']}:{v}":r for v,r in x['verses'].items()}
            if path.startswith('app/') else {r['ref']:r for r in x})

def read_layers():
    layers={}
    for name,directory,prefix in [('source','source-vault/easy-hindi','surah-'),
                                   ('expanded','data/easy-hindi',''),
                                   ('runtime','app/src/main/assets/easy-hindi','')]:
        layers[name]={}
        for s in (33,34,35,36):
            p=f'{directory}/{prefix}{s:03}.json'
            layers[name].update({r:v for r,v in rows((ROOT/p).read_bytes(),p).items() if r in REFS})
        require(list(layers[name])==REFS,'Canonical Para 22 scope/order: '+name)
    return layers

def owned_ranges(row):
    offset=0
    for c in row['clauses']:
        groups={l[0]:tuple(range(l[0],l[1]+1)) for l in c['links']}
        for p in c['hindi']:
            additional=p[2] if len(p)==3 and isinstance(p[2],list) else []
            owners=set(itertools.chain.from_iterable(groups.get(n,()) for n in [p[0]]+additional))
            yield offset,offset+len(p[1]),groups.get(p[0],()),owners
            offset+=len(p[1])
        offset+=1
    require(offset-1==len(row['fullAyahEasy']),'Hindi offset mismatch')

def locate(text,anchor,fragment):
    require(text.count(anchor)==1,'Missing/ambiguous anchor: '+anchor)
    require(anchor.count(fragment)==1,'Missing/ambiguous fragment: '+fragment)
    start=text.index(anchor)+anchor.index(fragment)
    return start,start+len(fragment)

def verify_literal(row,case):
    text=row['fullAyahEasy'];expected=set()
    for piece in case['pieces']:
        start,end=locate(text,piece['anchor'],piece['text'])
        expected.update(i for i in range(start,end) if lexical(text[i]))
    actual={i for start,end,_,owners in owned_ranges(row) if case['word'] in owners
            for i in range(start,end) if lexical(text[i])}
    require(actual==expected and expected,f"Literal selection: {case['ref']} w{case['word']}")

def verify_reverse(row,case):
    require(any(case['anchor'] in ''.join(p[1] for p in c['hindi']) for c in row['clauses']),
            f"Reverse anchor crosses clause: {case['ref']} {case['anchor']}")
    start,end=locate(row['fullAyahEasy'],case['anchor'],case['text']);covered=0
    for left,right,primary,_ in owned_ranges(row):
        for i in range(max(start,left),min(end,right)):
            if lexical(row['fullAyahEasy'][i]):
                covered+=1
                require(primary and primary[0]==case['word'],f"Reverse owner: {case['ref']} {case['text']}")
    require(covered>0,'Empty reverse expectation')

def verify_oracles(layers):
    cases={k:json.loads((HERE/f'{k}-cases.json').read_text()) for k in KINDS}
    require(all(cases.values()),'Every independent fixture set is required')
    for kind in ('literal','reverse'):
        require(len({json.dumps(c,sort_keys=True) for c in cases[kind]})==len(cases[kind]),'Duplicate oracle')
        for layer in ('source','runtime'):
            for case in cases[kind]:
                require(case['ref'] in REFS,'Oracle outside Para 22')
                (verify_literal if kind=='literal' else verify_reverse)(layers[layer][case['ref']],case)
    words={(ref,int(w['id'][1:])):w for ref,row in layers['expanded'].items()
           for c in row['clauses'] for w in c['arTokens']}
    canonical=canonical_words(ROOT)
    require(len(words)==2638,'Exactly 2,638 body words must be reviewed')
    runtime_cards={}
    local=continued=neutral=0
    for ref,row in layers['runtime'].items():
        for c in row['clauses']:
            for first,last,context,note,base in c['links']:
                require(first==last,'Every Para 22 Arabic word must select individually')
                runtime_cards[ref,first]=dict(baseMeaning=base,contextMeaning=context,teacherNote=note)
            for part in c['hindi']:
                if part[0]: local+=runs(part[1])
                elif len(part)==3:
                    require(isinstance(part[2],str),'Continuation must identify its exact source word')
                    continued+=runs(part[1])
                else: neutral+=runs(part[1])
    require(runtime_cards.keys()==words.keys(),'Complete runtime word-card coverage')
    for (ref,n),w in words.items():
        require(w['text']==canonical[ref][n-1],f'Canonical Arabic changed: {ref} w{n}')
        for field in ('baseMeaning','contextMeaning','teacherNote'):
            require(w[field].strip() and runtime_cards[ref,n][field]==w[field],f'Runtime card mismatch: {ref} w{n} {field}')
        require(w.get('meaningScope')!='aligned_phrase' and w.get('baseMeaningScope')!='aligned_phrase','Grouped word meaning')
    for case in cases['note']:
        w=words[case['ref'],case['word']]
        require(w['baseMeaning']==case['base'] and w['contextMeaning']==case['context'],f"Card meanings: {case['ref']} w{case['word']}")
        require(case['noteContains'] in w['teacherNote'],f"Card explanation: {case['ref']} w{case['word']}")
    for case in cases['clause']:
        for layer in ('runtime','expanded'):
            row=layers[layer][case['ref']]
            actual=[([c['links'][0][0],c['links'][-1][1]] if layer=='runtime' else [c['startWord'],c['endWord']]) for c in row['clauses']]
            require(actual==case['ranges'],f"Clause ranges: {case['ref']} {actual}")
    for layer in ('source','runtime'):
        actual_cont=[];actual_neutral=[]
        for ref,row in layers[layer].items():
            for c in row['clauses']:
                for part in c['hindi']:
                    if part[0] or not any(map(lexical,part[1])): continue
                    if len(part)==3:
                        actual_cont.append((ref,part[1].strip(),part[2]))
                        require('35:19' in c['note'] and 'बराबर' in c['note'],'Visible continuation explanation')
                    else:
                        actual_neutral.append((ref,part[1].strip().rstrip('।,?')))
                        require('अलग अरबी शब्द' in c['note'],'Visible ellipsis explanation')
                        if ref=='33:55': require('33:53' in c['note'],'Veil antecedent is 33:53')
        require(actual_cont==[(c['ref'],c['text'],c['target']) for c in cases['continuation']],f'Only reviewed continuations: {layer}')
        require(actual_neutral==[(c['ref'],c['text']) for c in cases['ellipsis']],f'Only reviewed ellipses: {layer}')
    for case in cases['quotation']:
        for layer in layers.values():
            if 'ref' in case:
                text=layer[case['ref']]['fullAyahEasy']
                require(text.count('“')==case['openCount'] and text.count('”')==case['closeCount'],'Quotation counts: '+case['ref'])
                for key,fn in [('contains',lambda x,y:y in x),('endsWith',str.endswith),('startsWith',str.startswith)]:
                    if key in case: require(fn(text,case[key]),'Quotation boundary: '+case['ref'])
            else:
                refs=case['continuousRefs']
                require(refs==REFS[REFS.index(refs[0]):REFS.index(refs[-1])+1],'Continuous quotation scope')
                text=' '.join(layer[ref]['fullAyahEasy'] for ref in refs)
                require(text.count('“')==text.count('”')==1,'Single continued quotation')
                require('“' in layer[case['openRef']]['fullAyahEasy'] and '”' in layer[case['closeRef']]['fullAyahEasy'],'Quotation source/end')
                require(all('”' not in layer[ref]['fullAyahEasy'] for ref in refs[:-1]),'Premature quotation close')
    return dict(ayahs=169,bodyWords=len(words),openingWords=12,localHindiBodyTargets=local,
                continuedHindiTargets=continued,neutralHindiTargets=neutral,
                **{k+'Cases':len(v) for k,v in cases.items()})

def verify_publication(layers):
    scope=json.loads((HERE/'scope.json').read_text())
    require(scope['baselineCommit']==BASELINE,'Accepted main baseline identity')
    require(scope['acceptedMainCommit']==ACCEPTED_MAIN,'Exact concurrently accepted Para 19 publication')
    raw=(HERE/'baseline.json.gz').read_bytes()
    require(sha(raw)==scope['baselineArchiveSha256'],'Pinned baseline changed')
    old=json.loads(gzip.decompress(raw))
    for path,text in old.items():
        before=rows(text.encode(),path);after=rows((ROOT/path).read_bytes(),path)
        require(list(before)==list(after),'Canonical row order changed: '+path)
        require(all(ref in REFS or before[ref]==after[ref] for ref in before),'Outside-Para-22 row changed: '+path)
    for path,expected in scope['preservedFilesSha256'].items():
        require(sha((ROOT/path).read_bytes())==published_digest(path,expected),'Preserved input changed: '+path)
    for path,expected in scope['finalFilesSha256'].items():
        require(sha((ROOT/path).read_bytes())==published_digest(path,expected),'Reviewed input changed: '+path)
    ledger=json.loads((HERE/'reading-ledger.json').read_text())
    require([entry['ref'] for entry in ledger]==REFS,'Complete two-reader ledger')
    for entry in ledger:
        require(entry['finalSourceRowSha256']==row_sha(layers['source'][entry['ref']]),'Accepted reading row changed: '+entry['ref'])
        require(entry['readers']==['root','para22_second_review'],'Two actual independent readers required')
    native=(ROOT/'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java').read_text()
    methods=re.findall(r'@Test(?:\s*\([^)]*\))?\s+public\s+void\s+(\w+)\s*\(',native)
    require(len(methods)==len(set(methods))==len(scope['nativeMethodNames'])+len(CURRENT_ADDED_METHODS)
            and set(methods)==set(scope['nativeMethodNames'])|CURRENT_ADDED_METHODS,'Complete enabled native inventory')
    manifest=json.loads((ROOT/'app/src/main/assets/easy-hindi/manifest.json').read_text())
    require(manifest['version']==published_edition(scope['edition'])
            and manifest['paraTwentyTwoWordReview']['edition']==scope['edition'],'Published Hindi edition')
    require(manifest['paraTwentyTwoWordReview']['independentReadings']==2,'Review manifest')
    validate_successor_publication(ROOT)
    baseline_source={ref:r for path,text in old.items() if path.startswith('source-vault/') for ref,r in rows(text.encode(),path).items()}
    rejected=0
    for case in json.loads((HERE/'literal-cases.json').read_text()):
        try: verify_literal(baseline_source[case['ref']],case)
        except ValueError: rejected+=1
    require(rejected>=60,'Independent oracles must reject actual original ownership/translation defects')
    return scope, rejected

def main():
    check_runtime_pack(ROOT)
    layers=read_layers()
    result=verify_oracles(layers)
    scope,rejected=verify_publication(layers)
    require(result==scope['coverage'],'Frozen coverage differs')
    result.update(baselineLiteralFailures=rejected,acceptedPara22NativeMethods=len(scope['nativeMethodNames']),
                  nativeMethods=len(scope['nativeMethodNames'])+len(CURRENT_ADDED_METHODS))
    print(json.dumps(result,ensure_ascii=False,sort_keys=True))
    print('PASS: Para 22 reviewed words, exact selections, continuations, quotations and preservation')

if __name__=='__main__': main()
