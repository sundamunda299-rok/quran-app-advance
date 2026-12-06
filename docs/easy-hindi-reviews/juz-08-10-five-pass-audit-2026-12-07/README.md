# Paras 8, 9 and 10: five complete manual read/fix loops

Date: **7 December 2026 (Asia/Kolkata)**. Easy Hindi edition: **1.3.32**.

Baseline commit: `83f054285efad416718f638ce90f7707d1d99526`.
Branch: `fix/paras-8-10-five-pass-review`.

This is a new five-loop review of the current baseline, separate from the
[earlier Para 8–10 audit](../juz-08-10-final-audit-2026-12-07/README.md).
The requested review is complete: each loop covered all three paras, fixes
were applied after the complete loop, and the next loop read the rebuilt data.
The final changed passages and cards were reread after the fifth loop's fixes.

## Scope and method

| Para | Inclusive ayahs | Ayahs | Arabic body words | Opening words |
| --- | --- | ---: | ---: | ---: |
| 8 | 6:111–7:87 | 142 | 2,566 | 4 before 7:1 |
| 9 | 7:88–8:40 | 159 | 2,487 | 4 before 8:1 |
| 10 | 8:41–9:92 | 127 | 2,389 | 0 |
| Total | 6:111–9:92 | **428** | **7,442** | **8** |

Two AI reviewers, the primary reviewer and one independent reviewer, read
ordered Arabic words and Hindi clauses, word meanings, complete Hindi spans,
primary/shared selection owners and summaries. `jq` was used only to display
the actual text in ordered, bounded batches. No script or automatic language
checker performed or substituted for the five content readings. Truncated or
unavailable output was displayed again before its coverage was counted.

Every loop covers all 428 ayahs **across the two reviewers**. Neither reviewer
is claimed to have read all 428 alone in each loop. The independent reviewer
reported candidates, and the primary reviewer independently inspected them
before accepting an edit; the independent reviewer also checked the primary
reviewer's candidates. Existing repository audit claims were not counted as
any of these five new readings.

In the first loop, word teaching notes were inspected for suspected issues;
it was not a complete reading of every teaching note. All word teaching notes
were explicitly covered in the second complete loop.
Authored clause notes and the two openings received separate ordered readings;
later passes revisited the notes relevant to their findings. The final reread
covered every changed card and its new note. Arabic text and para boundaries
remain canonical Tanzil content. There is no opening Bismillah before 9:1.

### Actual complete-loop coverage

| Loop | Primary reviewer | Ayahs | Independent reviewer | Ayahs | Ayahs changed after the complete loop |
| --- | --- | ---: | --- | ---: | ---: |
| 1 | 6:111–165; 7:1–87 | 142 | 7:88–206; 8:1–75; 9:1–92 | 286 | 20 |
| 2 | 7:88–206; 8:1–75; 9:1–30 | 224 | 6:111–165; 7:1–87; 9:31–92 | 204 | 17 |
| 3 | 6:111–165; 7:1–32; 8:1–75; 9:1–92 | 254 | 7:33–206 | 174 | 25 |
| 4 | 6:111–165; 7:1–159; 8:1–40; 9:69–92 | 278 | 7:160–206; 8:41–75; 9:1–68 | 150 | 26 |
| 5 | 7:160–206; 8:1–75; 9:1–92 | 214 | 6:111–165; 7:1–159 | 214 | 52 |

Additional independent readings of reported targets and post-fix rereads do
not count as an extra complete pass. Each complete-loop row totals 428.

## Result and exact change record

The five loops made **140 changed-ayah events affecting 120 unique ayahs**.
An ayah may have a different issue corrected in a later loop; the 140 events
must not be described as 140 distinct ayahs or 140 mistranslations.

Most changes concern the word selected by a Hindi tap, shared forward
highlighting, or the distinction between a literal word meaning and its Hindi
sentence meaning. The only complete-verse wording edit is **6:128**:
`सिवाय जो अल्लाह चाहे` becomes `सिवाय उसके जो अल्लाह चाहे`.
No verse summary changes in this review.

