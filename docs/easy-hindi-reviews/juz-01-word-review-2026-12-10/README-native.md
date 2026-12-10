# Para 1 native reader verification

This review covers Al-Fatihah 1:1–7 and Al-Baqarah 2:1–141: 148 ayahs,
2,522 numbered Arabic words, and the four unnumbered opening words displayed
before 2:1. The linguistic review and the native gesture verification are
separate forms of evidence. A working tap does not by itself prove a translation
or an owner assignment correct.

## What each direction selects

The production reader has a deliberate distinction between a primary owner and
additional shared owners. A shared Hindi fragment can express a contribution
from more than one Arabic word. It still has one explicit reverse target.

| Gesture | Arabic underline and details | Hindi highlight |
| --- | --- | --- |
| Tap or hold an Arabic word | The exact touched word and its individual card | Every fragment owned by that word's link, including its shared fragments |
| Tap or hold a Hindi fragment | Its explicit primary link, including every member when that primary is a reviewed multiword expression | The complete Hindi meaning assigned to that primary link |
| Tap or hold reviewed supplied Hindi with no separate Arabic word | Existing selection and pin state are preserved; no Arabic target is invented | Existing paint is preserved |

Additional shared owners do **not** all become Arabic underlines when a Hindi
fragment is touched. In `LinkedAyahTranslation.java`, `renderTranslation` builds
the primary `Target` from `segment.link`; `HindiSpan.activate` selects that
target's first word. `select` and `detailsSelection` use the primary link's
complete first-to-last range. The separate `owners` list controls
`HindiSpan.isActive`, which is how shared fragments receive forward paint.

Consequently, the independent reverse fixtures' `expectedWords` list is the
exact primary Arabic group. Independent literal fixtures separately verify
every relevant shared owner's forward Hindi selection. These two assertions
must not be conflated: checking only one direction would miss a real class of
mapping mistakes.

The larger Arabic clause background is also separate from the word underline.
It provides the complete reading context; it does not change which word or
phrase was selected. Clause fixtures independently check the first and last
Arabic positions and their visible explanation.

## Coverage

`ParaOneReviewTest.java` supplements the retained `ReaderHitTest.java` suite.
Its ten methods use API 35 production Android text and layout classes under
Robolectric native graphics at reader widths of 360 and 510 pixels.

- Every Arabic body and opening word receives a fresh tap and hold from both a
  clear reader and a reader with a different word selected. The assertions cover
  callback identity, gesture type, exact individual underline, full Hindi paint,
  individual details, and visible context/base/note fields.
- Every linked Hindi lexical run receives a fresh tap and hold in collapsed and
  expanded reading layouts. Assertions cover its primary link, every member of
  a primary group, complete Hindi paint, notes, and pin state.
- Every reviewed neutral lexical run is touched in clear, selected, and pinned
  states at both widths. Unlisted neutral lexical text fails the traversal.
- Independent literal, reverse, individual-card, and whole-clause fixtures
  verify the separately reviewed linguistic decisions. A neighboring note
  cannot satisfy an individual word's expected note.
- The actual generated `ContentStore` database supplies all 2,522 body cards and
  four opening cards. Each is compared with its expanded reviewed Arabic
  identity and all three authored Hindi fields; source attribution is retained.

The full traversal's mechanically derived expectations establish consistency
between production data and gesture rendering. Independent fixture expectations
and the recorded sequential readings establish the semantic review; those
expectations were authored separately from the generated selection arrays.

Twelve earlier inline expectations have exact reviewed successors in
`native-inline-transition-cases.json`. The original test methods and their
complete predecessor literals remain present. The retained harness checks the
transition file's hash, the twelve exact identities, original method provenance,
and the complete ordered predecessor anchor/text list. It does not replace an
expectation merely because it has the same verse and word number.

## Reproduce

Generate the content database, then prepare the existing native harness in an
empty directory outside the checkout:

```sh
python3 tools/build_content.py
python3 docs/easy-hindi-reviews/native-reader/prepare.py \
  --repo "$PWD" --workdir /tmp/para-one-native
python3 docs/easy-hindi-reviews/juz-01-word-review-2026-12-10/run_native_review.py \
  --repo "$PWD" --workdir /tmp/para-one-native \
  --results-dir /tmp/para-one-native-results
```

The runner accepts `--maven` for an explicit executable and repeatable
`--maven-arg` options for Maven settings or a predownloaded Robolectric runtime.
The existing CI runtime checksum and dependency settings can be reused. Do not
pass `--methods` for a complete run; an explicit subset is recorded as partial
coverage.

Each method runs in a fresh bounded Maven JVM. The runner retains logs, the
original Surefire XML and concise test receipts. It requires exactly the
requested test with no failure, error, skip or rerun substitute, authenticates
the suite/class and all XML aggregate counts, and checks all recorded input
hashes and copied Java sources after each method. A dependency failure,
malformed receipt or changed input is a failed run. Eight focused controls in
`test_native_runner.py` exercise the receipt reader's rejection paths.
Final outcomes and tested hashes are recorded in `native-verification.json`.

This is native class and motion-event verification. It is not a physical-device
session, an Android Emulator run, or an installed-APK visual inspection. The
widths describe the test reader's pixel layout; no particular handset is claimed.
