#!/usr/bin/env python3
"""Replay the sealed Para 1 review and preserve its content during later runtime work.

The 2026-12-10 review froze all app/core Java files as evidence of the runtime
that was reviewed then. A later authorized voice/search upgrade must not rewrite
that receipt or present new runtime code as already approved by the old review.
This successor therefore authenticates the immutable publication, replays its
unchanged verifier with its original Java snapshot, and separately checks current
content. A second replay overlays CURRENT Para 1 inputs so none of the existing
semantic, source/export, reading-receipt, or outside-scope gates is skipped.

No network, content generation, changed baselines, or modified historical files.
Current Java behavior belongs to the current core, Android and interaction tests.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError('Run preservation checks without Python -O; assertions are required.')

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = '4a058cdf45e78a18c38c97396eeb0439a52830b3'
REVIEW = 'docs/easy-hindi-reviews/juz-01-word-review-2026-12-10'
BASELINE = REVIEW + '/scope-baseline.json'
VERIFIER = REVIEW + '/verify.py'
CONTENT_FAMILIES = (
    'app/src/main/assets/fonts', 'source-vault/tanzil', 'source-vault/translations',
    'source-vault/easy-hindi', 'app/src/main/assets/easy-hindi', 'data/easy-hindi',
)
# These are all current publication inputs read by the sealed Para 1 verifier
# outside its unchanged-file baseline. Every one must exist and be copied exactly.
CURRENT_PARA1 = (
    'source-vault/easy-hindi/surah-002.json',
    'app/src/main/assets/fatiha-hindi.json',
    'data/easy-hindi/001.json',
    'data/easy-hindi/002.json',
    'app/src/main/assets/easy-hindi/002.json',
)
VERIFIER_IMPORTS = (
    'tools/validate_easy_hindi.py', 'tools/easy_hindi_notes.py',
    'tools/easy_hindi_clauses.py', 'tools/build_easy_hindi.py',
)


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root)


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(',', ':')).encode()).hexdigest()


def runtime_path(path):
    return path.startswith(('app/src/main/java/', 'core/src/main/java/')) and path.endswith('.java')


def protected_path(path):
    if runtime_path(path):
        return True
    if path.startswith(('app/src/main/assets/fonts/', 'source-vault/tanzil/',
                        'source-vault/translations/')):
        return True
    match = re.fullmatch(
        r'(?:source-vault/easy-hindi/surah-|app/src/main/assets/easy-hindi/|data/easy-hindi/)(\d{3})\.json', path)
    return bool(match and 3 <= int(match[1]) <= 114)


def tree(root, revision):
    result = {}
    for entry in git(root, 'ls-tree', '-r', '-z', revision).split(b'\0'):
        if not entry:
            continue
        metadata, raw_path = entry.split(b'\t', 1)
        mode, kind, oid = metadata.decode().split()
        result[raw_path.decode()] = (mode, kind, oid)
    return result


def blob_id(content):
    return hashlib.sha1(b'blob ' + str(len(content)).encode() + b'\0' + content).hexdigest()


def safe_bytes(root, path):
    relative = PurePosixPath(path)
    assert path and not relative.is_absolute() and '..' not in relative.parts, ('unsafe path', path)
    assert relative.as_posix() == path, ('noncanonical path', path)
    target = Path(root)
    for part in relative.parts:
        target = target / part
        assert not target.is_symlink(), (path, 'protected symlink')
    assert target.is_file(), (path, 'missing regular file')
    return target.read_bytes()


def require_ancestor(root, earlier, later, label):
    result = subprocess.run(['git', 'merge-base', '--is-ancestor', earlier, later],
                            cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert result.returncode == 0, label


def authenticate_history(root):
    assert re.fullmatch(r'[0-9a-f]{40}', SNAPSHOT), 'full historical snapshot required'
    assert git(root, 'cat-file', '-t', SNAPSHOT).strip() == b'commit', 'historical snapshot is not a commit'
    require_ancestor(root, SNAPSHOT, 'HEAD', 'historical snapshot must be an ancestor of HEAD')
    snapshot = tree(root, SNAPSHOT)
    assert BASELINE in snapshot and VERIFIER in snapshot, 'historical review is incomplete'
    baseline_bytes = git(root, 'show', SNAPSHOT + ':' + BASELINE)
    baseline = json.loads(baseline_bytes)
    assert baseline['allowedContentScope'] == ['1:1–1:7', '2:1–2:141'], 'historical content scope changed'
    parent = baseline['acceptedParent']
    assert isinstance(parent, str) and re.fullmatch(r'[0-9a-f]{40}', parent), 'full accepted parent required'
    assert git(root, 'cat-file', '-t', parent).strip() == b'commit', 'accepted parent is not a commit'
    require_ancestor(root, parent, SNAPSHOT, 'accepted parent must be an ancestor of the review snapshot')
    protected = {path: item for path, item in tree(root, parent).items() if protected_path(path)}
    assert protected and set(baseline['unchangedFiles']) == set(protected), 'protected baseline inventory'
    for path, (mode, kind, _) in protected.items():
        assert kind == 'blob' and mode in ('100644', '100755'), (path, 'regular protected file')
    old_runtime = {path: item for path, item in protected.items() if runtime_path(path)}
    reviewed_runtime = {path: item for path, item in snapshot.items() if runtime_path(path)}
    assert old_runtime and set(reviewed_runtime) == set(old_runtime), 'historical runtime inventory'
    assert reviewed_runtime == old_runtime, 'historical runtime modes and blobs'

    # Preserve every archived reading, fixture, original verifier, native receipt and
    # publication seal. This is not a reseal or a new approval of runtime changes.
    for path, (mode, kind, oid) in snapshot.items():
        if path.startswith(REVIEW + '/'):
            assert kind == 'blob' and mode in ('100644', '100755'), (path, 'regular review evidence')
            assert blob_id(safe_bytes(root, path)) == oid, (path, 'historical review evidence changed')
    return baseline, protected, snapshot


def check_current_content(root, baseline, protected):
    expected = {path: item for path, item in protected.items() if not runtime_path(path)}
    current = {str(path.relative_to(root)) for family in CONTENT_FAMILIES
               for path in (Path(root) / family).rglob('*')
               if path.is_file() and protected_path(str(path.relative_to(root)))}
    assert current == set(expected), 'protected current-content inventory'
    for path, (_, _, oid) in expected.items():
        content = safe_bytes(root, path)
        assert hashlib.sha256(content).hexdigest() == baseline['unchangedFiles'][path], (path, 'current content scope hash')
        assert blob_id(content) == oid, (path, 'accepted-parent content blob')
    parent = baseline['acceptedParent']
    def original(path):
        return json.loads(git(root, 'show', parent + ':' + path))
    path = 'source-vault/easy-hindi/surah-002.json'
    tail = json.loads(safe_bytes(root, path))[141:]
    assert tail == original(path)[141:], 'outside-scope authored Baqarah'
    assert digest(tail) == baseline['baqarahOutsideScopeSha256'], 'outside-scope Baqarah digest'
    path = 'data/easy-hindi/002.json'
    assert json.loads(safe_bytes(root, path))[141:] == original(path)[141:], 'outside-scope expanded Baqarah'
    path = 'app/src/main/assets/easy-hindi/002.json'
    current_verses, accepted = json.loads(safe_bytes(root, path))['verses'], original(path)['verses']
    assert {k: v for k, v in current_verses.items() if int(k) > 141} == {
        k: v for k, v in accepted.items() if int(k) > 141}, 'outside-scope runtime Baqarah'
    return len(expected)


def write_snapshot(root, destination, snapshot, baseline):
    wanted = {path: item for path, item in snapshot.items()
              if protected_path(path) or path.startswith(REVIEW + '/')
              or path in CURRENT_PARA1 or path in VERIFIER_IMPORTS}
    assert all(path in wanted for path in (*CURRENT_PARA1, *VERIFIER_IMPORTS)), 'incomplete replay inputs'
    process = subprocess.Popen(['git', 'cat-file', '--batch'], cwd=root,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for path, (mode, kind, oid) in sorted(wanted.items()):
            assert kind == 'blob' and mode in ('100644', '100755'), (path, 'regular replay input')
            process.stdin.write(oid.encode() + b'\n')
            process.stdin.flush()
            header = process.stdout.readline().decode().strip().split()
            assert len(header) == 3 and header[:2] == [oid, 'blob'], (path, 'missing replay blob')
            content = process.stdout.read(int(header[2]))
            assert process.stdout.read(1) == b'\n' and blob_id(content) == oid, (path, 'replay blob mismatch')
            if runtime_path(path):
                assert hashlib.sha256(content).hexdigest() == baseline['unchangedFiles'][path], (path, 'historical runtime scope hash')
            target = destination / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            target.chmod(0o755 if mode == '100755' else 0o644)
        process.stdin.close()
        assert process.wait() == 0, 'snapshot materialization failed'
    finally:
        if process.poll() is None:
            process.kill()
        process.wait()
        for stream in (process.stdin, process.stdout, process.stderr):
            if stream is not None and not stream.closed:
                stream.close()

    # An isolated local object reader gives the unchanged verifier its original Git
    # history without modifying the main repository, registering a worktree or fetching.
    subprocess.run(['git', 'init', '--quiet', str(destination)], check=True)
    objects = Path(git(root, 'rev-parse', '--git-path', 'objects').decode().strip())
    if not objects.is_absolute():
        objects = Path(root) / objects
    (destination / '.git/objects/info/alternates').write_text(str(objects.resolve()) + '\n')
    subprocess.run(['git', 'update-ref', 'HEAD', SNAPSHOT], cwd=destination, check=True)


def replay(destination, label):
    process = subprocess.run([sys.executable, str(destination / VERIFIER)], cwd=destination,
                             text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.returncode == 0, label + ' failed:\n' + process.stdout + process.stderr
    result = json.loads(process.stdout)
    assert result['passed'] and result['scopeAndReadingClosureChecked'], (label, 'incomplete original gate')
    assert result['ayahs'] == 148 and result['bodyWords'] == 2522, (label, 'review coverage changed')
    return result


def run(root=ROOT):
    root = Path(root).resolve()
    baseline, protected, snapshot = authenticate_history(root)
    count = check_current_content(root, baseline, protected)
    with tempfile.TemporaryDirectory(prefix='aaris-para1-review-') as temporary:
        destination = Path(temporary)
        write_snapshot(root, destination, snapshot, baseline)
        historical = replay(destination, 'Sealed historical Para 1 review')
        for path in CURRENT_PARA1:
            (destination / path).write_bytes(safe_bytes(root, path))
        current = replay(destination, 'Current Para 1 content with historical runtime evidence')
    return {'passed': True, 'historicalSnapshot': SNAPSHOT,
            'historicalRuntimeFiles': sum(runtime_path(path) for path in protected),
            'currentProtectedContentFiles': count, 'currentPara1Inputs': len(CURRENT_PARA1),
            'ayahs': current['ayahs'], 'bodyWords': current['bodyWords'],
            'independentCases': current['independentCases'],
            'historicalReplayPassed': historical['passed'], 'currentContentReplayPassed': current['passed'],
            'currentRuntimeApprovedByHistoricalReview': False}


if __name__ == '__main__':
    print(json.dumps(run(), ensure_ascii=False, indent=2))