[changes.json](changes.json) records every changed field, its previous value,
its final value within that loop, and the loop/ref. It was mechanically
packaged from the manually recorded before/after journals. Journal continuity
was checked from the baseline through all five loops, and the final journal
state matches every current source row in Surahs 6–9. This packaging check is
not a content-reading pass.

### Loop 1 — primary owners, supplied text and one Hindi wording fix

Ten reverse selections were assigned to the Arabic word that supplies the
selected Hindi meaning, retaining legitimate shared forward links. Examples
include **7:115 `डालें` (word 10)**, **7:156 `जो` (word 27)**,
**7:160 `मालूम हो गई` (word 22)** and **8:2 `होते` (word 5)**.
The other primary repairs are 7:185, 7:188, 8:49, 9:45, 9:91 and 9:92.

Nine supplied Hindi fragments became neutral: `न` in 6:157 and 7:173,
the three `मगर` fragments in 7:179, and `और` in 7:200, 8:17, 8:22 and 8:26.
Their taps must not select an unrelated neighboring Arabic word. Literal
cards for 6:157, 7:173, 8:22, 9:54 and 9:74 were clarified. The full Hindi
wording in 6:128 was repaired as described above.

Changed refs: 6:128, 6:157; 7:115, 7:156, 7:160, 7:173, 7:179, 7:185,
7:188, 7:200; 8:2, 8:17, 8:22, 8:26, 8:49; 9:45, 9:54, 9:74, 9:91, 9:92.

### Loop 2 — attached words, shared endings and teaching notes

Five more supplied fragments became neutral: 7:132, 7:150, 7:158, 8:69
and 9:74. At **7:166**, `जिससे` was divided into independently selectable
`जिस` and `से`, with appropriate primary and shared owners. Shared
postpositions were completed in 8:46, 9:17 and 9:69.

The covenant explanation in all three 7:172 clause notes was corrected.
Literal/context cards were clarified in 7:166, 8:49, 9:32, 9:45, 9:60,
9:91 and 9:92, and the 9:84 note explained the Hindi genitive construction.

Changed refs: 7:132, 7:150, 7:158, 7:166, 7:172; 8:46, 8:49, 8:69;
9:17, 9:32, 9:45, 9:60, 9:69, 9:74, 9:84, 9:91, 9:92.

### Loop 3 — relative words, supplied connectors and suffix meanings

The primary owner of **7:51 `जिन्हें`** now follows word 1; its previous
word-6 relationship remains shared. Six supplied `कि` fragments became
neutral in 7:73, 7:129, 7:145, 7:167, 8:59 and 9:43.

Shared postpositions were completed in 7:127, 7:147, 9:29 and 9:36.
Literal cards were clarified at 6:122, 6:138, 6:141, 6:145; 7:6, 7:101,
7:137, 7:139, 7:195; 9:21, 9:43, 9:63, 9:68, 9:72 and 9:89.
These preserve the pronoun or tense carried by the Arabic word while keeping
the established Hindi sentence wording.

The proposed change to **7:143 `ताकि`** was rejected after checking the
imperative/result construction. A possible issue was not edited merely
because a reviewer raised it.

### Loop 4 — shared postpositions and literal preposition/pronoun cards

Shared endings and relative references were completed in 6:115, 6:118,
6:119, 6:121, 6:135, 6:164; 7:33, 7:54, 7:56, 7:76; 8:60; 9:19 and 9:31.
Related cards preserve both the literal Arabic relation and the Hindi
construction actually displayed.

Other literal/context refinements are 6:143, 6:144; 7:28, 7:30, 7:48,
7:71, 7:148; 8:19; 9:24, 9:25, 9:28 and 9:35. The supplied `कि` before
`जब` in **9:38** became neutral. Full verse text and summaries stayed equal.

### Loop 5 — final pronoun splits, shared references and card precision

