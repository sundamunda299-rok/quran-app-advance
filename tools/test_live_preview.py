#!/usr/bin/env python3
"""Focused real-child-process checks for failed edits, recovery and cleanup ownership."""
import importlib.util
import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

spec = importlib.util.spec_from_file_location('live_preview', Path(__file__).with_name('live_preview.py'))
preview = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = preview
spec.loader.exec_module(preview)


class WatcherChecks(unittest.TestCase):
    def test_long_run_streams_current_heartbeat_and_keeps_complete_log(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            log = root / 'soak.log'
            log.write_text('previous invocation\n')
            pool = preview.OwnedProcesses()
            visible = io.StringIO()
            try:
                with contextlib.redirect_stdout(visible):
                    pool.run([sys.executable, '-c',
                              'import time; print("SOAK heartbeat", flush=True); time.sleep(.05); print("SOAK PASS")'],
                             cwd=root, log=log, stream=True)
                self.assertEqual('SOAK heartbeat\nSOAK PASS\n', visible.getvalue())
                self.assertEqual('previous invocation\n' + visible.getvalue(), log.read_text())
                self.assertFalse(pool.children)
            finally:
                pool.close()

    def test_streamed_failure_remains_a_failed_command(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            pool = preview.OwnedProcesses()
            visible = io.StringIO()
            try:
                with contextlib.redirect_stdout(visible), self.assertRaisesRegex(preview.PreviewError, 'exited 7'):
                    pool.run([sys.executable, '-c', 'print("SOAK failed source identity", flush=True); raise SystemExit(7)'],
                             cwd=root, log=root / 'failed.log', stream=True)
                self.assertIn('failed source identity', visible.getvalue())
                self.assertFalse(pool.children)
            finally:
                pool.close()

    def test_owned_xvfb_keeps_settings_before_persistent_clients_start(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            processes = Mock()
            def stop_after_mapping(*_):
                command = processes.spawn.call_args.args[0]
                self.assertEqual('Xvfb', command[0])
                self.assertIn('-noreset', command, 'The final xmodmap disconnect must not reset its changes')
                self.assertEqual('tcp', command[command.index('-nolisten') + 1])
                self.assertEqual(1, processes.spawn.call_count, 'Lifetime policy must exist before GUI/VNC clients')
                raise preview.PreviewError('test reached keyboard setup')
            with patch.object(preview, 'Path', return_value=root / 'x11-sockets'), \
                    patch.object(preview.shutil, 'which', return_value='/usr/bin/Xvfb'), \
                    patch.object(preview, 'wait_ready'), \
                    patch.object(preview, 'reserve_unicode_slots', side_effect=stop_after_mapping):
                with self.assertRaisesRegex(preview.PreviewError, 'test reached keyboard setup'):
                    preview.ensure_desktop(root, processes, ':99', 6080, '520x1000')

    def test_unicode_map_reset_cannot_report_success(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / '.X99-lock').write_text('111\n')
            (root / 'desktop').mkdir()
            child = Mock(pid=111)
            child.poll.return_value = None
            processes = Mock()
            keymap = 'keycode 150 = XF86Sleep\nkeycode 248 = NoSymbol\n'
            outputs = [keymap, 'control Control_L (0x25)\n', keymap]
            reads = [subprocess.CompletedProcess([], 0, stdout=value, stderr='') for value in outputs]
            with patch.object(preview, 'Path', return_value=root), \
                    patch.object(preview.shutil, 'which', return_value='/usr/bin/xmodmap'), \
                    patch.object(preview.subprocess, 'run', side_effect=reads):
                with self.assertRaisesRegex(preview.PreviewError, 'discarded.*mapping'):
                    preview.reserve_unicode_slots(root, processes, {'DISPLAY': ':99'}, '99', child)
            processes.run.assert_called_once()

    def test_unicode_map_refuses_a_display_owned_by_another_pid(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / '.X99-lock').write_text('222\n')
            child = Mock(pid=111)
            child.poll.return_value = None
            processes = Mock()
            with patch.object(preview, 'Path', return_value=root):
                with self.assertRaisesRegex(preview.PreviewError, 'ownership'):
                    preview.reserve_unicode_slots(root, processes, {'DISPLAY': ':99'}, '99', child)
            processes.run.assert_not_called()

    def test_unicode_slots_keep_text_navigation_and_modifiers(self):
        keymap = '''keycode  9 = Escape NoSymbol Escape
keycode 24 = q Q q Q at Greek_OMEGA
keycode 67 = F1 F1 F1 F1 XF86Switch_VT_1
keycode 105 = Control_R NoSymbol Control_R
keycode 119 = Delete NoSymbol Delete
keycode 133 = Super_L NoSymbol Super_L
keycode 150 = XF86Sleep NoSymbol XF86Sleep
keycode 151 = 0x1008ff12 NoSymbol 0x1008ff12
keycode 200 = XF86CustomModifier NoSymbol
keycode 248 = NoSymbol NoSymbol
'''
        modifiers = 'control Control_R (0x69)\nmod4 Super_L (0x85), XF86CustomModifier (0xc8)\n'
        commands, free = preview.unicode_slot_plan(keymap, modifiers)
        self.assertEqual(['keycode 150 = NoSymbol', 'keycode 151 = NoSymbol'], commands)
        self.assertEqual(1, free)

    def test_compile_failure_recovery_and_process_ownership(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            pool = preview.OwnedProcesses()
            session = preview.LiveSession(pool)
            source = root / 'edit.py'
            outsider = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])
            count = 0
            def build():
                nonlocal count
                count += 1
                target = root / f'snapshot-{count}.py'
                target.write_text(source.read_text())
                subprocess.run([sys.executable, '-m', 'py_compile', target], check=True,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                return preview.Launch([sys.executable, str(target)], root, dict(os.environ), root / f'{count}.log')
            try:
                source.write_text('import time\ntime.sleep(60)\n')
                self.assertTrue(session.rebuild(build, lambda: True))
                first = session.child
                source.write_text('broken =\n')
                self.assertFalse(session.rebuild(build, lambda: True))
                self.assertIs(session.child, first)
                self.assertIsNone(first.poll(), 'Failed compilation must leave the real previous child running')
                def malformed_manifest():
                    raise preview.ET.ParseError('Incomplete manifest while editing')
                self.assertFalse(session.rebuild(malformed_manifest, lambda: True))
                self.assertIsNone(first.poll(), 'Invalid manifest XML must also preserve the previous preview')
                source.write_text('import time\nfixed = True\ntime.sleep(60)\n')
                self.assertFalse(session.rebuild(build, lambda: False))
                self.assertIsNone(first.poll(), 'A superseded compilation must not replace the current child')
                self.assertTrue(session.rebuild(build, lambda: True))
                self.assertIsNot(session.child, first)
                self.assertIsNotNone(first.poll())
                self.assertIsNone(session.child.poll())
                pool.close()
                self.assertIsNotNone(session.child.poll())
                self.assertIsNone(outsider.poll(), 'Cleanup must not kill another Python/JVM-like process')
            finally:
                pool.close()
                outsider.terminate()
                outsider.wait(timeout=5)

    def test_debounce_coalesces_edits_and_failed_signature_does_not_spin(self):
        debounce = preview.Debouncer(.6)
        debounce.observe('first', 0)
        debounce.observe('newer', .4)
        self.assertIsNone(debounce.take(.9))
        self.assertEqual('newer', debounce.take(1.01))
        self.assertIsNone(debounce.take(10), 'An unchanged failed save must wait for another edit')
        debounce.observe('fixed', 11)
        self.assertEqual('fixed', debounce.take(11.61))

    def test_file_creation_deletion_and_resources_have_distinct_signatures(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            java, assets = root / 'java', root / 'assets'
            java.mkdir(); assets.mkdir()
            source = java / 'Main.java'
            source.write_text('first')
            (assets / 'corpus.sqlite').write_bytes(b'unchanged fixture')
            original = preview.fingerprint([java, assets])
            resource = preview.fingerprint([assets])
            source.write_text('second source version')
            self.assertNotEqual(original, preview.fingerprint([java, assets]))
            self.assertEqual(resource, preview.fingerprint([assets]), 'Java edits must reuse the resource cache')
            created = java / 'New.java'
            before = preview.fingerprint([java])
            created.write_text('new')
            self.assertNotEqual(before, preview.fingerprint([java]))
            created.unlink()
            self.assertEqual(before, preview.fingerprint([java]))


if __name__ == '__main__':
    unittest.main()
