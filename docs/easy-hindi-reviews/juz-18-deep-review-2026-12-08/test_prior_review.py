#!/usr/bin/env python3
"""Controls for the live authentication boundary and exact historical replay.

Mutations intercept reads or alter in-memory copies. The reviewed source,
archives, fixture expectations and production files are never rewritten.
"""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPEC = importlib.util.spec_from_file_location('para18_prior_review', HERE / 'prior_review.py')
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)

EXPECTED_COMMANDS = (
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/test_review_gate.py',
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py',
    'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/verify.py',
    'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/test_review_gate.py',
)


def payload(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


@contextlib.contextmanager
def override_bytes(overrides):
    original = Path.read_bytes

    def read_bytes(path):
        return overrides[path] if path in overrides else original(path)

    with patch.object(Path, 'read_bytes', read_bytes):
        yield


class PriorReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.identity, cls.archive, cls.restored = P.V.authenticate_publication(ROOT)

    def test_exact_live_publication_and_complete_reconstruction_pass(self):
        self.assertEqual(P.COMMANDS, EXPECTED_COMMANDS)
        events = []
        authenticate = P.V.authenticate_publication

        def authenticated(repo):
            events.append('authenticate')
            return authenticate(repo)

        def child(command, *, cwd, env, check):
            snapshot = Path(cwd)
            relative = str(Path(command[-1]).relative_to(snapshot))
            events.append(relative)
            self.assertTrue(check)
            self.assertEqual(command[:2], [P.sys.executable, '-B'])
            self.assertEqual(env['PYTHONDONTWRITEBYTECODE'], '1')
            self.assertNotIn('PYTHONPATH', env)
            self.assertNotEqual(snapshot, ROOT)
            if relative == P.COMMANDS[0]:
                actual = {str(path.relative_to(snapshot)) for path in snapshot.rglob('*') if path.is_file()}
                self.assertEqual(actual, set(self.identity['files']))
                for name, entry in self.identity['files'].items():
                    target = snapshot / name
                    self.assertFalse(target.is_symlink(), name)
                    raw = target.read_bytes()
                    self.assertEqual(P.sha(raw), entry['sha256'], name)
                    self.assertEqual(P.git_blob(raw), entry['gitBlob'], name)
                    self.assertEqual(stat.S_IMODE(target.stat().st_mode),
                                     0o755 if entry['mode'] == '100755' else 0o644, name)

        with patch.object(P.V, 'authenticate_publication', side_effect=authenticated), \
                patch.object(P.subprocess, 'run', side_effect=child), \
                contextlib.redirect_stdout(io.StringIO()):
            P.replay()
        self.assertEqual(events, ['authenticate', *EXPECTED_COMMANDS, 'authenticate'])

    def test_live_inherited_reviews_or_production_changes_block_replay(self):
        protected = (
            'source-vault/easy-hindi/surah-018.json',
            'data/easy-hindi/018.json',
            'app/src/main/assets/easy-hindi/018.json',
            P.PRECISION_DIRECTORY + '/literal-cases.json',
            P.PRECISION_DIRECTORY + '/scope.json',
            P.PRECISION_DIRECTORY + '/verify.py',
            'source-vault/easy-hindi/surah-033.json',
            'data/easy-hindi/033.json',
            'app/src/main/assets/easy-hindi/033.json',
            P.PARA22_DIRECTORY + '/literal-cases.json',
            P.PARA22_DIRECTORY + '/reading-ledger.json',
            P.PARA22_DIRECTORY + '/scope.json',
            P.PARA22_DIRECTORY + '/verify.py',
            P.PARA22_DIRECTORY + '/test_review_gate.py',
            'source-vault/easy-hindi/surah-078.json',
            'data/easy-hindi/078.json',
            'app/src/main/assets/easy-hindi/078.json',
            'docs/easy-hindi-reviews/juz-29-30-review/literal-cases.json',
            'docs/easy-hindi-reviews/juz-29-30-review/reverse-cases.json',
            'docs/easy-hindi-reviews/juz-29-30-review/note-cases.json',
            'tools/para30_publication.py',
            'tools/para30_predecessors.json.gz',
            'app/src/main/java/com/aaris/quran/ReadingAlignment.java',
            'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
            'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java',
        )
        for relative in protected:
            with self.subTest(path=relative):
                path = ROOT / relative
                with override_bytes({path: path.read_bytes() + b'\nUNREVIEWED LIVE EDIT\n'}), \
                        patch.object(P.subprocess, 'run') as child:
                    with self.assertRaises(ValueError):
                        P.replay()
                    child.assert_not_called()

    def test_rehashing_identity_cannot_add_a_successor_to_the_baseline_native_inventory(self):
        path = HERE / 'baseline-identity.json'
        wrong = json.loads(path.read_bytes())
        added = sorted(P.V.ADDED_METHODS)[0]
        self.assertNotIn(added, wrong['baselineNativeMethods'])
        # Set-union alone would conceal this invalid extra baseline entry.
        wrong['baselineNativeMethods'].append(added)
        raw = payload(wrong)
        with override_bytes({path: raw}), \
                patch.object(P.V, 'IDENTITY_SHA256', P.sha(raw)), \
                patch.object(P.subprocess, 'run') as child:
            with self.assertRaisesRegex(ValueError, 'native|Native'):
                P.replay()
            child.assert_not_called()

    def test_archive_tampering_blocks_replay(self):
        path = HERE / 'baseline.json.gz'
        with override_bytes({path: path.read_bytes() + b'UNREVIEWED ARCHIVE EDIT'}), \
                patch.object(P.subprocess, 'run') as child:
            with self.assertRaises(ValueError):
                P.replay()
            child.assert_not_called()

    def test_rehashing_identity_cannot_change_the_accepted_tree_or_drop_a_file(self):
        path = HERE / 'baseline-identity.json'
        original = json.loads(path.read_bytes())
        for mutation in ('tree', 'inventory'):
            with self.subTest(mutation=mutation):
                wrong = copy.deepcopy(original)
                if mutation == 'tree':
                    wrong['baseTree'] = '0' * 40
                else:
                    relative = P.PRECISION_DIRECTORY + '/literal-cases.json'
                    wrong['files'].pop(relative)
                    wrong['fileSha256'].pop(relative, None)
                raw = payload(wrong)
                with override_bytes({path: raw}), \
                        patch.object(P.V, 'IDENTITY_SHA256', P.sha(raw)), \
                        patch.object(P.subprocess, 'run') as child:
                    with self.assertRaises(ValueError):
                        P.replay()
                    child.assert_not_called()

    def test_transition_requires_the_accepted_predecessor(self):
        relative = 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
        before, after = P.V.TRANSITIONS[relative]
        self.assertNotEqual(before, '0' * 64)
        with patch.dict(P.V.TRANSITIONS, {relative: ('0' * 64, after)}), \
                patch.object(P.subprocess, 'run') as child:
            with self.assertRaises(ValueError):
                P.replay()
            child.assert_not_called()

    def test_rehashed_predecessor_still_requires_the_accepted_git_blob(self):
        identity = copy.deepcopy(self.identity)
        restored = dict(self.restored)
        relative = next(iter(restored))
        restored[relative] += b'\nUNREVIEWED PREDECESSOR EDIT\n'
        identity['files'][relative]['sha256'] = P.sha(restored[relative])
        with tempfile.TemporaryDirectory(prefix='para18-replay-negative-') as temporary:
            with self.assertRaisesRegex(ValueError, 'accepted Git object'):
                P.reconstruct(ROOT, temporary, identity, self.archive, restored)

    def test_archive_inventory_cannot_add_an_unreviewed_restoration(self):
        restored = dict(self.restored)
        restored[P.PRECISION_DIRECTORY + '/literal-cases.json'] = b'[]\n'
        with tempfile.TemporaryDirectory(prefix='para18-replay-negative-') as temporary:
            with self.assertRaisesRegex(ValueError, 'predecessor inventory'):
                P.reconstruct(ROOT, temporary, self.identity, self.archive, restored)

    def test_mutation_during_replay_is_rejected_after_children_finish(self):
        path = ROOT / 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
        original_read = Path.read_bytes
        original = path.read_bytes()
        changed = False

        def read_bytes(candidate):
            return original + b'\nUNREVIEWED DURING REPLAY\n' if changed and candidate == path else original_read(candidate)

        def child(*args, **kwargs):
            nonlocal changed
            changed = True

        with patch.object(Path, 'read_bytes', read_bytes), \
                patch.object(P, 'reconstruct'), \
                patch.object(P.subprocess, 'run', side_effect=child) as run, \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                P.replay()
            self.assertEqual(run.call_count, len(EXPECTED_COMMANDS))

    def test_child_failure_propagates_and_live_inputs_are_rechecked(self):
        authenticate = P.V.authenticate_publication
        for failing in (0, 3, 4):
            with self.subTest(command=EXPECTED_COMMANDS[failing]):
                calls = []

                def run(command, **kwargs):
                    calls.append(command)
                    if len(calls) == failing + 1:
                        raise subprocess.CalledProcessError(1, command)

                with patch.object(P.V, 'authenticate_publication', wraps=authenticate) as authenticated, \
                        patch.object(P, 'reconstruct'), \
                        patch.object(P.subprocess, 'run', side_effect=run), \
                        contextlib.redirect_stdout(io.StringIO()):
                    with self.assertRaises(subprocess.CalledProcessError):
                        P.replay()
                    self.assertEqual(len(calls), failing + 1)
                    self.assertEqual(authenticated.call_count, 2)


if __name__ == '__main__':
    unittest.main()