Eight constructions now select the pronoun separately from the preposition
or Hindi postposition:

| Ayah | Hindi pieces | Expected Arabic positions |
| --- | --- | --- |
| 6:145 | `उस` / `में` | 5 / 4 |
| 6:165 | `उस` / `में` | 13 / 12 |
| 7:37 | `उस` / `में से` | 15 / 14 |
| 7:56 | `उस` / `में` | 4 / 3 |
| 7:85 | `उस` / `में` | 29 / 28 |
| 7:160 | `उन` / `में से` | 36 / 34 |
| 9:29 | `उन` / `में से` | 20 / 19 |
| 9:84 | `उस` / `के` | 4 / 3, with 4 also shared for `के` |

Missing shared pronoun/relative references were completed in 6:114, 6:125,
6:143, 6:144; 7:8, 7:9, 7:37, 7:157, 7:175, 7:176; 8:34 and 9:77.
At **8:34**, `उन्हें` keeps word 2 as its primary owner and adds word 4 as
shared. At **9:77**, the entire `अल्लाह से` fragment has the verb's pronoun
as a shared relation. The final `के लिए` in 6:154 is shared across the
coordinated meanings. The supplied `कि` before `कहाँ` in 6:124 is neutral.

Thirty-eight additional card refinements preserve a literal preposition or
possessive/recipient pronoun, with the contextual Hindi meaning and a note
explaining its use. Examples are `अलैहिम`: `उन पर` in the base card and
`उन्हें` or `उनके लिए` in context; and **9:4**: `उनका तय समय` as the literal
base with `तय समय` in the Hindi sentence. These are teaching-card precision
changes, not wholesale replacement translations.

Loop 5 changed **52 ayahs and 71 authored word-card records**. The full Hindi
text and every primary/shared span in all 52 changed ayahs were independently
reread after the rebuild. Both reviewers checked all 71 affected Arabic words,
base/context cards and new notes. Unchanged Arabic tokens were not all
redisplayed in this final targeted reread; they had been read in the fifth
complete pass before the fixes.
This caught two new fallback issues at 6:145 word 5 and 6:165 word 13: the
contextual `जो … उस` had also become the base. Both bases were explicitly
set to `जो`, rebuilt and reread by both reviewers.

## Runtime verification

Build and tests are separate from the five manual readings. No runtime
selection-code change was needed: the accepted fixes are in the authored
Hindi data, regenerated exports/assets, and independent regression fixtures.

The production `LinkedAyahTranslation` reader is exercised with the bundled
font under **Robolectric 4.16.1, native graphics and Android API 35**. The
local run used **Java 21.0.13.1**, compiling the harness for Java 17; the
repository's separate CI job is configured to run on Java 17.
MotionEvent taps and holds exercise real reader hit handling. This is not a
physical-phone or emulator-user-session test.

| Para | Linked Hindi word/subword targets at each width |
| --- | ---: |
| 8 | 5,622 |
| 9 | 5,479 |
| 10 | 5,348 |
| Total | **16,449** |

The three complete traversal methods cover every Arabic body/opening word
and all linked Hindi targets at **360 and 510 px**. Hindi targets are exercised
in both collapsed paragraphs and expanded clauses. Arabic taps are checked
from a clear selection and from a different selected word. The independent
reverse-owner regressions additionally exercise tap and hold in both layouts.

Final hand-authored fixture inventory:

| Fixture | Cases |
| --- | ---: |
| Exact forward Hindi selection | 325 |
| Independent Hindi-to-Arabic owner | 275 |
| Base/context meaning and note | 315 |
| Reviewed neutral supplied fragments | 41 |

Two new native methods directly guard **29 primary-owner targets** and
**22 newly neutral fragments**. These overlap the expanded fixture cases;
they are not extra unique language findings. Expected semantic owners were
manually authored and reviewed, not generated from production link arrays.

