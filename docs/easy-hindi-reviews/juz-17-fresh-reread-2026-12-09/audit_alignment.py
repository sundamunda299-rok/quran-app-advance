#!/usr/bin/env python3
"""Independent finite mapping/card/coordinate audit of only Para 17.

This does not assert linguistic correctness. It proves that editable text,
published runtime, export, canonical word positions and every forward/reverse
edge agree; native MotionEvent tests establish the visible gesture behavior.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import unicodedata


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def runs(text):
    result = 0
    previous = False
    for char in text:
        current = unicodedata.category(char)[0] in 'LMN'
        result += current and not previous
        previous = current
    return result


def link_id(link):
    return f'w{link[0]}' if link[0] == link[1] else f'g{link[0]}_{link[1]}'


def audit(repo):
    canonical = {}
    for raw in (repo / 'source-vault/tanzil/quran-uthmani.txt').read_text().splitlines():
        if not re.match(r'^(21|22)\|\d+\|', raw):
            continue
        surah, ayah, arabic = raw.split('|', 2)
        tokens = [part for part in arabic.split() if any('\u0621' <= c <= '\u064a' or c == 'ٱ' for c in part)]
        canonical[f'{surah}:{ayah}'] = tokens[4:] if ayah == '1' else tokens
    manifest = json.loads((repo / 'data/easy-hindi/manifest.json').read_text())
    manifest_by_surah = {row['surah']: row for row in manifest['surahs']}
    assert (repo / 'data/easy-hindi/manifest.json').read_bytes() == (repo / 'app/src/main/assets/easy-hindi/manifest.json').read_bytes()
    paths = ['source-vault/tanzil/quran-uthmani.txt', 'data/easy-hindi/manifest.json', 'app/src/main/assets/fatiha-hindi.json']
    ayah_rows = []
    totals = dict(ayahs=0, bodyWords=0, runtimeClauses=0, links=0, groups=0,
                  sharedSegments=0, hindiBodyTargets=0, neutralTargets=0, continuedTargets=0)
    for surah, count in ((21, 112), (22, 78)):
        source_path = f'source-vault/easy-hindi/surah-{surah:03}.json'
        runtime_path = f'app/src/main/assets/easy-hindi/{surah:03}.json'
        export_path = f'data/easy-hindi/{surah:03}.json'
        paths.extend((source_path, runtime_path, export_path))
        source = {row['ref']: row for row in json.loads((repo/source_path).read_text())}
        runtime = json.loads((repo/runtime_path).read_text())['verses']
        expanded = {row['ref']: row for row in json.loads((repo/export_path).read_text())}
        expected = {f'{surah}:{ayah}' for ayah in range(1, count+1)}
        assert set(source) == set(expanded) == expected
        assert set(runtime) == {str(a) for a in range(1, count+1)}
        assert sha(repo/source_path) == manifest_by_surah[surah]['sourceSha256']
        assert sha(repo/runtime_path) == manifest_by_surah[surah]['sha256']
        for ayah in range(1, count+1):
            ref = f'{surah}:{ayah}'
            src, run, exp = source[ref], runtime[str(ayah)], expanded[ref]
            assert src['fullAyahEasy'] == run['fullAyahEasy'] == exp['fullAyahEasy'], ref
            assert src['teacherSummary'] == run['teacherSummary'] == exp['teacherSummary'], ref
            assert ' '.join(c['clauseHindi'] for c in src['clauses']) == src['fullAyahEasy'], ref
            assert ' '.join(''.join(h[1] for h in c['hindi']) for c in run['clauses']) == src['fullAyahEasy'], ref
            assert ' '.join(c['clauseHindi'] for c in exp['clauses']) == src['fullAyahEasy'], ref
            assert run['wordCount'] == len(canonical[ref]), ref
            assert len(run['clauses']) == len(exp['clauses']), ref
            word_count, links, shared, neutral, continued, targets, groups = 0,0,0,0,0,0,0
            next_position = 1
            for rc, ec in zip(run['clauses'], exp['clauses']):
                by_start = {link[0]: link for link in rc['links']}
                assert len(by_start) == len(rc['links']), ref
                assert ec['startWord'] == rc['links'][0][0] and ec['endWord'] == rc['links'][-1][1], ref
                assert len(rc['hindi']) == len(ec['hiTokens']), ref
                assert ''.join(h[1] for h in rc['hindi']) == ec['clauseHindi'], ref
                export_tokens = {int(t['id'][1:]): t for t in ec['arTokens']}
                owners_seen = set()
                forward = {p: [] for p in by_start}
                for index, (segment, token) in enumerate(zip(rc['hindi'], ec['hiTokens'])):
                    primary, text = segment[:2]
                    assert token['text'] == text, (ref,index)
                    owners = [primary] if primary else []
                    if len(segment) > 2 and isinstance(segment[2], list):
                        assert primary and len(set(segment[2])) == len(segment[2]) and primary not in segment[2], ref
                        assert all(p in by_start for p in segment[2]), ref
                        owners += segment[2]
                        assert token.get('sharedLinkIds') == [link_id(by_start[p]) for p in segment[2]], ref
                        assert token.get('sharedWordIds') == [f'w{p}' for owner in segment[2] for p in range(by_start[owner][0],by_start[owner][1]+1)], ref
                        shared += 1
                    if primary:
                        assert primary in by_start and token['linkId'] == link_id(by_start[primary]), ref
                        targets += runs(text)
                    else:
                        assert token['linkId'] is None, ref
                        if len(segment) > 2 and isinstance(segment[2], str):
                            continued += runs(text)
                        else:
                            neutral += runs(text)
                    for owner in owners:
                        forward[owner].append(index)
                        owners_seen.add(owner)
                assert owners_seen == set(by_start), ref
                for link in rc['links']:
                    first, last, context, note, base = link
                    assert first == next_position, ref
                    next_position = last + 1
                    assert any(runs(rc['hindi'][index][1]) for index in forward[first]), ref
                    links += 1
                    groups += first != last
                    for pos in range(first,last+1):
                        t = export_tokens[pos]
                        assert t['text'] == canonical[ref][pos-1], (ref,pos)
                        specific = rc.get('wordMeanings',{}).get(str(pos))
                        card = specific or {'baseMeaning':base,'contextMeaning':context,'teacherNote':note}
                        for key in ('baseMeaning','contextMeaning','teacherNote'):
                            assert card[key] and card[key] == t[key], (ref,pos,key)
                        if first != last:
                            assert specific is not None and t['groupId'] == link_id(link), (ref,pos)
                        else:
                            assert 'groupId' not in t, (ref,pos)
                        word_count += 1
            assert word_count == run['wordCount'] and next_position-1 == word_count, ref
            row = dict(ref=ref, bodyWords=word_count, runtimeClauses=len(run['clauses']), links=links,
                       groups=groups, sharedSegments=shared, hindiBodyTargets=targets,
                       neutralTargets=neutral, continuedTargets=continued)
            ayah_rows.append(row)
            totals['ayahs'] += 1
            for key in totals:
                if key != 'ayahs':totals[key] += row[key]
    opening = json.loads((repo/'app/src/main/assets/fatiha-hindi.json').read_text())['verses']['1']
    opening_targets = sum(runs(h[1]) for c in opening for h in c['hindi'] if h[0]) * 2
    assert totals['ayahs'] == 190 and totals['bodyWords'] == 2443
    totals.update(openingWords=8, openingHindiTargets=opening_targets,
                  hindiTargets=totals['hindiBodyTargets']+opening_targets)
    return dict(status='passed',scope='21:1–22:78',checks='canonical coordinates; source/runtime/export text; every card; every forward/reverse owner; every clause; runtime manifest SHA-256',
                totals=totals,ayahs=ayah_rows,inputHashes={p:sha(repo/p) for p in paths})


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--repo',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    result=audit(args.repo)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':result['status'],**result['totals']},ensure_ascii=False))
