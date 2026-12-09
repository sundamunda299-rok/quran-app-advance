#!/usr/bin/env python3
"""Verify the fresh Para 2 reading and its independently authored tap oracles.

The reading records describe actual reviewer reading. This program only checks
identities, coverage, semantic regression cases and shipped-format agreement.
Actual Android MotionEvent execution remains a separate native gate.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
DIRECTORY=HERE.relative_to(ROOT).as_posix()
BASELINE='c83ce2e6da8cac3f3982211cea2a14fb8cf67980'
PATHS=('source-vault/easy-hindi/surah-002.json','data/easy-hindi/002.json','app/src/main/assets/easy-hindi/002.json')
CHANGED_REFS=['2:'+str(n) for n in (143,146,150,153,154,157,160,165,169,177,184,185,197,201,206,213,234,237,247,248)]
FIXTURE_FILES={'literal':'native-literal-cases.json','reverse':'native-reverse-cases.json','note':'native-card-cases.json'}

def require(value,message):
    if not value: raise ValueError(message)

def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);sys.modules[name]=result;spec.loader.exec_module(result);return result

def helpers(root=ROOT):
    return module('para2_fresh_format_helpers',Path(root)/'docs/easy-hindi-reviews/juz-14-fresh-reread-2026-12-09/verify.py')

def refs(): return [f'2:{n}' for n in range(142,253)]

def load(root=ROOT,baseline=False):
    def read(path):
        return subprocess.check_output(['git','show',BASELINE+':'+path],cwd=root) if baseline else (Path(root)/path).read_bytes()
    return [json.loads(read(path)) for path in PATHS]

def scope_checks(before,after):
    changed={};preserved=0
    for kind,a,b in zip(('source','export','runtime'),before,after):
        if kind=='runtime':
            require({k:v for k,v in a.items() if k!='verses'}=={k:v for k,v in b.items() if k!='verses'},'Runtime envelope changed')
            require(list(a['verses'])==list(b['verses'])==[str(n) for n in range(1,287)],'Runtime ayah inventory changed')
            pairs=[(f'2:{n}',a['verses'][str(n)],b['verses'][str(n)]) for n in range(1,287)]
        else:
            require([r['ref'] for r in a]==[r['ref'] for r in b]==[f'2:{n}' for n in range(1,287)],'Source/export ayah inventory changed')
            pairs=[(x['ref'],x,y) for x,y in zip(a,b)]
        changed[kind]=[]
        for ref,old,new in pairs:
            if ref not in refs():
                require(old==new,'Out-of-scope ayah changed: '+kind+' '+ref);preserved+=1
            elif old!=new:changed[kind].append(ref)
        require(changed[kind]==CHANGED_REFS,'Unexpected reviewed changes in '+kind)
    require(preserved==525,'Adjacent para preservation count differs')
    return {'changed':changed,'preservedAdjacentLayerRows':preserved}

def content_checks(layers,canonical,helper):
    source,export,runtime=layers
    views={};counts={'ayahs':0,'arabicWords':0,'runtimeClauses':0,'cardTripletsCompared':0,'hindiSegments':0,'sharedSegments':0,'unlinkedLexicalSegments':0,'phraseGroups':0}
    for ref in refs():
        n=int(ref.split(':')[1]);a,e,c=source[n-1],export[n-1],runtime['verses'][str(n)]
        require(a['ref']==e['ref']==ref,'Coordinate mismatch: '+ref)
        for key in ('fullAyahEasy','teacherSummary'):
            require(a[key]==e[key]==c[key],'Source/export/runtime '+key+' mismatch: '+ref)
        require(' '.join(cl['clauseHindi'] for cl in a['clauses'])==a['fullAyahEasy'],'Authored paragraph differs from clauses: '+ref)
        view=helper.verse_view(c);views[ref]=view
        tokens=[t for cl in e['clauses'] for t in cl['arTokens']]
        require([t['id'] for t in tokens]==[f'w{i}' for i in range(1,len(canonical[ref])+1)],'Missing/duplicated Arabic word: '+ref)
        require([t['text'] for t in tokens]==canonical[ref],'Canonical Arabic altered: '+ref)
        require(c['wordCount']==len(tokens),'Runtime Arabic count differs: '+ref)
        require(len(e['clauses'])==len(c['clauses']),'Runtime/export clause count differs: '+ref)
        for ec,cc in zip(e['clauses'],c['clauses']):
            require((ec['startWord'],ec['endWord'],ec['clauseHindi'])==(cc['links'][0][0],cc['links'][-1][1],''.join(x[1] for x in cc['hindi'])),'Runtime/export clause differs: '+ref)
            links={x[0]:x for x in cc['links']}
            def link_id(start):
                first,last=links[start][:2];return f'w{first}' if first==last else f'g{first}_{last}'
            require(len(ec['hiTokens'])==len(cc['hindi']),'Hindi segment count differs: '+ref)
            for et,ct in zip(ec['hiTokens'],cc['hindi']):
                require(et['text']==ct[1] and et['linkId']==(link_id(ct[0]) if ct[0] else None),'Primary Hindi owner differs: '+ref)
                extras=ct[2] if len(ct)==3 and ct[0] else []
                require(et.get('sharedLinkIds',[])==[link_id(v) for v in extras],'Shared Hindi owner differs: '+ref)
                require(et.get('sharedWordIds',[])==[f'w{w}' for v in extras for w in range(links[v][0],links[v][1]+1)],'Shared Arabic member differs: '+ref)
                primary=list(range(links[ct[0]][0],links[ct[0]][1]+1)) if ct[0] else []
                require(et.get('wordIds',[])==([f'w{w}' for w in primary] if len(primary)>1 else []),'Primary Arabic group differs: '+ref)
            counts['phraseGroups']+=sum(l[0]!=l[1] for l in cc['links'])
        for t in tokens:
            w=int(t['id'][1:]);card={'base':t['baseMeaning'],'context':t['contextMeaning'],'note':t['teacherNote']}
            require(view['cards'][w]==card,f'Runtime/export word card differs: {ref} w{w}')
            require(helper.selected_offsets(view,w),f'Arabic word has no lexical Hindi target: {ref} w{w}')
            counts['cardTripletsCompared']+=1
        for span in view['spans']:
            if any(helper.lexical(ch) for ch in span['text']):
                require(span['owners'] and span['primary'],'Unlinked Hindi lexical fragment: '+ref)
                require(span['continuedFrom'] is None,'Unexpected earlier-ayah substitute owner: '+ref)
            counts['sharedSegments']+=len(span['owners'])>len(span['primary'])
        counts['ayahs']+=1;counts['arabicWords']+=len(tokens);counts['runtimeClauses']+=len(c['clauses']);counts['hindiSegments']+=len(view['spans'])
    require((counts['ayahs'],counts['arabicWords'],counts['cardTripletsCompared'])==(111,2579,2579),'Complete Para 2 coverage differs')
    return views,counts

def fixture_checks(root,layers,views,helper):
    directory=Path(root)/DIRECTORY
    fixtures={k:json.loads((directory/f).read_text()) for k,f in FIXTURE_FILES.items()}
    require(len(fixtures['literal'])==43 and len(fixtures['reverse'])==50 and len(fixtures['note'])==32,'Independent fixture inventory changed')
    result=helper.fixture_checks(views,fixtures)
    require(not result['failures'],'Independent expectations failed: '+json.dumps(result['failures'],ensure_ascii=False))
    clauses=json.loads((directory/'native-clause-cases.json').read_text())
    require(len(clauses)==9,'Complete-clause fixture inventory differs')
    for case in clauses:
        n=int(case['ref'].split(':')[1])
        matches=[c for c in layers[1][n-1]['clauses'] if (c['startWord'],c['endWord'],c['clauseHindi'])==(case['startWord'],case['endWord'],case['hindi'])]
        require(len(matches)==1,'Reviewed complete clause changed or split: '+case['ref'])
    result['counts']['completeClauseCasesPassed']=len(clauses)
    return result['counts']

def reading_checks(root,layers,before):
    directory=Path(root)/DIRECTORY
    ledger=json.loads((directory/'reading-ledger.json').read_text())
    require([x['ref'] for x in ledger]==refs(),'Reading ledger omits or duplicates an ayah')
    receipts={}
    for filename in ('primary-142-180.json','primary-181-216.json','primary-217-252.json','peer-142-180.json','peer-181-216.json','peer-217-252.json'):
        data=json.loads((directory/filename).read_text());receipts[filename]=data
    finals={}
    for path in sorted(directory.glob('final-reading-*.json')):
        data=json.loads(path.read_text())
        for row in data['readings']:
            require(row['ref'] not in finals,'Duplicate final source rereading')
            finals[row['ref']]=(data['reviewer'],row)
    require(set(finals)==set(CHANGED_REFS),'Changed-row rereading inventory differs')
    for item in ledger:
        ref=item['ref'];n=int(ref.split(':')[1]);a,e=layers[0][n-1],layers[1][n-1]
        require(item['sourceRowSha256']==digest(a) and item['expandedRowSha256']==digest(e),'Data changed after final reading: '+ref)
        reviewers=[]
        for field in ('primaryReceipt','peerReceipt'):
            rec=receipts[item[field]]
            rows=[r for r in rec['readings'] if r['ref']==ref]
            require(len(rows)==1,'Missing original reading: '+ref)
            row=rows[0];reviewers.append(rec['reviewer'])
            require(row['sourceRowSha256']==digest(before[0][n-1]) and row['expandedRowSha256']==digest(before[1][n-1]),'Original reading identity differs: '+ref)
            require(any(row.get(k) for k in ('observation','meaningReading','notes','meaningObservation','actualReadingObservation')),'Original reading has no semantic observation: '+ref)
        require(reviewers[0]!=reviewers[1],'Readings are not independent: '+ref)
        if ref in finals:
            who,row=finals[ref]
            require(row['sourceRowSha256']==digest(a) and row['expandedRowSha256']==digest(e) and row['observation'].strip(),'Final changed row not reread: '+ref)
            require(who!=reviewers[0],'Final reread must have an independent reader: '+ref)
    return {'ayahsWithTwoActualReadings':len(ledger),'changedRowsWithFinalIndependentRereading':len(finals)}

def verify(root=ROOT):
    root=Path(root);before=load(root,True);layers=load(root);helper=helpers(root)
    validator=module('para2_fresh_validator',root/'tools/validate_easy_hindi.py');canonical=validator.canonical_words(root)
    scope=scope_checks(before,layers);views,counts=content_checks(layers,canonical,helper)
    fixtures=fixture_checks(root,layers,views,helper);readings=reading_checks(root,layers,before)
    return {'status':'PASS','scope':'2:142–252','baseline':BASELINE,'coverage':counts,'preservation':scope,'independentFixtures':fixtures,'readings':readings,'physicalDeviceTestPerformed':False}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=ROOT);parser.add_argument('--output',type=Path);args=parser.parse_args()
    result=verify(args.root);text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    if args.output:args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text)
    print(text,end='')
if __name__=='__main__':main()
