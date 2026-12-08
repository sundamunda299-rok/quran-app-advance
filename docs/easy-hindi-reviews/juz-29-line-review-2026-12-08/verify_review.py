#!/usr/bin/env python3
"""Check live Para 29 publication and independently authored regression oracles.

Structural checks do not replace the separately recorded Arabic/Hindi readings.
The production Android reader executes gesture/paint assertions in API 35 CI.
"""
from __future__ import annotations

import copy
import itertools
import json
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from build_easy_hindi import expanded, runtime_clause
from easy_hindi_clauses import refine
from easy_hindi_notes import enrich
from validate_easy_hindi import canonical_words, check_row

COUNTS = {67:30, 68:52, 69:52, 70:44, 71:28, 72:28, 73:20,
          74:56, 75:40, 76:31, 77:50}
REFS = [f'{surah}:{number}' for surah,count in COUNTS.items() for number in range(1,count+1)]
NONLOCAL = {('69:34','था।'): 'Q:69:33:W:2',
            ('72:23','मेरे ज़िम्मे है।'): None,
            ('77:42','के बीच, '): 'Q:77:41:W:3'}
CASE_COUNTS = {'literal':70, 'reverse':138, 'note':65, 'native-clause':6, 'full-text':21}


def require(value, message):
    if not value:
        raise ValueError(message)


def load(path):
    return json.loads(Path(path).read_text())


def lexical(character):
    return unicodedata.category(character)[0] in 'LMN'


def token_count(text):
    return sum(1 for included,_ in itertools.groupby(text,lexical) if included)


def spans(row):
    offset = 0
    for clause in row['clauses']:
        for part in clause['hindi']:
            shared = part[2] if len(part)==3 and isinstance(part[2],list) else []
            yield offset, offset+len(part[1]), part[0], {part[0],*shared}-{0}, part
            offset += len(part[1])
        offset += 1
    require(offset-1 == len(row['fullAyahEasy']), 'Hindi clause offsets must reconstruct the sentence')


def locate(text, anchor, fragment):
    require(anchor and text.count(anchor)==1, 'Missing or ambiguous anchor: '+anchor)
    require(fragment and anchor.count(fragment)==1, 'Missing or ambiguous fragment: '+fragment)
    start = text.index(anchor)+anchor.index(fragment)
    return {i for i in range(start,start+len(fragment)) if lexical(text[i])}


def read_layers(root=ROOT):
    layers = {kind:{} for kind in ('source','runtime','export')}
    for surah in COUNTS:
        for kind,path in [('source',f'source-vault/easy-hindi/surah-{surah:03}.json'),
                          ('export',f'data/easy-hindi/{surah:03}.json')]:
            rows = load(root/path)
            require(len({row['ref'] for row in rows})==len(rows), f'Duplicate {kind} ayahs')
            layers[kind].update((row['ref'],row) for row in rows)
        pack = load(root/f'app/src/main/assets/easy-hindi/{surah:03}.json')
        require(pack['format']==2 and pack['surah']==surah, 'Runtime identity differs')
        layers['runtime'].update((f'{surah}:{number}',row) for number,row in pack['verses'].items())
    require(all(list(rows)==REFS for rows in layers.values()), 'Exactly 431 ordered Para 29 ayahs required')
    return layers


