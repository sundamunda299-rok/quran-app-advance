#!/usr/bin/env python3
"""Check live inherited oracles and replay the unchanged accepted Para 18 gates.

The live 180-method Android suite is separate. This replay preserves the full
historical publication checks, including the nested Para 16/22 replay, without
repinning their receipts or substituting snapshot results for production tests.
"""
import argparse
import gzip
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import para18_23_integration as integration

PARA18 = 'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08'
PARA22 = 'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08'
COMMANDS = tuple(PARA18 + '/' + name for name in (
    'verify.py', 'test_review_gate.py', 'test_prior_review.py', 'prior_review.py'))
require = integration.require


def load_review(repo, directory, name):
    spec = importlib.util.spec_from_file_location(name, Path(repo) / directory / 'verify.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_live_oracles(repo=ROOT):
    """Use the preserved reviewers' exact functions against the current data."""
    repo = Path(repo)
    v = load_review(repo, PARA18, 'retained_para18_live_oracles')
    v.check_runtime_pack(repo)
    selected = {'source': {}, 'runtime': {}, 'expanded': {}}
    baseline = json.loads(gzip.decompress((repo / PARA18 / 'baseline.json.gz').read_bytes()))
    changed = {}
    for surah in (23, 24, 25):
        for kind, directory, prefix in (
                ('source', 'source-vault/easy-hindi', 'surah-'),
                ('expanded', 'data/easy-hindi', ''),
                ('runtime', 'app/src/main/assets/easy-hindi', '')):
            path = f'{directory}/{prefix}{surah:03}.json'
            current = (repo / path).read_bytes()
            selected[kind].update((ref, row) for ref, row in v.rows_by_ref(current, path).items()
                                  if ref in v.REFS)
            changed[path] = v.verify_scope(baseline['files'][path].encode(), current, path)
    require(all(list(rows) == v.REFS for rows in selected.values()),
            'All 202 live inherited Para 18 rows remain ordered')
    canonical = v.canonical_words(repo)
    require(sum(len(canonical[ref]) for ref in v.REFS) == 2641,
            'Exact live Para 18 Arabic word inventory')
    shared = v.verify_word_links(selected['source'], canonical)
    require(shared == v.verify_word_links(selected['runtime'], canonical),
            'Live Para 18 shared grammar differs across layers')
    expected_shared = json.loads((repo / PARA18 / 'shared-cases.json').read_text())
    require(all(item.get('reason') for item in expected_shared)
            and shared == [{key: item[key] for key in
                            ('ref', 'start', 'text', 'primaryWord', 'sharedWords')}
                           for item in expected_shared], 'Live Para 18 shared ownership changed')
    scope = json.loads((repo / PARA18 / 'scope.json').read_text())
    clauses = [clause for row in selected['runtime'].values() for clause in row['clauses']]
    targets = sum(v.runs(part[1]) for clause in clauses for part in clause['hindi'] if part[0])
    require(targets == scope['hindiBodyTargetsPerWidthAndLayout']
            and len(clauses) == scope['runtimeClauses'], 'Live Para 18 coverage changed')
    continued = v.verify_continuations(selected['source'], selected['runtime'],
        json.loads((repo / PARA18 / 'continuation-cases.json').read_text()))
    require(continued == scope['continuedHindiTargetsPerWidthAndLayout'],
            'Live Para 18 continuation coverage changed')
    cases = {kind: json.loads((repo / PARA18 / f'{kind}-cases.json').read_text())
             for kind in ('literal', 'reverse', 'note', 'clause')}
    counts = v.verify_oracles(selected['source'], selected['runtime'], selected['expanded'], cases)
    counts['quotationCases'] = v.verify_quotation_continuity(selected,
        json.loads((repo / PARA18 / 'quotation-cases.json').read_text()))
    changed_refs = set().union(*(set(refs) for path, refs in changed.items()
                                if path.startswith('source-vault/')))
    require(sorted(changed_refs, key=v.REFS.index) == scope['changedSourceRefs'],
            'Live Para 18 changed-reading inventory differs')
    v.verify_readings(selected['source'], changed_refs, scope, repo / PARA18)

    v22 = load_review(repo, PARA22, 'retained_para22_live_oracles')
    layers22 = v22.read_layers()
    coverage22 = v22.verify_oracles(layers22)
    scope22 = json.loads((repo / PARA22 / 'scope.json').read_text())
    require(coverage22 == scope22['coverage'], 'Live Para 22 inherited oracle coverage changed')
    ledger22 = json.loads((repo / PARA22 / 'reading-ledger.json').read_text())
    require([entry['ref'] for entry in ledger22] == v22.REFS,
            'All live Para 22 reading identities are required')
    for entry in ledger22:
        require(entry['finalSourceRowSha256'] == v22.row_sha(layers22['source'][entry['ref']]),
                'Live accepted Para 22 reading changed: ' + entry['ref'])
    print('PASS: live Para18/Para22 data, word cards, exact oracles and inherited reading identities')
    print(json.dumps({'para18': {'ayahs': 202, 'bodyWords': 2641, 'changedAyahs': len(changed_refs),
                                'hindiBodyTargets': targets, 'continuedHindiTargets': continued, **counts},
                      'para22': coverage22}, ensure_ascii=False, sort_keys=True))
    return selected, coverage22


def reconstruct(repo, snapshot, baseline, restored):
    repo, snapshot = Path(repo), Path(snapshot)
    require(baseline['baseCommit'] == integration.MAIN_PARENT
            and baseline['baseTree'] == integration.MAIN_TREE,
            'Replay requires exact accepted Para 18 commit/tree')
    require(set(COMMANDS) <= baseline['files'].keys(),
            'All four unchanged Para 18 commands are required')
    require(set(restored) == integration.OVERWRITTEN_PATHS,
            'Replay predecessor inventory differs from authenticated archive')
    for relative, entry in baseline['files'].items():
        path = PurePosixPath(relative)
        require(not path.is_absolute() and '..' not in path.parts and path.as_posix() == relative,
                'Unsafe accepted Para 18 replay path')
        require(entry['mode'] in ('100644', '100755'), 'Unsupported accepted replay mode')
        raw = restored[relative] if relative in restored else (repo / relative).read_bytes()
        require(isinstance(raw, bytes) and integration.identity(raw) == (entry['sha256'], entry['gitBlob']),
                'Replay bytes differ from accepted Para 18 Git object: ' + relative)
        target = snapshot / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o755 if entry['mode'] == '100755' else 0o644)


def replay(repo=ROOT, live_only=False):
    repo = Path(repo)
    integration.verify_integration(repo)
    baseline, restored = integration.authenticate_live(repo)
    try:
        verify_live_oracles(repo)
        if not live_only:
            with tempfile.TemporaryDirectory(prefix='para23-accepted-para18-') as temporary:
                snapshot = Path(temporary)
                reconstruct(repo, snapshot, baseline, restored)
                environment = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
                environment.pop('PYTHONPATH', None)
                for relative in COMMANDS:
                    print('Immutable accepted Para18 ' + integration.MAIN_PARENT[:7] + ': ' + relative, flush=True)
                    subprocess.run([sys.executable, '-B', str(snapshot / relative)],
                                   cwd=snapshot, env=environment, check=True)
    finally:
        # A historical process cannot conceal a changed live data, renderer,
        # harness, fixture, workflow or publication input, even on failure.
        integration.verify_integration(repo)
    print('PASS: exact live combined publication and all 180 native method identities; '
          + ('live inherited oracles checked' if live_only else
             'all four unchanged Para18 commands and nested Para16/Para22 replay passed'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live-only', action='store_true')
    replay(live_only=parser.parse_args().live_only)