Baseline negative controls reproduced both principal bug types: 7:115
`डालें` selected word 8 instead of word 10, and neutral `न` in 6:157
incorrectly triggered an Arabic callback. Both checks passed after the fix.
An intermediate neutral-test failure came from an ambiguous test anchor
matching `कि` inside `किया` at 7:167; the anchor was corrected to the actual
standalone fragment. It did not require a runtime or translation change.

The first complete CI validation exposed a legacy Para 10 test that required
every meaningful Hindi fragment to have a positive Arabic owner. That old
assumption rejected the five reviewed supplied fragments at 8:59, 8:69,
9:38, 9:43 and 9:74. The test now permits only the exact hand-authored
`(ref, authored clause start, text)` inventory and requires exact occurrence
counts, preserving rejection of extra, missing or duplicate neutral text.
Packed reader clauses are mapped to their unique containing authored clause,
including the intentional 9:38 split. The independent reviewer checked this
test correction. No content or fixture changes were made for this CI fix.

A subsequent CI check reached the earlier Para 6–7 evidence verifier. Its
whole-Surah-6 file pins still described edition 1.3.31, including the 55
Para-8 ayahs outside that earlier review. The new
[shared-Surah-6 identity receipt](shared-surah-006-identity.json) advances
only those three shared source/export/runtime file identities. All **259**
earlier reviewed ayahs, the other **11** frozen files, and every old raw
evidence record remain unchanged. Of the 55 shared ayahs, **21** match this
review's recorded changes and **34** retain their old identities. Each changed
source row must reverse through the exact recorded after-values to its pinned
baseline. Current row hashes at all three layers remain strictly checked.
The older coverage index is regenerated only to record this separate
follow-up; it receives no new Para 6–7 reading credit.
The independent reviewer tested temporary-copy mutations of a protected ayah,
an unchanged shared ayah, a changed shared ayah, an old evidence file and the
new receipt. All five were rejected; clean and restored copies passed. See
[the negative-control record](scope-negative-controls.json). All twelve
current Surah 6–9 source/export/runtime files still match their recorded
content hashes from the focused native verification.

Final validation results:

| Check | Result |
| --- | --- |
| Complete Easy Hindi build | PASS: 6,229 authored ayahs plus 7 existing Fatiha ayahs |
| Python Para 8–10 gate | **7/7 PASS**, 8.019 s |
| Complete Python validation suite, including those seven tests | **89/89 PASS**, 19.576 s |
| Focused native reader suite | **10/10 PASS**, 142.878 s; zero failures, errors or skips |
| Post-version rebuild content integrity | Tested Surah 6–9 asset/export bytes unchanged |
| Earlier Para 6–7 audit compatibility | PASS; 259 reviewed rows and all historical evidence preserved |

Final commands, method-level outcomes, input hashes and verification status
are recorded in [verification.json](verification.json). The final focused
selection contains ten native methods, including the three full traversals,
and the Python Para 8–10 gate contains seven tests. A complete repository-wide
native run is a separate CI gate; this report does not assert that all native
methods were run locally.

## Sources used for disputed word relationships

The archived Tanzil Arabic/Urdu and QuranEnc Hindi Al-Omari/English comparison
texts in this repository were used as reading references. Targeted morphology
checks used the Quranic Arabic Corpus, including:

- [6:124 word 16, where](https://corpus.quran.com/wordmorphology.jsp?location=(6:124:16))
- [6:143 word 16, preposition plus pronoun](https://corpus.quran.com/wordmorphology.jsp?location=(6:143:16))
- [6:145 word 4, the preposition fi](https://corpus.quran.com/wordmorphology.jsp?location=(6:145:4))
- [9:84 word 3, the preposition ala](https://corpus.quran.com/wordmorphology.jsp?location=(9:84:3))

The resulting Hindi primary/shared assignments are editorial judgments from
the complete Arabic/Hindi construction, not direct claims made by a
morphology page. The work remains an AI language/alignment review; it does
not assert human scholarly certification.
