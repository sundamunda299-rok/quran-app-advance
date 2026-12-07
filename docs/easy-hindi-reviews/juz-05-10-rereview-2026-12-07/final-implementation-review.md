# Independent final implementation review

Date: **7 December 2026 (Asia/Kolkata)**.
Baseline: `7dc155ee3f7242a249a6b25819f141a18d776b7a` (main after PR #130).
Reviewed edition: **1.3.33**, on `fix/paras-5-10-manual-rereview`.

## Scope and decision

An independent reviewer examined the existing uncommitted implementation,
regression fixtures and audit continuity before commit. This review found no
blocking implementation defect in the inspected changes. The final native,
offline-content and Android CI results remain separate merge gates; this
document does not claim that those gates have passed.

This is **not a fresh complete Quran rereading**. The earlier primary and
independent reading ledgers document the full content readings. This review
examined their implementation, read the new regression expectations and
targeted clause changes, and performed mechanical identity comparisons.
Scripts used here compared explicit data and hashes; they did not decide
Arabic/Hindi meaning or supply another semantic-reading pass.

## Files and behavior inspected

- The `tools/build_easy_hindi.py` diff: edition 1.3.33, the new content-review
  metadata, preservation of the previous five-pass audit, and the explicit
  requirement for full native CI before merge. No generation algorithm change
  is introduced by this diff.
- The historical para 6/7 `verify.py` diff and its new
  `retained-evidence-overlay.json`: exact current-file pins, journal pin,
  reconstructed historical objects, and unchanged historical receipts.
- The four new `ReaderHitTest.java` methods and their existing helper paths:
  exact forward character sets, independent reverse primary owners, visible
  word-card content, and neutral-fragment behavior. Reverse expectations come
  from authored fixture positions rather than the loaded production owners.
- The cumulative older para 5, 6/7 and 8/10 fixture changes, the new fixtures,
  and the workflow path additions that make the new audit directory a CI
  trigger.
- The five source-clause joins at 4:90, 4:127, 5:111, 7:149 and 7:185.

Production reader Java is unchanged. The new tests use the production reader
and existing MotionEvent helpers. Reverse and neutral checks cover taps and
holds in collapsed Hindi paragraphs and expanded reading clauses, at 360 and
510 **pixel** widths. These are not physical-handset tests.

## Mechanical comparisons actually executed

All comparisons below were read-only, using the current files and `git show
HEAD:<path>` for the baseline. Python was invoked with `-B`; no test source or
content file was modified by these comparisons.

### Exact historical reconstruction

Called `rereview_historical_snapshot(repo)` from the updated verifier. For all
nine source/export/runtime files for Surahs 4, 5 and 6:

1. The current raw-file and canonical hashes passed their pinned checks.
2. Each reconstructed historical JSON object equalled the actual baseline
   object read directly from Git.
3. Each recorded baseline raw-file SHA-256 equalled the SHA-256 of the actual
   baseline Git bytes.

All nine comparisons passed. This independently checks the overlay against
Git, rather than accepting its declared before objects on their own.

### Exact change counts and journal values

Compared every source row in Surahs 4–9 with the baseline. The ordered set of
actual changed references equals `statistics.changedRefs` in `changes.json`:
**103 distinct changed source ayahs**. All full Hindi paragraphs and teacher
summaries are unchanged, and no source reference was added or removed.

| Para | Actual changed source ayahs |
| --- | ---: |
| 5 | 18 |
| 6 | 20 |
| 7 | 37 |
| 8 | 7 |
| 9 | 15 |
| 10 | 6 |
| **Total** | **103** |

Separately compared every exported Arabic token's `baseMeaning`,
`contextMeaning` and `teacherNote` with the baseline. The resulting **196
changed word-card records**, including every before/after field value and
Arabic token identity, exactly equal all `displayWordCardChanges` entries in
the journal. Arabic token IDs and Arabic text are unchanged.

These are counts of changed records, not counts of mistranslated verses or
additional reading passes.

### Preserved earlier evidence

`git diff --name-only` reported no change under the para 6/7 raw `evidence/`
directory or to its `final-two-read-coverage.json`. The updated verifier
labels reconstructed rows as historical and does not credit those old
readings to the newly changed rows.

`git diff --check` also passed at this review checkpoint.

## Clause joins and regression expectations

The old and current clause boundaries, Hindi text, connectors and source
notes were displayed and read for all five joined-clause cases:

| Ayah | Observed preservation |
| --- | --- |
| 4:90 | The first two clauses join at words 1–17. Both Hindi portions, the internal `या`, and both distinct notes remain. |
| 4:127 | Words 8–31 share the supported preposition relation. Both Hindi portions and both distinct notes remain. |
| 5:111 | Words 1–13 join so the repeated result fragment can refer to the earlier owner. The Hindi `तो` and both distinct notes remain. |
| 7:149 | Words 1–18 join. The complete Hindi remains, and the identical note previously repeated in both clauses is retained once. |
| 7:185 | Words 1–18 join; words 19–22 retain their separate clause. The complete Hindi remains, and the duplicate identical note in the joined portion is retained once. |

No loss of Hindi text or distinct explanatory note was found in these joins.
Keeping the first connector as the combined clause's metadata does not remove
the later connector from the displayed Hindi.

Read all entries in the new fixtures: **145** literal forward cases, **218**
reverse cases, **45** card cases and **12** neutral cases. Their inventory
counts were also checked mechanically. The expectations agree with the
recorded ownership decisions, including joined-word splits, explicit shared
pronouns and coordinated case markers. Deliberate controls retain the real
result lam at 6:77, emphatic `तो` at 9:50 and sudden-response construction at
9:58. The old fixture adjustments follow these recorded corrections rather
than deleting the affected assertions.

The inspected helper paths check exact independently specified forward
characters and reject ambiguous anchors. Reverse helpers require the expected
callback, selected word and tap/hold pin state. Neutral helpers require the
selection, highlight, callback count and unpinned state to stay unchanged.
Actual execution of the final native suite is still required separately.

## Negative controls actually executed

Used `unittest.mock.patch.object(Path, "read_bytes", ...)` to append a newline
only to a selected mocked read. Repository bytes were never changed.

| Mocked mutation | Observed rejection |
| --- | --- |
| `retained-evidence-overlay.json` | `Pinned para 5–10 identity overlay` |
| Current runtime asset `app/src/main/assets/easy-hindi/004.json` | `Current rereview file hash` |
| Current `changes.json` | `Pinned rereview change journal` |

All three mutations raised the expected validation error. The clean current
snapshot passed the independent identity comparisons above.

## Review finding and remaining gates

One documentation issue was reported to the primary reviewer: the draft
README called the widths `dp` and described the expanded mode as Arabic.
The test code uses pixel widths and expands the Hindi reading clauses. The
primary reviewer is correcting that wording.

**Independent implementation signoff:** no remaining code, fixture or
evidence-continuity blocker was found within this review's scope. Final
native/CI results and the actual merge identity must be recorded by the
primary reviewer before reporting the whole task as merged and complete.
