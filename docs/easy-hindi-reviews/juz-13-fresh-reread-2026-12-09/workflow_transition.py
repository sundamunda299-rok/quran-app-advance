"""Exact workflow routing changes; every accepted gate and argument is retained."""
from pathlib import Path
import subprocess

BASELINE = '3494c42760bf614c649965ddd54f609eb302202b'
TREE = '70483e2ab008bffa55d3a263612f9bbc5e501463'
PREVIOUS = 'docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09'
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
    assert text.count(old) == 11
    text = text.replace(old, f'python3 {CURRENT}/integration.py')
    for file in ('verify.py', 'test_review.py', 'test_integration.py'):
        old = f'          python3 {PREVIOUS}/{file}\n'
        assert text.count(old) == 1
        text = text.replace(old, f'          python3 {CURRENT}/integration.py --accepted-check {file}\n', 1)
    anchor = f'          python3 {CURRENT}/integration.py --accepted-check test_integration.py\n'
    text = text.replace(anchor, anchor + f'          python3 {CURRENT}/verify.py\n' + f'          python3 {CURRENT}/test_review.py\n', 1)
    return text.encode()
