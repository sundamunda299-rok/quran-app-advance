# Para 29 independent engineering review

Accepted input: `a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e` (Para 28 main).
Scope: 67:1–77:50. The semantic readers and lead own the actual Arabic/Hindi
reading. This review separately follows the production selection code and checks
data publication and regression coverage. It does not treat a script as a reading.

## Selection behavior inspected

`QuranText` retains each canonical word's ID and source offsets. It converts the
stored Unicode code-point offsets to Android UTF-16 offsets, then uses the actual
shaped selection bounds on the touched line. The same word must receive touch
down and touch up. A nearest-caret lookup cannot move a short word's target to
its neighbor. All Quran surahs use this route.

`ReadingAlignment` gives a Hindi segment one primary reverse target and optional
additional forward-highlight owners. `LinkedAyahTranslation` keeps those owners
as references to the exact same link targets. Selecting an Arabic word therefore
highlights all of its separately authored Hindi pieces, while a Hindi tap selects
that segment's declared primary Arabic word. The faint clause background is
separate from the active Arabic word underline. Para 29 has only singleton Arabic
links; no neighboring Arabic words are silently selected as a phrase group.

The two inherited nonlocal fragments retain exact source IDs: **था** in 69:34
points to `Q:69:33:W:2`; **में** in 77:42 points to `Q:77:41:W:3`. The Android
screen opens that earlier word's detail sheet through `content.word(wordId)`.
This is not a claim that the current ayah contains or underlines that earlier
word. The supplied **मेरे ज़िम्मे है** in 72:23 has no local target; its visible
clause note explains the ellipsis, and its separate retained gesture test rejects
selection of a neighboring word.

The explanation panel merges individual word, group and clause notes, removing
only exact or contained duplicates. Consequently a word's ordinary note does
not hide the independent clause explanation in 77:39. No additional production
Java defect was established during this code inspection; this rereview changes
content and expectations, not the production selection implementation.

## Baseline findings and accepted corrections

An independent structural comparison at the accepted baseline checked **431
ayahs and all 2,661 runtime/export word-card triplets**. Every explicit source
override agreed with the runtime and expanded export. It found 220 shared Hindi
spans, the two exact earlier-ayah fragments above, and the one explained neutral
predicate. There was no generation drift.

Comparing card wording with the full set of selected Hindi pieces produced 43
differences for semantic inspection. Most reflect repeated shared grammar,
Hindi word order or deliberately explanatory card wording. They were not
mechanically rewritten. Two candidates were independently accepted by the
semantic readers: 70:40 word 4's contextual card now includes the shared **के**;
76:28 word 7's card no longer borrows **उनकी**, which belongs to the neighboring
explicit pronoun in word 8. The other reader findings are documented separately.

## Current-data gate and preservation

`verify_review.py` validates every source row, refined clause, runtime row and
expanded row in Para 29. It directly compares all actual base/context/note
triplets across representations, checks complete visible ownership and exact
nonlocal exceptions, and checks all 11 four-word openings. New independent
literal, reverse, card/note and full-text expectations are distinct from those
structural comparisons.

`baseline-scope.json` was made from the accepted Git objects. Its own byte hash
is pinned in the verifier. It protects normalized JSON for **308 out-of-scope
source/runtime/export files**, including Fatiha, plus **15 canonical, reference
and historical reading files** by byte hash. Every old per-para manifest field
remains unchanged, and the previous latest-audit record is retained separately.

The three new reading records must cover exactly 206, 225 and 431 ordered ayahs,
respectively, with nonempty per-ayah conclusions and hashes of the final reviewed
source rows. The hashes identify the accepted bytes; they cannot certify that
the reading was performed or that a translation is correct.

Ten inherited aggregate fixture files retain their counts and ordering. Any
necessary expectation update must name its precise file, index, original case,
new case and review reason in `fixture-adjustments.json`. Reversing only those
recorded substitutions must reconstruct the accepted predecessor digest. A case
cannot disappear, move to another Arabic identity or change outside Para 29.

One native test method, `paraTwentyNineRereviewClarificationsSelectExactWordsAndNotes`,
calls the existing literal, reverse-gesture and visible word-note helpers for
the new independent cases. Removing exactly that method reconstructs the entire
accepted native Java file byte for byte. All **204 incoming test methods and
their helper logic** remain intact; the current suite has **205 methods**.

The current CI commands add the new gate and its focused mutation controls while
retaining the existing live Para 24/27/28 checks and the authenticated historical
Para 27 replay. No historical publication pin was weakened to accept new data.

After generation, all **11 focused local mutation controls passed** with zero
failures, errors or skipped tests. They reject a wrong primary owner on the new
69:42 phrase even when a shared owner preserves its forward highlight, stale
70:40 and 76:28 cards, missing or stale reading records, changed native assertions,
unrecorded old-oracle edits and deletion of an inherited case. The observed run
and tested review-input hashes are recorded in `engineering-mutation-results.json`.

The generated diff contains 21 changed authored rows: five visible content/card
clarifications and 16 editorial-only rows. Only 69:42 changes its complete reading
paragraph. The summaries change at 69:42 and 77:39. Runtime/export files change
only for Surahs 69, 70, 76 and 77, plus publication manifests. The out-of-scope
content gate passes independently of those expected changes.

## Native execution limit

The isolated local baseline harness prepared successfully with the pinned
AndroidX AARs, Temurin 17 and Maven 3.9.9. Its **338 input files** were frozen;
337 tracked inputs matched the accepted Git revision, and the remaining input
was the locally generated `quran.sqlite`.

The native test command stopped **before compilation and before any test**:
the earlier Maven dependency cache was no longer present, and Maven Central
could not resolve in this execution environment. The exact zero-test receipt
and log are retained as `engineering-native-baseline-attempt.json` and
`engineering-native-baseline-blocked.log`. They are not passing native evidence.

The final revision therefore relies on the unchanged full GitHub Actions
`reader-taps` job for actual Android API 35/Robolectric native execution at
360 and 510 pixels. Its complete Para 29 traversal covers Arabic words from
clear and different-word selections, plus every Hindi lexical target in both
layouts. Independent reverse fixtures additionally exercise taps and long
presses. The exhaustive Para 29 traversal does not claim long presses on every
Hindi token, and no physical-device test is claimed.
