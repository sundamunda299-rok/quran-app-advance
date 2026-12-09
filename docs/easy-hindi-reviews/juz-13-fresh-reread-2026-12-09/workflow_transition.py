"""Exact workflow routing changes; every accepted gate and argument is retained."""
from pathlib import Path
import subprocess

BASELINE = '68ccc016017975b207af586010ec9fc87b3f62fd'
TREE = '38813b9ba60e93e1fee6de7eeccc376a1f65ee73'
PREVIOUS = 'docs/easy-hindi-reviews/juz-12-fresh-reread-2026-12-09'
CURRENT = 'docs/easy-hindi-reviews/juz-13-fresh-reread-2026-12-09'


def expected_workflow(root):
    text = subprocess.check_output(['git', '-C', str(root), 'show', BASELINE + ':.github/workflows/verify-offline-content.yml']).decode()
    anchor = f"      - '{PREVIOUS}/**'\n"
    assert text.count(anchor) == 2
    text = text.replace(anchor, anchor + f"      - '{CURRENT}/**'\n")
    preparation = f'''      - name: Prepare accepted main before the fresh Para 13 review
        run: |
          set -euo pipefail
          accepted={BASELINE}
          git fetch --no-tags --depth=1 origin "$accepted"
          test "$(git rev-parse "$accepted^{{tree}}")" = {TREE}
          snapshot="$RUNNER_TEMP/accepted-para13-baseline"
          git worktree add --detach "$snapshot" "$accepted"
          git -C "$snapshot" diff --exit-code "$accepted" --
'''
    for name in ('Rebuild and verify all evidence with networking disabled', 'Replay the exact historical offline workflow'):
        anchor = '      - name: ' + name + '\n'
        assert text.count(anchor) == 1
        text = text.replace(anchor, preparation + anchor, 1)
    old = f'python3 {PREVIOUS}/integration.py'
    assert text.count(old) == 14
    text = text.replace(old, f'python3 {CURRENT}/integration.py')
    # Para 12 already routes the three older direct checks with --previous-script.
    # Their arguments above stay intact; its own direct regression suite is replayed
    # on the exact accepted Para 12 publication rather than on successor data.
    for file in ('verify.py', 'test_integration.py'):
        assert f'python3 {PREVIOUS}/{file}\n' not in text
    old = f'          python3 {PREVIOUS}/test_review.py\n'
    assert text.count(old) == 1
    anchor = f'          python3 {CURRENT}/integration.py --accepted-check test_review.py\n'
    text = text.replace(old, anchor, 1)
    text = text.replace(anchor, anchor + f'          python3 {CURRENT}/verify.py\n' + f'          python3 {CURRENT}/test_review.py\n', 1)
    return text.encode()
