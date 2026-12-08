#!/usr/bin/env python3
"""Mutation controls for exact publication and authenticated historical replay.

All mutations intercept reads or change in-memory objects. They never modify
Quran data, the current application, historical reviews or their evidence.
"""
import contextlib
import copy
import gzip
import io
import json
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import publication as P
import prior_review as R


def payload(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


@contextlib.contextmanager
def override_bytes(overrides):
    original = Path.read_bytes

    def read_bytes(path):
        return overrides[path] if path in overrides else original(path)

    with patch.object(Path, 'read_bytes', read_bytes):
        yield


class PublicationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.identity, cls.archive, cls.restored = P.authenticate_publication(ROOT)
        cls.inherited, cls.restoration, cls.before = R.load_inherited(ROOT, cls.identity)

    def test_live_publication_and_complete_historical_reconstruction_pass(self):
        workflow = self.archive['files']['.github/workflows/verify-offline-content.yml']
        commands = tuple(path for path in re.findall(
            r'^\s+python3 (docs/easy-hindi-reviews/[^\s]+\.py|tools/test_para29_publication\.py)', workflow, re.M)
            if '/native-reader/' not in path)
        self.assertEqual(len(commands), 4)
        self.assertEqual(R.COMMANDS, commands)
        block = workflow.split("bash -euo pipefail <<'OFFLINE'\n", 1)[1].split('\n          OFFLINE', 1)[0]
        steps = tuple(re.findall(
            r'^\s+python3 (docs/easy-hindi-reviews/[^\s]+\.py|tools/build_(?:easy_hindi|content)\.py)', block, re.M))
        self.assertEqual(steps, ('tools/build_easy_hindi.py', *commands, 'tools/build_content.py'))
        expected_routes = tuple(('para23', path) for path in steps[:-1]) + (('accepted', steps[-1]),)
        self.assertEqual(R.REPLAY_STEPS, expected_routes)
        events = []
        checked = set()
        authenticate = P.authenticate_publication

        def authenticated(repo):
            events.append('authenticate')
            return authenticate(repo)

        def child(command, *, cwd, env, check):
            snapshot = Path(cwd)
            relative = str(Path(command[2]).relative_to(snapshot))
            self.assertIn(snapshot.name, ('accepted-para23', 'accepted-c019'))
            context = 'para23' if snapshot.name == 'accepted-para23' else 'accepted'
            events.append((context, relative))
            self.assertTrue(check)
            self.assertEqual(command[:2], [sys.executable, '-B'])
            self.assertEqual(env['PYTHONDONTWRITEBYTECODE'], '1')
            self.assertNotIn('PYTHONPATH', env)
            self.assertNotEqual(snapshot, ROOT)
            self.assertEqual(len(command), 3)
            if context not in checked:
                checked.add(context)
                identity = self.inherited if context == 'para23' else self.identity
                actual = {str(path.relative_to(snapshot)) for path in snapshot.rglob('*') if path.is_file()}
                self.assertEqual(actual, set(identity['files']))
                for name, entry in identity['files'].items():
                    target = snapshot / name
                    self.assertFalse(target.is_symlink(), name)
                    raw = target.read_bytes()
                    self.assertEqual(P.sha(raw), entry['sha256'], name)
                    self.assertEqual(P.git_blob(raw), entry['gitBlob'], name)
                    self.assertEqual(stat.S_IMODE(target.stat().st_mode),
                                     0o755 if entry['mode'] == '100755' else 0o644, name)

        with patch.object(P, 'authenticate_publication', side_effect=authenticated), \
                patch.object(R.subprocess, 'run', side_effect=child), \
                contextlib.redirect_stdout(io.StringIO()):
            R.replay()
        self.assertEqual(checked, {'para23', 'accepted'})
        self.assertEqual(events, ['authenticate', *expected_routes, 'authenticate'])

    def test_trailing_builder_cannot_be_omitted_or_moved_before_review(self):
        for steps in (R.REPLAY_STEPS[:-1], (R.REPLAY_STEPS[-1], *R.REPLAY_STEPS[:-1])):
            with self.subTest(steps=steps), patch.object(R, 'REPLAY_STEPS', steps), \
                    patch.object(R.subprocess, 'run') as child:
                with self.assertRaisesRegex(ValueError, 'Inherited setup/review ordering'):
                    R.replay()
                child.assert_not_called()

    def test_inherited_working_directories_and_arguments_cannot_change(self):
        wrong_routes = (('accepted', R.HINDI_BUILDER), *R.REPLAY_STEPS[1:])
        with patch.object(R, 'REPLAY_STEPS', wrong_routes), patch.object(R.subprocess, 'run') as child:
            with self.assertRaisesRegex(ValueError, 'working directories'):
                R.replay()
            child.assert_not_called()
        path = '.github/workflows/verify-offline-content.yml'
        original = self.archive['files'][path]
        mutations = (
            (original.replace('cd "$RUNNER_TEMP/accepted-para23"', 'cd "$RUNNER_TEMP/current"'),
             'working directory'),
            (original.replace('cd "$RUNNER_TEMP/accepted-para23"', '# lost working directory'),
             'working directories'),
            (original.replace('python3 ' + R.COMMANDS[0], 'python3 ' + R.COMMANDS[0] + ' --unreviewed'),
             'commands and arguments'),
        )
        for workflow, message in mutations:
            archive = copy.deepcopy(self.archive)
            archive['files'][path] = workflow
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                R.verify_command_inventory(archive)

    def test_inherited_parent_and_git_tree_are_fixed(self):
        for key in ('baseCommit', 'baseTree'):
            identity = copy.deepcopy(self.inherited)
            identity[key] = '0' * 40
            with self.subTest(identity=key), self.assertRaisesRegex(ValueError, 'fixed inherited parent'):
                R.validate_inherited(self.identity, identity, self.restoration, self.before)
        for key in ('fromCommit', 'fromTree', 'toCommit', 'toTree'):
            archive = copy.deepcopy(self.restoration)
            archive[key] = '0' * 40
            with self.subTest(restoration=key), self.assertRaisesRegex(ValueError, 'Wrong restoration parent'):
                R.validate_inherited(self.identity, self.inherited, archive, self.before)
        archive = copy.deepcopy(self.archive)
        path = '.github/workflows/verify-offline-content.yml'
        archive['files'][path] = archive['files'][path].replace('accepted=' + R.INHERITED_COMMIT,
                                                               'accepted=' + P.BASELINE)
        with self.assertRaisesRegex(ValueError, 'exact parent and working directory'):
            R.verify_command_inventory(archive)

    def test_rehashed_restoration_bytes_still_require_original_git_objects(self):
        archive = copy.deepcopy(self.restoration)
        relative = 'source-vault/easy-hindi/surah-046.json'
        archive['files'][relative] += '\nUNREVIEWED RESTORATION\n'
        raw = gzip.compress(payload(archive), mtime=0)
        with override_bytes({HERE / R.RESTORE_ARCHIVE: raw}), patch.object(R, 'RESTORE_SHA256', P.sha(raw)), \
                patch.object(R.subprocess, 'run') as child:
            with self.assertRaisesRegex(ValueError, 'Restoration bytes differ from the inherited Git object'):
                R.replay()
            child.assert_not_called()
        identity, restored = copy.deepcopy(self.inherited), dict(self.before)
        restored[relative] = archive['files'][relative].encode()
        identity['files'][relative]['sha256'] = P.sha(restored[relative])
        with self.assertRaisesRegex(ValueError, 'Restoration bytes differ from the inherited Git object'):
            R.validate_inherited(self.identity, identity, archive, restored)

    def test_restoration_must_include_exactly_all_twenty_nine_predecessors(self):
        for extra in (False, True):
            archive = copy.deepcopy(self.restoration)
            if extra:
                archive['files']['tools/check.py'] = (ROOT / 'tools/check.py').read_text()
            else:
                archive['files'].pop('tools/test_easy_hindi_validation.py')
            raw = gzip.compress(payload(archive), mtime=0)
            with self.subTest(extra=extra), override_bytes({HERE / R.RESTORE_ARCHIVE: raw}), \
                    patch.object(R, 'RESTORE_SHA256', P.sha(raw)), patch.object(R.subprocess, 'run') as child:
                with self.assertRaisesRegex(ValueError, 'exactly all 29 changed predecessors'):
                    R.replay()
                child.assert_not_called()

    def test_unrelated_accepted_data_code_and_history_cannot_change(self):
        paths = (
            'source-vault/easy-hindi/surah-023.json',
            'data/easy-hindi/024.json',
            'app/src/main/assets/easy-hindi/025.json',
            'source-vault/tanzil/quran-uthmani.txt',
            'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
            'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/verify.py',
            'docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/baseline.json.gz',
            'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/literal-cases.json',
            'docs/easy-hindi-reviews/juz-22-deep-review-2026-12-08/reading-ledger.json',
            'source-vault/easy-hindi/surah-069.json',
            'docs/easy-hindi-reviews/juz-29-deep-review-2026-12-08/literal-cases.json',
            'tools/para29_publication.py',
            'tools/test_para29_publication.py',
            'source-vault/easy-hindi/surah-042.json',
            'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/verify.py',
            'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/prior_review.py',
            'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/prior-commands.json',
            'docs/easy-hindi-reviews/juz-25-deep-review-2026-12-08/accepted-main.json.gz',
            'tools/para25_publication.py',
            'source-vault/easy-hindi/surah-036.json',
            'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/verify.py',
            'docs/easy-hindi-reviews/juz-23-deep-review-2026-12-08/retained_para25.py',
            'tools/para23_25_integration.py',
            'tools/test_easy_hindi_validation.py',
            'source-vault/easy-hindi/surah-046.json',
            'docs/easy-hindi-reviews/juz-25-26-review/literal-cases.json',
        )
        for relative in paths:
            with self.subTest(path=relative):
                path = ROOT / relative
                with override_bytes({path: path.read_bytes() + b'\nUNREVIEWED CHANGE\n'}), \
                        patch.object(R.subprocess, 'run') as child:
                    with self.assertRaisesRegex(ValueError, 'Preserved input changed'):
                        R.replay()
                    child.assert_not_called()

    def test_a_rehashed_transition_cannot_modify_another_para_in_the_same_file(self):
        for surah, ref in ((39, '39:1'), (39, '39:31'), (41, '41:47')):
            relative = f'source-vault/easy-hindi/surah-{surah:03}.json'
            path = ROOT / relative
            rows = json.loads(path.read_bytes())
            next(row for row in rows if row['ref'] == ref)['teacherSummary'] += ' OUT OF SCOPE'
            raw = payload(rows)
            with self.subTest(ref=ref), override_bytes({path: raw}), \
                    patch.dict(P.TRANSITIONS, {relative: [P.TRANSITIONS[relative][0], P.sha(raw)]}):
                with self.assertRaisesRegex(ValueError, 'Outside-Para-24 row changed'):
                    P.authenticate_publication()

    def test_rehashed_manifest_cannot_rewrite_accepted_para23_para25_or_para26_metadata(self):
        relative = 'data/easy-hindi/manifest.json'
        path = ROOT / relative
        for key in ('paraTwentyThreeWordReview', 'paraTwentyFiveWordReview', 'paraTwentySixWordReview'):
            manifest = json.loads(path.read_bytes())
            manifest[key]['edition'] = 'UNREVIEWED'
            raw = payload(manifest)
            with self.subTest(metadata=key), override_bytes({path: raw}), \
                    patch.dict(P.TRANSITIONS, {relative: [P.TRANSITIONS[relative][0], P.sha(raw)]}):
                with self.assertRaisesRegex(ValueError, 'Unexpected manifest metadata change'):
                    P.authenticate_publication()

    def test_rehashed_retained_case_cannot_change_its_identity(self):
        relative = P.LEGACY_DIRECTORY + '/literal-cases.json'
        path = ROOT / relative
        cases = json.loads(path.read_bytes())
        case = next(case for case in cases if case['ref'] in P.REFS)
        case['word'] += 1
        raw = payload(cases)
        with override_bytes({path: raw}), \
                patch.dict(P.TRANSITIONS, {relative: [P.TRANSITIONS[relative][0], P.sha(raw)]}):
            with self.assertRaisesRegex(ValueError, 'Historical fixture identity/order changed'):
                P.authenticate_publication()

    def test_retained_case_deletion_cannot_be_hidden_by_an_updated_hash(self):
        relative = P.LEGACY_DIRECTORY + '/note-cases.json'
        path = ROOT / relative
        cases = json.loads(path.read_bytes())
        cases.pop()
        raw = payload(cases)
        with override_bytes({path: raw}), \
                patch.dict(P.TRANSITIONS, {relative: [P.TRANSITIONS[relative][0], P.sha(raw)]}):
            with self.assertRaisesRegex(ValueError, 'Historical fixture count changed'):
                P.authenticate_publication()

    def test_rehashed_native_source_cannot_drop_a_previous_method(self):
        path = ROOT / P.NATIVE_PATH
        method = self.identity['baselineNativeMethods'][0]
        raw = path.read_bytes().replace(('public void ' + method + '(').encode(),
                                       ('public void renamed_' + method + '(').encode(), 1)
        self.assertNotEqual(raw, path.read_bytes())
        with override_bytes({path: raw}), \
                patch.dict(P.TRANSITIONS, {P.NATIVE_PATH: [P.TRANSITIONS[P.NATIVE_PATH][0], P.sha(raw)]}):
            with self.assertRaisesRegex(ValueError, 'All 190 accepted native methods'):
                P.authenticate_publication()

    def test_rehashed_native_source_cannot_weaken_an_existing_test_body(self):
        path = ROOT / P.NATIVE_PATH
        raw = path.read_bytes()
        bodies = P.native_test_bodies(raw)
        for name in dict.fromkeys((next(iter(bodies)), 'juzTwentyThreeShortHindiTapAndHoldKeepExactTarget',
                                   'juzTwentySixContinuedHindiOpensTheExactEarlierWord')):
            body = bodies[name]
            changed = body.replace('{', '{ /* UNREVIEWED TEST BODY */', 1)
            mutated = raw.replace(body.encode(), changed.encode(), 1)
            self.assertNotEqual(raw, mutated)
            with self.subTest(method=name), override_bytes({path: mutated}), \
                    patch.dict(P.TRANSITIONS, {P.NATIVE_PATH: [P.TRANSITIONS[P.NATIVE_PATH][0], P.sha(mutated)]}):
                with self.assertRaisesRegex(ValueError, 'Accepted native test method body changed'):
                    P.authenticate_publication()

    def test_rehashing_identity_cannot_smuggle_new_tests_into_the_baseline(self):
        path = HERE / 'baseline-c0197189-identity.json'
        identity = copy.deepcopy(self.identity)
        identity['baselineNativeMethods'].append(sorted(P.ADDED_METHODS)[0])
        raw = payload(identity)
        with override_bytes({path: raw}), patch.object(P, 'IDENTITY_SHA256', P.sha(raw)):
            with self.assertRaisesRegex(ValueError, 'Accepted native inventory'):
                P.authenticate_publication()

    def test_archive_tampering_blocks_replay_before_any_child(self):
        path = HERE / 'baseline-c0197189.json.gz'
        with override_bytes({path: path.read_bytes() + b'ALTERED ARCHIVE'}), \
                patch.object(R.subprocess, 'run') as child:
            with self.assertRaisesRegex(ValueError, 'Pinned baseline archive changed'):
                R.replay()
            child.assert_not_called()

    def test_rehashing_identity_cannot_drop_an_authenticated_file(self):
        path = HERE / 'baseline-c0197189-identity.json'
        identity = copy.deepcopy(self.identity)
        identity['files'].pop('source-vault/easy-hindi/surah-023.json')
        raw = payload(identity)
        with override_bytes({path: raw}), patch.object(P, 'IDENTITY_SHA256', P.sha(raw)):
            with self.assertRaisesRegex(ValueError, 'fixed accepted Git tree'):
                P.authenticate_publication()

    def test_transition_requires_the_actual_accepted_predecessor(self):
        relative = 'source-vault/easy-hindi/surah-039.json'
        with patch.dict(P.TRANSITIONS, {relative: ['0' * 64, P.TRANSITIONS[relative][1]]}):
            with self.assertRaisesRegex(ValueError, 'Wrong exact publication transition'):
                P.authenticate_publication()

    def test_all_previous_baseline_evidence_cannot_be_rewritten_during_integration(self):
        for name in P.RETAINED_EVIDENCE:
            with self.subTest(name=name):
                path = HERE / name
                with override_bytes({path: path.read_bytes() + b'CHANGED OLD EVIDENCE'}):
                    with self.assertRaisesRegex(ValueError, 'Retained baseline evidence changed'):
                        P.authenticate_publication()

    def test_rehashed_snapshot_bytes_still_require_the_original_git_blob(self):
        identity, restored = copy.deepcopy(self.identity), dict(self.restored)
        relative = 'source-vault/easy-hindi/surah-039.json'
        restored[relative] += b'\nALTERED SNAPSHOT\n'
        identity['files'][relative]['sha256'] = P.sha(restored[relative])
        with tempfile.TemporaryDirectory(prefix='para24-negative-replay-') as temporary:
            with self.assertRaisesRegex(ValueError, 'accepted Git object'):
                R.reconstruct(ROOT, temporary, identity, self.archive, restored)

    def test_new_application_or_tool_source_cannot_hide_outside_the_baseline(self):
        for relative in ('app/src/main/java/com/aaris/quran/Unreviewed.java', 'tools/sitecustomize.py'):
            with self.subTest(path=relative), tempfile.TemporaryDirectory(prefix='para24-new-source-') as temporary:
                target = Path(temporary) / relative
                target.parent.mkdir(parents=True)
                target.write_text('unreviewed source\n')
                with self.assertRaisesRegex(ValueError, 'Unexpected new input outside Para 24 review'):
                    P.verify_new_file_inventory(temporary, self.identity['files'])

    def test_a_redirected_source_directory_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix='para24-directory-redirect-') as temporary:
            root = Path(temporary)
            (root / 'tools').symlink_to(ROOT / 'tools', target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'Unexpected directory redirect'):
                P.verify_new_file_inventory(root, self.identity['files'])

    def test_java_source_cannot_hide_inside_a_python_cache_directory(self):
        with tempfile.TemporaryDirectory(prefix='para24-cache-source-') as temporary:
            target = Path(temporary) / 'app/src/main/java/__pycache__/Unexpected.java'
            target.parent.mkdir(parents=True)
            target.write_text('unreviewed Java source\n')
            with self.assertRaisesRegex(ValueError, 'Unexpected new input outside Para 24 review'):
                P.verify_new_file_inventory(temporary, self.identity['files'])

    def test_only_named_generated_sqlite_journals_and_real_python_bytecode_are_exempt(self):
        with tempfile.TemporaryDirectory(prefix='para24-generated-sidecars-') as temporary:
            root = Path(temporary)
            accepted = ('.git', 'app/src/main/assets/hadith.sqlite.tmp-journal',
                        'app/src/main/assets/quran.sqlite-wal',
                        'tools/__pycache__/build_easy_hindi.cpython-311.pyc')
            for relative in accepted:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b'local generated artifact')
            P.verify_new_file_inventory(root, self.identity['files'])
            (root / 'app/src/main/assets/hadith.sqlite.tmp-journal.py').write_text('unreviewed source\n')
            with self.assertRaisesRegex(ValueError, 'Unexpected new input outside Para 24 review'):
                P.verify_new_file_inventory(root, self.identity['files'])

    def test_reconstruction_cannot_overlay_an_extra_historical_file(self):
        restored = dict(self.restored)
        restored['docs/easy-hindi-reviews/juz-18-deep-review-2026-12-08/literal-cases.json'] = b'[]\n'
        with tempfile.TemporaryDirectory(prefix='para24-negative-overlay-') as temporary:
            with self.assertRaisesRegex(ValueError, 'predecessor inventory'):
                R.reconstruct(ROOT, temporary, self.identity, self.archive, restored)

    def test_concurrent_live_mutation_is_rejected_after_historical_children_finish(self):
        path = ROOT / 'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java'
        original_read = Path.read_bytes
        original = path.read_bytes()
        changed = False

        def read_bytes(candidate):
            return original + b'\nCONCURRENT CHANGE\n' if changed and candidate == path else original_read(candidate)

        def child(*args, **kwargs):
            nonlocal changed
            changed = True

        with patch.object(Path, 'read_bytes', read_bytes), patch.object(R, 'reconstruct'), \
                patch.object(R, 'reconstruct_inherited'), \
                patch.object(R.subprocess, 'run', side_effect=child) as run, \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, 'Preserved input changed'):
                R.replay()
            self.assertEqual(run.call_count, len(R.COMMANDS) + 2)

    def test_historical_failure_propagates_and_live_inputs_are_rechecked(self):
        authenticate = P.authenticate_publication
        events = []

        def authenticated(repo):
            events.append('authenticate')
            return authenticate(repo)

        def child(command, **kwargs):
            events.append('child')
            raise subprocess.CalledProcessError(1, command)

        with patch.object(P, 'authenticate_publication', side_effect=authenticated), \
                patch.object(R, 'reconstruct'), patch.object(R, 'reconstruct_inherited'), \
                patch.object(R.subprocess, 'run', side_effect=child), \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(subprocess.CalledProcessError):
                R.replay()
        self.assertEqual(events, ['authenticate', 'child', 'authenticate'])


if __name__ == '__main__':
    unittest.main()
