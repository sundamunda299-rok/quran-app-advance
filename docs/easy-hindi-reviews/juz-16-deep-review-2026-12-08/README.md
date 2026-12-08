# Para 16: complete Arabic/Hindi word review

Reviewed on **8 December 2026**, continuing the published Para 15–16 work in
PR #110. Baseline: `df9bf2f7464056d071d3d8cd7e30392a1a50b47b`, including the
subsequent Para 15 review. The combined publication is Hindi edition **1.3.51**.

The initial local comparison commit `6763c2f1a45a624e42101b5e4173bf72e93674db`
was published as `16661d50661a72afd4249bdbfe73465029d7a275`; both have the exact
tree `942d4054234d2c8ea7e963b2543e8bf7e319eef6`. Local commit references in the
follow-up ledgers identify that same initial content, before the final carry-overs.

## Reading coverage

| Assignment | Ayahs | Arabic body words | Changed source rows | Changed full paragraphs | Wording changes | Punctuation/quote-only changes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Al-Kahf 18:75–110 | 36 | 451 | 28 | 19 | 16 | 3 |
| Maryam 19:1–98 | 98 | 961 | 58 | 15 | 15 | 0 |
| Taha 20:1–135 | 135 | 1,335 | 95 | 43 | 12 | 31 |
| **Para 16** | **269** | **2,747** | **181** | **77** | **43** | **34** |

The two opening Bismillah sequences add eight Arabic words. Canonical Arabic,
the pinned reference translations, and every shared Kahf source/export/runtime
row before 18:75 remain unchanged. Full-paragraph counts include quotation punctuation;
the separate wording column avoids presenting punctuation as a new translation.

Three AI readers read disjoint continuous assignments, inspecting every Arabic
word, Hindi paragraph, base/context meaning, owner span, clause and relevant
note. Each reread the actual corrected rows. Every changed row then received an
independent cross-reading: the coordinating reader and another assignment's
reader covered Kahf and Maryam; Maryam's reader covered all 95 changed Taha rows.
Their small additional findings were corrected and reread by the owners.

This is one complete Para 16 reading plus corrected-row rereads and independent
cross-readings. It is **not** a claim of two complete independent readings of all
269 ayahs. Scripts formatted records, compiled the authored data, checked
structure and authenticated identities; they did not perform semantic reading.

Detailed readings and the accepted source-row identities are recorded in
[Kahf](kahf-review.md), [Maryam](maryam-review.md) and [Taha](taha-review.md).
The individual case files retain the independently authored expectations before
they are concatenated into the native reader's fixture files.

## Substantive corrections

| Location | Correction and resulting behaviour |
| --- | --- |
| 18:76–78 | Separate the completed-action marker, verb and excuse; split the two formerly grouped words in 18:77; restore the demonstrative **यह** in 18:78. |
| 18:83, 18:94 | The two parts of **ज़ुलक़रनैन** have separate Arabic identities. The proposed payment's condition is rendered explicitly as **इस शर्त पर कि**. |
| 18:88, 18:95 | Explain easy commands naturally. **जिसमें** separates the relative reference from the preposition; the latter no longer highlights the provision of strength and authority. |
| 18:104, 18:110 | Separate **जिन / की** and distinguish the auxiliary **हो** from the lexical predicate **उम्मीद रखता**. |
| 19:7, 19:9, 20:134 | Repair malformed **इस पहले** contextual cards and preserve the genuine split preposition/relative relation. |
| 19:13, 19:14, 19:32 | Six inherited verb/subject spans route to their explicitly authored Arabic words in the preceding ayah. A local adjective no longer owns a previous ayah's verb. |
| 19:18, 19:26 | Remove an added imperative from a word's translation; explain the conditional appeal, the eye-cooling idiom and the contextual vow of silence. |
| 19:24, 19:59, 19:71 | Distinguish completed action from an invented earlier time, teach the future marker, and align the Jahannam note with the actual reading and prior referent. |
| 19:64, 19:82, 19:84 | Move explanatory speaker/referent material into notes; preserve the counting emphasis without teaching an implied object as the noun's literal meaning. |
| 19:90 | The near-occurrence marker owns **को है / को हैं** while the three action words retain their own precise selections. |
| 20:10, 20:23, 20:47–48 | Restore first-person and purpose meanings, assign **दोनों** to the dual noun, and keep narrowly justified shared first-person references. |
| 20:38–40 | Restore the repeated passive message, preserve its continuation, and separate the eye-cooling idiom's individual Arabic identities. |
| 20:69, 20:103–104 | Give **जो** to its relative particle; teach negative **إِن** separately from its combined restrictive meaning. **عَشْرًا** has literal base **दस**, with the understood days explained. |
| 20:96, 20:126, 20:128 | Make the runtime cards agree with the reviewed export; **इस / में** select their distinct Arabic words at either width. |

All **21 former two-word groups** in Para 16 are now separate Arabic singleton
links. Genuine shared grammatical meaning remains explicit where natural Hindi
uses one expression for multiple Arabic contributions. No unrelated neighbour
is included in the Arabic selection. Individual base meanings and explanatory
notes distinguish literal language from idiomatic Hindi.

## Follow-up comparison with concurrent PR 151

