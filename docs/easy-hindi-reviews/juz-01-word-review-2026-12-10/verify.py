#!/usr/bin/env python3
"""Check Para 1 authored source, published cards, and independent semantic cases.

The literal fixtures are written by the readers. They are never generated from
the alignment under test. Structural traversal is a separate, weaker check.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

if not __debug__:
    raise RuntimeError('Run verification without Python -O; its assertions are required.')

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from validate_easy_hindi import canonical_words, check_row
from easy_hindi_notes import enrich
from easy_hindi_clauses import refine
from build_easy_hindi import expanded, runtime_clause, FATIHA_SUMMARIES

EXPECTED_REFS={f'1:{i}' for i in range(1,8)}|{f'2:{i}' for i in range(1,142)}
CASE_MINIMUMS={'literal':193,'reverse':187,'note':92,'neutral':5,'clause':12}
# These are the separately proposed and independently approved resumed deltas.
# They do not replace the original readers' observations or accepted hashes.
RESUMED_CORRECTION_REFS={f'2:{n}' for n in (47,54,55,61,63,85,102)}
RESUMED_PROPOSAL='resumed-corrections.json'
RESUMED_APPROVAL='resumed-corrections-approval.json'
RESUMED_CASE_KEYS={'literal':'literalCases','reverse':'reverseCases',
                   'note':'noteCases','clause':'clauseCases'}
# These are the completed review assignments, not names supplied by coverage.json.
A_REFS={f'1:{i}' for i in range(1,8)}|{f'2:{i}' for i in range(1,46)}
B_REFS={f'2:{i}' for i in range(46,96)}
ROOT_REFS={f'2:{i}' for i in range(96,142)}
READING_FILES={
    'reviewer-a-reading.json':('review_001_045','rows','readingNote',A_REFS),
    'reviewer-b-reading.json':('review_046_095','ayahs','observation',B_REFS),
    'root-reading.json':('root','ayahs','observation',ROOT_REFS),
    'reviewer-b-cross-review-a.json':('review_046_095','entries','observation',A_REFS),
    'runtime-second-reading-046-070.json':('/root/runtime_audit','rows','observations',{f'2:{i}' for i in range(46,71)}),
    'root-second-reading-071-095.json':('root','ayahs','observation',{f'2:{i}' for i in range(71,96)}),
    'reviewer-a-cross-review-root.json':('review_001_045','entries','observation',ROOT_REFS),
}

def read(path): return json.loads(path.read_text())
def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def lexical(char): return unicodedata.category(char)[0] in 'LMN'
def lex_positions(text): return {i for i,c in enumerate(text) if lexical(c)}
def locate(text,anchor,piece):
    assert text.count(anchor)==1, ('anchor must be unique',anchor,text)
    assert anchor.count(piece)==1, ('piece must be unique within anchor',anchor,piece)
    start=text.index(anchor)+anchor.index(piece)
    return {i for i in range(start,start+len(piece)) if lexical(text[i])}

def unique_records(records, expected_refs, label):
    assert isinstance(records,list) and len(records)==len(expected_refs),(label,'record count')
    assert len({r['ref'] for r in records})==len(records),(label,'duplicate ref')
    assert {r['ref'] for r in records}==expected_refs,(label,'ref coverage')
    return {r['ref']:r for r in records}

def review_bytes(path):
    """Read exact proposal/approval bytes, not a reconstructed JSON digest."""
    return path.read_bytes()

def unique_json(raw):
    def pairs(items):
        result={}
        for key,value in items:
            assert key not in result,('duplicate resumed JSON key',key)
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs)

def resumed_corrections():
    """Authenticate explicit successors without restamping old reading evidence.

    The approval binds the exact original proposal bytes and independently
    recorded decisions. The publication seal separately fixes both entire files,
    including those observations. Original candidate and final source identity
    are checked against the corresponding rows in check_coverage().
    """
    proposed_bytes=review_bytes(HERE/RESUMED_PROPOSAL)
    proposal=unique_json(proposed_bytes)
    approval=unique_json(review_bytes(HERE/RESUMED_APPROVAL))
    proposal_keys={'status','reviewer','date','changes','comparison'}
    assert proposal_keys<=set(proposal)<=proposal_keys|{'schema'},'resumed proposal schema'
    assert proposal.get('schema',1)==1,'resumed proposal schema version'
    assert proposal['status']=='PROPOSED_NEW_RESUMED_FINDING_NOT_APPLIED','resumed proposal status must remain original'
    assert proposal['reviewer']=='content_recheck','resumed proposal reviewer'
    assert proposal['date']=='2026-12-10' and isinstance(proposal['comparison'],str) and proposal['comparison'].strip(),'resumed proposal provenance'
    assert set(approval)=={'schema','status','reviewer','date','proposalFile','proposalSha256','changes'},'resumed approval schema'
    assert approval['schema']==1 and approval['status']=='APPROVED_RESUMED_CORRECTIONS','resumed approval status'
    assert approval['reviewer']=='root' and approval['reviewer']!=proposal['reviewer'],'independent resumed approver required'
    assert approval['date']=='2026-12-10' and approval['proposalFile']==RESUMED_PROPOSAL,'resumed approval provenance'
    assert approval['proposalSha256']==hashlib.sha256(proposed_bytes).hexdigest(),'resumed proposal exact-byte approval hash'
    changes=unique_records(proposal['changes'],RESUMED_CORRECTION_REFS,'resumed proposal')
    decisions=unique_records(approval['changes'],RESUMED_CORRECTION_REFS,'resumed approval')
    for ref,change in changes.items():
        assert set(change)=={'ref','before','after','reasons',*RESUMED_CASE_KEYS.values()},(ref,'resumed correction schema')
        before,after=change['before'],change['after']
        assert isinstance(before,dict) and isinstance(after,dict) and before.get('ref')==after.get('ref')==ref,(ref,'resumed row identities')
        assert before!=after,(ref,'resumed correction must change its row')
        for row in (before,after):
            assert {'ref','fullAyahEasy','teacherSummary','clauses','authoringStatus'}<=set(row)<={'ref','fullAyahEasy','teacherSummary','clauses','authoringStatus','wordMeanings'},(ref,'complete resumed source row required')
            assert isinstance(row['clauses'],list) and row['clauses'],(ref,'resumed clauses required')
        assert isinstance(change['reasons'],list) and change['reasons'] and all(isinstance(reason,str) and reason.strip() for reason in change['reasons']),(ref,'resumed correction reasons')
        decision=decisions[ref]
        assert set(decision)=={'ref','beforeSha256','afterSha256','observation'},(ref,'resumed decision schema')
        assert isinstance(decision['observation'],str) and decision['observation'].strip(),(ref,'independent resumed observation required')
        assert decision['beforeSha256']==digest(before),(ref,'approved resumed predecessor digest')
        assert decision['afterSha256']==digest(after),(ref,'approved resumed successor digest')
        for kind,key in RESUMED_CASE_KEYS.items():
            cases=change[key]
            assert isinstance(cases,list),(ref,kind,'resumed case list required')
            for case in cases:
                assert isinstance(case,dict) and case.get('ref')==ref,(ref,kind,'resumed fixture scope')
        assert any(change[key] for key in RESUMED_CASE_KEYS.values()),(ref,'resumed independent expectations required')
    return changes

def check_word_targets(ref, selected, count):
    assert set(selected)==set(range(1,count+1)),(ref,'missing Arabic target')
    assert all(selected[word] for word in selected),(ref,'word linked only to punctuation')

def check_coverage(raw, canonical):
    # Missing or incomplete records must fail; publication never skips this gate.
    coverage=read(HERE/'coverage.json')
    assert coverage['ayahCount']==148 and coverage['bodyWordCount']==2522
    assert coverage['independentCompleteReadingsPerAyah']==2
    assert coverage['changedFieldsRereadAfterCrossReview'] is True
    assert coverage['automatedSemanticReading'] is False
    records=unique_records(coverage['ayahs'],EXPECTED_REFS,'coverage')
    successors=resumed_corrections()
    receipts={}
    for name,(reader,key,observation,refs) in READING_FILES.items():
        payload=read(HERE/name)
        assert payload.get('reviewer',payload.get('reader'))==reader,(name,'reader identity')
        entries=unique_records(payload[key],refs,name)
        if 'unresolvedFindings' in payload:
            assert payload['unresolvedFindings']==[],(name,'unresolved findings')
        if 'coverage' in payload:
            assert payload['coverage']['unresolvedFindings']==0,(name,'unresolved findings')
        if 'findings' in payload:
            assert all(f['status']=='resolved' for f in payload['findings']),(name,'unresolved findings')
        for ref,entry in entries.items():
            assert isinstance(entry[observation],str) and entry[observation].strip(),(name,ref,'observation')
            for count_key in ['wordCount','bodyWords']:
                if count_key in entry:assert entry[count_key]==len(canonical[ref]),(name,ref,'word count')
            if 'verdict' in entry:assert entry['verdict']=='accepted',(name,ref,'verdict')
            if 'decision' in entry:assert entry['decision']=='accepted',(name,ref,'decision')
            if 'unresolvedFinding' in entry:assert entry['unresolvedFinding'] is False,(name,ref)
        receipts[name]=entries
    for ref,record in records.items():
        first='reviewer-a-reading.json' if ref in A_REFS else 'reviewer-b-reading.json' if ref in B_REFS else 'root-reading.json'
        second=('reviewer-b-cross-review-a.json' if ref in A_REFS else
                'runtime-second-reading-046-070.json' if ref in READING_FILES['runtime-second-reading-046-070.json'][3] else
                'root-second-reading-071-095.json' if ref in B_REFS else 'reviewer-a-cross-review-root.json')
        assert (record['firstReadingFile'],record['secondReadingFile'])==(first,second),(ref,'reading assignments')
        assert record['firstReader']==READING_FILES[first][0]
        assert record['secondReader']==READING_FILES[second][0]
        assert record['firstReader']!=record['secondReader']
        assert record['wordCount']==len(canonical[ref]),(ref,'word count')
        assert record['verdict']=='accepted' and record['unresolvedFindings']==[],(ref,'acceptance')
        before,after=receipts[first][ref],receipts[second][ref]
        assert record['firstReadingObservation']==before[READING_FILES[first][2]],(ref,'first observation')
        assert record['secondReadingObservation']==after[READING_FILES[second][2]],(ref,'second observation')
        assert record['baselineSourceSha256']==before['sourceSha256'],(ref,'first receipt hash')
        if 'reviewedOriginalSha256' in after:
            assert after['reviewedOriginalSha256']==before['sourceSha256'],(ref,'reviewed original')
        accepted=after.get('reviewedCandidateSha256',after.get('candidateSourceSha256'))
        assert accepted and accepted==record['reviewedSourceSha256'],(ref,'final independent receipt hash')
        if ref in successors:
            change=successors[ref]
            assert digest(change['before'])==accepted,(ref,'resumed successor predecessor differs from original accepted reading')
            assert raw[ref]==change['after'],(ref,'resumed successor differs from current source')
        else:
            assert accepted==digest(raw[ref]),(ref,'final independent receipt hash')

def protected_path(path):
    if path.startswith(('app/src/main/java/','core/src/main/java/')):
        return path.endswith('.java')
    if path.startswith(('app/src/main/assets/fonts/','source-vault/tanzil/','source-vault/translations/')):
        return True
    match=re.fullmatch(r'(?:source-vault/easy-hindi/surah-|app/src/main/assets/easy-hindi/|data/easy-hindi/)(\d{3})\.json',path)
    return bool(match and 3<=int(match[1])<=114)

def check_scope():
    baseline=read(HERE/'scope-baseline.json')
    assert baseline['allowedContentScope']==['1:1–1:7','2:1–2:141']
    parent=baseline['acceptedParent']
    assert isinstance(parent,str) and re.fullmatch(r'[0-9a-f]{40}',parent),'full accepted parent required'
    assert subprocess.check_output(['git','cat-file','-t',parent],cwd=ROOT).strip()==b'commit'
    tree=subprocess.check_output(['git','ls-tree','-r','-z',parent],cwd=ROOT)
    protected={}
    for entry in tree.split(b'\0'):
        if not entry:continue
        meta,path=entry.split(b'\t',1);path=path.decode();mode,kind,oid=meta.decode().split()
        if protected_path(path):
            assert kind=='blob' and mode in ('100644','100755'),(path,'regular protected file')
            protected[path]=oid
    assert protected and set(baseline['unchangedFiles'])==set(protected),'protected baseline inventory'
    current={str(p.relative_to(ROOT)) for family in ['app/src/main/java','core/src/main/java',
             'app/src/main/assets/fonts','source-vault/tanzil','source-vault/translations',
             'source-vault/easy-hindi','app/src/main/assets/easy-hindi','data/easy-hindi']
             for p in (ROOT/family).rglob('*') if p.is_file() and protected_path(str(p.relative_to(ROOT)))}
    assert current==set(protected),'protected working-tree inventory'
    for path,oid in protected.items():
        target=ROOT/path;assert not target.is_symlink(),(path,'protected symlink')
        content=target.read_bytes()
        assert hashlib.sha256(content).hexdigest()==baseline['unchangedFiles'][path],(path,'scope hash')
        blob=b'blob '+str(len(content)).encode()+b'\0'+content
        assert hashlib.sha1(blob).hexdigest()==oid,(path,'accepted-parent blob')
    def original(path):return json.loads(subprocess.check_output(['git','show',parent+':'+path],cwd=ROOT))
    path='source-vault/easy-hindi/surah-002.json'
    tail=read(ROOT/path)[141:]
    assert tail==original(path)[141:],'outside-scope authored Baqarah'
    assert digest(tail)==baseline['baqarahOutsideScopeSha256']
    path='data/easy-hindi/002.json'
    assert read(ROOT/path)[141:]==original(path)[141:],'outside-scope expanded Baqarah'
    path='app/src/main/assets/easy-hindi/002.json'
    current,accepted=read(ROOT/path)['verses'],original(path)['verses']
    assert {k:v for k,v in current.items() if int(k)>141}=={k:v for k,v in accepted.items() if int(k)>141},'outside-scope runtime Baqarah'

def load(candidate=False):
    source=read(ROOT/'source-vault/easy-hindi/surah-002.json')
    unique_records(source,{f'2:{i}' for i in range(1,287)},'authored Baqarah')
    fatiha=read(ROOT/'app/src/main/assets/fatiha-hindi.json')['verses']
    assert set(fatiha)=={str(i) for i in range(1,8)},'Fatiha verse coverage'
    if candidate:
        for name in ['reviewer-a-proposals.json','reviewer-b-proposals.json','root-proposals.json']:
            payload=read(HERE/name)
            for change in payload.get('changes',payload.get('proposals',[])):
                assert change['ref'] in EXPECTED_REFS and change['ref'].startswith('2:'),('proposal scope',change['ref'])
                n=int(change['ref'].split(':')[1])
                before=change.get('before',change.get('original'))
                after=change.get('after',change.get('replacement'))
                assert after['ref']==change['ref'] and before['ref']==change['ref']
                assert source[n-1]==before, ('candidate before mismatch',change['ref'])
                source[n-1]=after
        for change in read(HERE/'reviewer-a-fatiha-proposals.json')['proposals']:
            assert change['ref'] in A_REFS and change['ref'].startswith('1:'),('Fatiha proposal scope',change['ref'])
            n=change['ref'].split(':')[1]
            assert fatiha[n]==change['original']
            fatiha[n]=change['replacement']
    canonical=canonical_words(ROOT)
    rows={}
    raw={}
    for n in range(1,8):
        clauses=copy.deepcopy(fatiha[str(n)])
        meanings={}
        for clause in clauses:
            clause['startWord']=clause['links'][0][0]
            clause['endWord']=clause['links'][-1][1]
            clause['clauseHindi']=''.join(s[1] for s in clause['hindi'])
            clause.setdefault('connector',None)
            meanings.update(copy.deepcopy(clause.get('wordMeanings',{})))
            for link in clause['links']:
                if link[0]==link[1] and len(link)>=5:
                    meanings.setdefault(str(link[0]),{})['baseMeaning']=link[4]
        row={'ref':f'1:{n}','teacherSummary':FATIHA_SUMMARIES[n-1],
             'fullAyahEasy':' '.join(c['clauseHindi'] for c in clauses),'clauses':clauses,
             'wordMeanings':meanings}
        raw[row['ref']]=copy.deepcopy(fatiha[str(n)])
        enrich(row,canonical[row['ref']]);check_row(row,canonical)
        rows[row['ref']]=row
    for original in source[:141]:
        row=copy.deepcopy(original);raw[row['ref']]=copy.deepcopy(original)
        enrich(refine(row),canonical[row['ref']]);check_row(row,canonical)
        rows[row['ref']]=row
    return rows,raw,canonical

def model(row):
    text=''; owners=[]; selects={}; tokens={}
    for c in row['clauses']:
        if text: text+=' ';owners.append([])
        groups={l[0]:list(range(l[0],l[1]+1)) for l in c['links']}
        for s in c['hindi']:
            ids=[]
            if s[0]:
                for anchor in [s[0]]+(s[2] if len(s)>2 else []):
                    for word in groups[anchor]:
                        if word not in ids: ids.append(word)
            start=len(text);text+=s[1];owners.extend([ids]*len(s[1]))
            for word in ids:
                selects.setdefault(word,set()).update(i for i in range(start,len(text)) if lexical(text[i]))
    assert text==row['fullAyahEasy'],row['ref']
    return text,owners,selects

def fixtures(candidate):
    out={name:read(HERE/('reviewer-a-'+name+'-cases.json')) if name!='neutral' else []
         for name in ['literal','reverse','note','neutral','clause']}
    for name in ['reviewer-b-expectations.json','root-expectations.json']:
        data=read(HERE/name)
        for key in out:out[key].extend(data.get(key,[]))
    for name,minimum in CASE_MINIMUMS.items():
        assert isinstance(out[name],list) and len(out[name])>=minimum,(name,'reviewed fixture coverage')
        assert len({digest(case) for case in out[name]})==len(out[name]),(name,'duplicate fixture')
    # Do not let newly added cases conceal a missing original expectation.
    # Approved additions compose in proposal order; the old reader files stay exact.
    for change in resumed_corrections().values():
        for kind,key in RESUMED_CASE_KEYS.items():
            out[kind].extend(change[key])
    for name,cases in out.items():
        assert len({digest(case) for case in cases})==len(cases),(name,'duplicate composed fixture')
    if not candidate:
        published={name:read(HERE/(name+'-cases.json')) for name in CASE_MINIMUMS}
        assert published==out,'published fixtures differ from independent reader fixtures'
    return out

def run(candidate=False):
    rows,raw,canonical=load(candidate)
    assert len(rows)==148
    assert sum(len(canonical[ref]) for ref in rows)==2522
    expected_refs=EXPECTED_REFS
    assert set(rows)==expected_refs
    cases=fixtures(candidate)
    models={ref:model(row) for ref,row in rows.items()}
    exports={ref:expanded(row,canonical[ref]) for ref,row in rows.items()}
    cards={ref:{int(t['id'][1:]):t for c in row['clauses'] for t in c['arTokens']}
           for ref,row in exports.items()}
    failures=[]
    def test(label,operation):
        try:operation()
        except (AssertionError,KeyError,ValueError,StopIteration) as error:failures.append([label,str(error)])
    def literal_case(case):
        text,_,selected=models[case['ref']]
        assert isinstance(case['pieces'],list) and case['pieces'],'literal pieces required'
        expected=set()
        for p in case['pieces']:
            positions=locate(text,p['anchor'],p['text'])
            assert positions,'literal piece needs lexical text'
            expected|=positions
        actual=selected[case['word']]
        assert actual==expected,{'expected':''.join(text[i] for i in sorted(expected)),
                                 'actual':''.join(text[i] for i in sorted(actual))}
    def reverse_case(case):
        text,owners,_=models[case['ref']]
        primary_groups={link[0]:list(range(link[0],link[1]+1))
                        for clause in rows[case['ref']]['clauses'] for link in clause['links']}
        positions=locate(text,case['anchor'],case['text'])
        assert positions
        assert isinstance(case['expectedWords'],list) and case['expectedWords']
        assert all(type(w) is int for w in case['expectedWords'])
        assert case['expectedWords'][0]==case['word']
        for i in positions:
            assert owners[i],('neutral fragment cannot be a reverse target',case)
            actual=primary_groups[owners[i][0]]
            assert actual==case['expectedWords'],(text[i],actual,case['expectedWords'])
            if 'contributingWords' in case:
                assert owners[i]==case['contributingWords'],('forward contributors',owners[i],case['contributingWords'])
    def note_case(case):
        token=cards[case['ref']][case['word']]
        assert token['baseMeaning']==case['base'],('base',token['baseMeaning'],case['base'])
        assert token['contextMeaning']==case['context'],('context',token['contextMeaning'],case['context'])
        assert case['noteContains'] in token['teacherNote'],('note',token['teacherNote'],case['noteContains'])
    neutral_positions={ref:set() for ref in rows}
    def neutral_case(case):
        assert case['expectedWords']==[] and case['reason'].strip()
        text,owners,_=models[case['ref']]
        positions=locate(text,case['anchor'],case['text'])
        assert positions
        for i in positions:assert owners[i]==[],owners[i]
        assert not neutral_positions[case['ref']]&positions,('duplicate neutral',case)
        neutral_positions[case['ref']]|=positions
    def clause_case(case):
        assert type(case['firstWord']) is int and type(case['lastWord']) is int
        assert case['noteContains'].strip(),'clause note expectation must be meaningful'
        clause=next(c for c in rows[case['ref']]['clauses'] if c['startWord']==case['firstWord'])
        assert clause['endWord']==case['lastWord'],clause['endWord']
        assert case['noteContains'] in clause['note'],clause['note']
    for key,operation in [('literal',literal_case),('reverse',reverse_case),('note',note_case),('neutral',neutral_case),('clause',clause_case)]:
        for index,case in enumerate(cases[key]):
            assert case['ref'] in expected_refs,(key,case)
            if key in ('literal','reverse','note'):
                assert type(case['word']) is int and 1<=case['word']<=len(canonical[case['ref']]),(key,'word range',case)
            if key=='note':assert case['noteContains'].strip(),'word note expectation must be meaningful'
            test((key,index,case['ref'],case.get('word')),lambda c=case:operation(c))
    for ref,row in rows.items():
        text,owners,selected=models[ref]
        test(('all words linked',ref),lambda:check_word_targets(ref,selected,len(canonical[ref])))
        actual_neutral={i for i in lex_positions(text) if not owners[i]}
        test(('only independently explained neutral text',ref),lambda:assert_equal(actual_neutral,neutral_positions[ref]))
        for c in row['clauses']:assert c['note'].strip(),ref
        for t in exports[ref]['clauses']:
            for card in t['arTokens']:
                assert all(card[k].strip() for k in ['baseMeaning','contextMeaning','teacherNote']),ref
    if not candidate:
        for surah in [1,2]:
            count=7 if surah==1 else 286
            actual=unique_records(read(ROOT/f'data/easy-hindi/{surah:03d}.json'),
                                  {f'{surah}:{n}' for n in range(1,count+1)},f'published surah {surah}')
            for ref,row in exports.items():
                if ref.startswith(str(surah)+':'):test(('published card parity',ref),lambda:assert_equal(actual[ref],row))
        runtime=read(ROOT/'app/src/main/assets/easy-hindi/002.json')
        assert runtime['format']==2 and runtime['surah']==2
        actual_runtime=runtime['verses']
        assert set(actual_runtime)=={str(n) for n in range(1,287)},'published runtime verse coverage'
        for n in range(1,142):
            ref=f'2:{n}';row=rows[ref]
            expected={'fullAyahEasy':row['fullAyahEasy'],'teacherSummary':row['teacherSummary'],
                      'wordCount':len(canonical[ref]),'clauses':[runtime_clause(c,row.get('wordMeanings',{}),canonical[ref]) for c in row['clauses']]}
            test(('published runtime parity',ref),lambda:assert_equal(actual_runtime[str(n)],expected))
        test('outside-scope closure',check_scope)
        test('independent reading closure',lambda:check_coverage(raw,canonical))
    result={'mode':'candidate' if candidate else 'published','ayahs':148,'bodyWords':2522,
            'clauses':sum(len(r['clauses']) for r in rows.values()),
            'links':sum(len(c['links']) for r in rows.values() for c in r['clauses']),
            'groupLinks':sum(l[0]!=l[1] for r in rows.values() for c in r['clauses'] for l in c['links']),
            'hindiSegments':sum(len(c['hindi']) for r in rows.values() for c in r['clauses']),
            'sharedHindiSegments':sum(bool(s[0]) and len(s)>2 for r in rows.values() for c in r['clauses'] for s in c['hindi']),
            'independentCases':{key:len(value) for key,value in cases.items()},
            'scopeAndReadingClosureChecked':not candidate,'nativeInteractionTested':False,
            'failures':failures,'passed':not failures}
    return result

def assert_equal(actual,expected):
    assert actual==expected,(actual,expected)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate',action='store_true')
    parser.add_argument('--report',type=Path)
    args=parser.parse_args();result=run(args.candidate)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if args.report:args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    raise SystemExit(0 if result['passed'] else 1)