def verify_layers(layers, canonical):
    report = dict(ayahs=431, arabicBodyWords=0, openingWords=44, wordCards=0,
                  localHindiTargets=0, sharedHindiParts=0, groupedArabicLinks=0)
    cards, nonlocal_seen = {}, {}
    for ref in REFS:
        source,runtime,export = (layers[kind][ref] for kind in ('source','runtime','export'))
        checked = enrich(refine(copy.deepcopy(source)),canonical[ref])
        for row in (source,checked,export):
            check_row(row,canonical)
        require(export==expanded(checked,canonical[ref]), 'Export differs from source: '+ref)
        expected = {'fullAyahEasy':source['fullAyahEasy'], 'teacherSummary':source['teacherSummary'],
                    'wordCount':len(canonical[ref]),
                    'clauses':[runtime_clause(c,checked.get('wordMeanings',{}),canonical[ref])
                               for c in checked['clauses']]}
        require(runtime==expected, 'Runtime differs from source: '+ref)
        words = [word for c in export['clauses'] for word in c['arTokens']]
        require([w['text'] for w in words]==canonical[ref], 'Canonical Arabic differs: '+ref)
        require([w['id'] for w in words]==[f'w{i}' for i in range(1,len(words)+1)],
                'Canonical Arabic positions differ: '+ref)
        report['arabicBodyWords'] += len(words)
        for clause in runtime['clauses']:
            for first,last,context,note,base in clause['links']:
                require(first==last, 'Grouped Arabic link: '+ref)
                word = words[first-1]
                for field,value in [('baseMeaning',base),('contextMeaning',context),('teacherNote',note)]:
                    require(isinstance(value,str) and value.strip() and value==word[field],
                            f'Runtime/export card mismatch: {ref} w{first} {field}')
                    authored = source.get('wordMeanings',{}).get(str(first),{})
                    require(field not in authored or authored[field]==value,
                            f'Explicit source card mismatch: {ref} w{first} {field}')
                cards[(ref,first)] = word
                report['wordCards'] += 1
        for row in (source,runtime):
            inventory = []
            for clause in row['clauses']:
                positions = {link[0] for link in clause['links']}
                owned = set()
                for first,last,*_ in clause['links']:
                    require(first==last, 'Grouped Arabic source link: '+ref)
                    inventory.append(first)
                for part in clause['hindi']:
                    if part[0]:
                        owners = {part[0],*(part[2] if len(part)==3 else [])}
                        require(owners<=positions, 'Hindi owner outside clause: '+ref)
                        if any(map(lexical,part[1])):
                            owned.update(owners)
                    elif any(map(lexical,part[1])):
                        key = (ref,part[1])
                        require(key in NONLOCAL and (part[2] if len(part)==3 else None)==NONLOCAL[key],
                                'Unexpected nonlocal Hindi: '+ref)
                        require((NONLOCAL[key] and ':'.join(NONLOCAL[key].split(':')[1:3]) in clause['note'])
                                or (NONLOCAL[key] is None and 'अलग अरबी शब्द' in clause['note']),
                                'Nonlocal explanation missing: '+ref)
                require(owned==positions, 'Arabic word has no Hindi contribution: '+ref)
            require(inventory==list(range(1,len(words)+1)), 'Arabic inventory differs: '+ref)
        for _,_,primary,owners,part in spans(runtime):
            if primary:
                report['localHindiTargets'] += token_count(part[1])
                report['sharedHindiParts'] += len(owners)>1
            elif any(map(lexical,part[1])):
                key = (ref,part[1]); require(key not in nonlocal_seen,'Duplicate nonlocal Hindi')
                nonlocal_seen[key] = part[2] if len(part)==3 else None
    require(report['arabicBodyWords']==2661 and report['wordCards']==2661,
            'All 2,661 Arabic words/cards must be checked')
    require(nonlocal_seen==NONLOCAL, 'Exactly the three explained nonlocal fragments must remain')
    return report,cards


def verify_case(kind, case, layers, cards):
    ref = case['ref']; require(ref in REFS,'Oracle outside Para 29')
    row = layers['runtime'][ref]; text = row['fullAyahEasy']
    if kind in ('literal','reverse','note'):
        word=case['word']; require((ref,word) in cards,'Oracle word is absent')
        if kind=='literal':
            actual = {i for start,end,_,owners,_ in spans(row) if word in owners
                      for i in range(start,end) if lexical(text[i])}
            wanted = set().union(*(locate(text,p['anchor'],p['text']) for p in case['pieces']))
            require(wanted and actual==wanted, f'Exact literal characters differ: {ref} w{word}')
        elif kind=='reverse':
            wanted = locate(text,case['anchor'],case['text'])
            owners = {primary for start,end,primary,_,_ in spans(row)
                      if any(start<=i<end for i in wanted)}
            require(wanted and owners=={word}, f'Exact reverse owner differs: {ref} {case["text"]}')
        else:
            card=cards[(ref,word)]
            require(card['baseMeaning']==case['base'] and card['contextMeaning']==case['context'],
                    f'Independent card meaning differs: {ref} w{word}')
            require(case['noteContains'] and case['noteContains'] in card['teacherNote'],
                    f'Independent card note differs: {ref} w{word}')
    elif kind=='full-text':
        require(text==case['text'],'Independent full Hindi differs: '+ref)
        if 'summary' in case:
            require(row['teacherSummary']==case['summary'],'Independent Hindi summary differs: '+ref)
    elif kind=='native-clause':
        ranges=[[c['links'][0][0],c['links'][-1][1]] for c in row['clauses']]
        require(ranges==case['ranges'],'Independent clause ranges differ: '+ref)
        for note in case.get('noteCases',[]):
            c=next((c for c in row['clauses'] if [c['links'][0][0],c['links'][-1][1]]==[note['start'],note['end']]),None)
            require(c is not None and note['contains'] and note['contains'] in c['note'],
                    'Independent clause note differs: '+ref)
    else:
        raise ValueError('Unknown oracle kind')


def verify_oracles(layers,cards,directory=HERE):
    for kind,count in CASE_COUNTS.items():
        cases=load(directory/f'{kind}-cases.json')
        require(len(cases)==count and count>0,'Independent oracle inventory changed: '+kind)
        for case in cases:
            verify_case(kind,case,layers,cards)
    return dict(CASE_COUNTS)


def main():
    layers=read_layers();report,cards=verify_layers(layers,canonical_words(ROOT))
    report['independentCases']=verify_oracles(layers,cards)
    runtime_manifest=load(ROOT/'app/src/main/assets/easy-hindi/manifest.json')
    require(runtime_manifest==load(ROOT/'data/easy-hindi/manifest.json'),'Hindi manifests differ')
    audit=runtime_manifest['paraTwentyNineLineReview']
    require((audit['firstRef'],audit['lastRef'],audit['ayahCount'],audit['wordCount'],audit['openingWordCount'])
            ==('67:1','77:50',431,2661,44),'Current Para 29 review metadata missing')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    print('PASS: live Para 29 canonical cards, exact publication parity and independent authored expectations')


if __name__=='__main__':
    main()