After the first reviewed tree was published, an independent Para 16 PR appeared
at `f702631177611597ce07e7cbb35ab86387baa2f9`. Each assignment owner compared
its source changes with this review. Concrete additional corrections were
accepted; alternative synonyms and retained broad groups were not substituted
for the already reviewed text.

The follow-up corrects 17 complete rows across the three assignments, with no
further full-paragraph changes. It restores attached pronouns and verb meanings,
separates the relative “उनकी” in 18:78, distinguishes the proper name “यह्या”
from the supplied copula, repairs two remaining “इस पहले” cards, adds narrowly
shared first-person/possessive/case-marker spans, and updates stale editorial
metadata. A final reread also corrected the missing plural pronoun in 19:58.
Every follow-up row was read completely by its owner and independently by the
coordinating reader. The detailed ledgers preserve the earlier state and record
the final accepted hashes. The other PR's branch was left unchanged.

## Integration with the accepted Para 13 publication

While final CI was running, main advanced to
`0fbb5720d13e34e6971e7b9830facc9f908377b1` through Para 13 PR 150. The merge
retains all nine accepted Para 13 source/export/runtime files and all nine
accepted Para 16 files byte for byte. Shared build metadata now records edition
1.3.51, Para 16 as the latest audit and the complete prior Para 13 audit.

Both sets of CI commands and native assertions are retained. The combined native
suite has exactly **165 methods**: the original 161 plus the four accepted Para
13 additions. Both Para 13 and Para 16 test Arabic selection from clear and
expanded starting states. The final combined CI must pass before merge.

## Reader and data gates

The complete traversal uses the production Android classes, bundled font,
Robolectric 4.16.1 native graphics, actual MotionEvent input and Android API 35.
Both framework and simulation API levels are asserted.

At **360 and 510 px**, it checks all 2,747 body and eight opening Arabic targets
from both a clear reader and a different selected word. Hindi coverage includes
**5,877 local body targets plus 24 opening targets = 5,901 per width/layout**,
in both collapsed and expanded layouts. Six continuation spans contain another
nine lexical targets, tested separately against their remote Arabic identities.
All 161 original native test methods remain enabled, alongside the four accepted
upstream Para 13 methods; the existing Para 15–16
methods now include the stronger traversal and independent expectations.

| Independent fixture | Cases |
| --- | ---: |
| Complete Arabic-to-Hindi literal selections | 273 |
| Hindi-to-Arabic primary owners | 256 |
| Visible base/context/note cards | 207 |
| Dependent clauses and explanatory notes | 60 |
| Cross-ayah lexical targets | 9 |

Each reverse target uses fresh tap and hold gestures at both widths and in both
layouts. Each continuation target likewise receives eight gestures and must
emit exactly its authored remote ID without selecting a local neighbour or
leaving a stale local highlight. The source selection is cleared before opening
the referenced word's Hindi detail sheet. The old 20:128 oracle is corrected to
require separate **इस / में** ownership, with both directions protected.

The strict new singleton gate was first run on the baseline package. It failed
at **18:77, Arabic words 15–16**, reproducing the original grouped selection.
That expected failing negative control is recorded in
[tests/baseline-negative.json](tests/baseline-negative.json).

The current [verifier](verify.py) authenticates all 269 accepted source-row
identities, all 2,747 runtime/export card triplets, canonical words, local Hindi
ownership, the six precisely documented continuation spans, and every authored
fixture. It separately protects the 74 neighbouring Kahf rows in all three
layers, earlier publications and original reference files. Gate tests
include mutation controls that reject changed reading identities, lost links, merged Arabic neighbours, lost
runtime meanings and wrong remote continuation owners.

`tools/para16_publication.py` advances only the exact known predecessor hash for
each changed path. It preserves previous reading receipts and lets their
existing checks authenticate this scoped successor. No historical test or
method is disabled to accommodate the publication.

## Execution and merge gate

The pre-integration local [focused receipt](tests/local-focused.json) records four passing
native methods with no failures, errors or skips. Its 235 authenticated inputs
were identical before and after execution. This includes the exhaustive Para
15–16 traversal and all 72 Para 16 continuation tap/hold gestures. The pre-integration local
[data-gate receipt](tests/local-data-gates.json) records 19 passing data,
historical-review, native-runner and core gate commands. The initially trimmed
local JRE lacked `ct.sym`; a checksum-verified complete Temurin 17 JDK resolved
that environment problem without changing the required compiler flag or checks.

The combined [integration-focused receipt](tests/integration-focused.json)
records nine passing native methods across three separate JVM batches, with
243 authenticated inputs unchanged during execution. It covers both complete
Para 13–14 and Para 15–16 traversals, all four upstream methods and the changed
legacy oracles. The combined [data-gate receipt](tests/integration-data-gates.json)
records the full local data/history/core sequence including the accepted Para 13
verifier and its adversarial integration controls.

The PR must pass both **reader-taps** and **verify** on the published revision.
These retain the complete native suite, Hindi and mapping regressions, prior
review evidence checks, offline Quran/Hadith verification, core checks, Android
debug APK, release APK, release AAB, and core/debug/release Lint.

The PR description links the final GitHub run and exact head/merge identities.
Local focused execution and the baseline negative control are distinct from
the complete CI gate. The API 35 execution is a Robolectric simulation; a booted
Android Emulator, physical handset and independent human scholarly review are
not claimed.
