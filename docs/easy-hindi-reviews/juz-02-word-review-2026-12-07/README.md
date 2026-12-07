# Para 2: complete Arabic/Hindi word and reader review

Edition **1.3.45**, reviewed **7 December 2026**. The scope is **Al-Baqarah
2:142–252**, all **111 ayahs and 2,579 canonical Arabic words**. The integration
baseline is `97c2e38a67c15c27caac096a4e285f2a966d9a04`.

The first published Para 2 candidate was edition 1.3.43. The final integration
preserves main `380340729bd010ac000b136274833534c381ba79`, including the concurrent
Para 3 merge (PR #142) and the earlier Para 12 merge (PR #140). It retains all
seven of their added native methods. Every reviewed Para 2 row remains exact;
all other ayah rows match that incoming main. The
[independent incoming-row proof](upstream-para3-identity-review.json) and
[final three-layer integration receipt](final-upstream-integration.json) record
both parents and their exact preserved scopes. No additional semantic reading
credit is assigned to this mechanical integration.

## What was read

Every ayah was read sequentially against the original Arabic, including its
complete Hindi paragraph, every individual base meaning, contextual meaning,
teaching note, primary/shared Hindi owner, authored clause and effective generated
clause. Each range has a different first reader and independent second AI reader.
The readers also examined adjacent ayahs where a sentence or note crosses a
boundary. Revised rows were reread before final acceptance.

| Range | Ayahs | Arabic words | First reader | Independent reader |
| --- | ---: | ---: | --- | --- |
| 2:142–180 | 39 | 764 | `review_142_180` | `review_181_216` |
| 2:181–216 | 36 | 816 | `review_181_216` | `reader_build` |
| 2:217–252 | 36 | 999 | `root` | `review_142_180` |

The [111-row reading ledger](reading-ledger.json) binds every final source row to
both original reading receipts. It retains each receipt's own JSON serialization
and digest, so differently formatted identities are verified rather than silently
relabeled. The original proposal and independent receipts are retained alongside
the ledger. Unchanged rows carry their verified earlier reading identity; they
are not presented as newly reread revisions.

Scripts displayed data, applied explicitly authored edits, calculated identities
and checked structure. They did not perform the semantic reading. This record
describes two AI readings, not a human scholar certification. Local interpretation
notes preserve meaningful alternatives, such as the readings of قُرُوء in 2:228.

## Changes and examples

The final delta changes **89 authored ayahs**, **87 expanded export rows** and
**89 runtime rows**. Two source changes concern clause notes that are carried in
the runtime but not the expanded export. There are **254 changed word-card
triplets across 84 ayahs**: 183 base meanings, 103 contextual meanings and 238
teaching notes. These field counts overlap. The review changes **12 full Hindi
paragraphs** and **two summaries**.

Complete before/after values are in [word-card changes](word-card-changes.json)
and [paragraph changes](paragraph-changes.json). The original reading proposals
also record all link and clause edits.

| Ayah | Correction and resulting behavior |
| --- | --- |
| 2:143 | Following the messenger is expressed as obeying his words; the heel-turning idiom retains individual meanings and separate preposition ownership. |
| 2:147 | “हरगिज़” follows the verb's emphatic suffix; “मत” selects the prohibition particle. |
| 2:158, 168, 174 | “अल्लाह की”, “शैतान के” and “क़यामत के” belong to their possessors; the neighboring noun keeps its own selection. |
| 2:177, 180 | Shared “पर” and “के लिए” record all relevant nouns while the Hindi tap selects the Arabic word carrying the explicit preposition. |
| 2:186–188 | “उसकी” selects the caller, the circumstantial “जब तुम” keeps its proper owner, and both prohibited actions retain the governing negative particle. Clothing and dawn-thread imagery have contextual notes. |
| 2:196 | “जिसके”, the repeated subject “वह” and “के पास” select their actual relative, subject and presence word; the Hajj context is explained locally. |
| 2:204–205, 215 | Relative possession, the shared object marker “को” and the beneficiaries' “के लिए हो” retain explicit primary and shared owners. |
| 2:213 | The full Hindi sentence clearly expresses differing opinions; individual اختلاف cards distinguish the verb from the surrounding relational words. |
| 2:219–222 | الْعَفْو here means what is beyond need, not forgiveness; 2:219 continues into 2:220. The marriage verbs are distinguished, and the two purification stages in 2:222 are clarified. |
| 2:225, 228–232 | The missing object “तुम्हें” is restored; intention, waiting-period language, shared “पर”, and the separate words for another husband have precise meanings and links. |
| 2:235–237 | Concealing an intention is separated from “मन”; both negative markers retain their correct Arabic source, and the half-dower sentence reads naturally. |
| 2:245–250 | The loan metaphor, being separated from one's children, increase in knowledge, the carried chest, crossing the river, and the prayer for patience have clarified individual cards and clause context. |
| 2:251–252 | “में से” belongs to بَعْضَهُم rather than the neighboring people noun; the final emphatic statement retains both relevant emphatic owners and the next-para continuation note. |

The canonical Arabic and reference translations are unchanged. The verifier
checks all out-of-scope Baqarah rows independently in source, export and runtime,
and pins 337 other Hindi files plus 17 Arabic/reference files.

## Clause logic and precise links

The generator previously treated punctuation alone as enough to split certain
authored units. The reviewed boolean `keepTogether` now preserves four specific
continuous clauses: **2:200 words 11–18**, **2:201 words 1–14**, **2:235 words
14–26**, and **2:250 words 1–15**. These preserve a vocative with its request or
a prohibition with its dependent exception. The validator rejects non-boolean
values. Unmarked clauses retain their previous behavior, and generated content
outside Para 2 matches the integrated main commit `38034072` exactly. This
includes the incoming Para 3 tail at 2:253–286, the three Surah 3 files and all
six Para 12 files. The other 328 preserved Hindi files also match the original
`97c2e38a` review baseline.

The final para contains **373 runtime clauses** and **5,557 linked Hindi lexical
targets per width/layout**. It has **zero unlinked Hindi lexical fragments**;
punctuation may remain neutral. Shared grammatical parts are explicitly modeled
with a primary owner for the Hindi tap and additional relevant Arabic owners.
This avoids attaching an unrelated neighboring word while preserving genuine
shared meaning.

The independent expectations comprise **110 complete forward selection cases**,
**95 exact Hindi-to-Arabic cases** and **40 base/context/note cases**. Anchors and
fragments must each be unique. The test for “से” in “सेना से लड़ने की”, for
example, uses lexical boundaries so it cannot accidentally test the syllable
inside “सेना”. `verify.py` checks the authored and shipped links against those
expectations; it does not derive expected answers from the output being tested.

## Android and content verification

The native harness uses production Android reader classes, actual packaged
assets, `MotionEvent` taps, API 35 and Robolectric native text/graphics. It tests
**360 px and 510 px**, both continuous Hindi paragraphs and expanded clauses.
Every Arabic word is selected from a cleared state and after a different word
has already expanded the reader. Every Hindi lexical target is traversed in both
layouts. Independent reverse cases also exercise long presses and require fresh
selection callbacks. Individual meanings and notes must remain visible.

All 145 baseline methods, two concurrent Para 12 methods and five incoming Para 3
methods remain enabled; the three new Para 2 fixture methods bring the final
combined suite to **155 methods**. The bounded runner rejects
missing, duplicate, skipped, failed or recovered flaky methods and any input
drift. API 35 simulation here is Robolectric, not an AVD or a physical device.

The completed [initial local content record](tests/content/results.json) contains
**11 passing commands**: the full Hindi validator, **91 Hindi regression tests**,
the new review verifier, retained Para 6/7 gates including **26 mutation tests**,
the offline contract, core/API 35 compilation and Hadith preparation/build/runtime
checks. Core verification reports **163 core checks**, all 6,236 Quran
coordinates and all 31,180 reference translations/footnotes. Hadith verification
covers 65,751 records in ten collections. Its pinned inputs did not change during
execution. The independent review-gate harness passes **11 controls**, including
**nine deliberately corrupted inputs rejected**.

The [Para 12 integration content record](tests/content-union/results.json) repeats all
**11 commands successfully** after integrating Para 12, with all 26 frozen inputs
and three Hadith identities unchanged. The
[corresponding local Android record](tests/android-final/results.json) passes all four phases:
debug APK, release APK, core/app lint and release AAB. Lint reports **zero errors**;
core has zero warnings and each app variant has 45 existing warnings. Every
warning's source/config file is unchanged from the original baseline. The
[package asset check](tests/android-final/asset-and-lint-verification.json)
verifies 122 exact frozen assets in each of the three APK/AAB outputs, including
all reviewed Hindi data, content databases, manifests and the Arabic font.

The completed **150-method pre-Para-3 full native run** passed with zero failures,
errors or skips, exact method coverage and unchanged inputs. Its complete
[execution receipts](tests/native-pre-para3-complete/results.json) are retained
as that version's evidence, including the full Para 2 every-word sweep. The final
155-method suite also retains the newly merged Para 3 checks. The
[final combined content record](tests/final-main-content/results.json) passes all
**12 commands** with **450 frozen inputs unchanged**. The
[final focused native record](tests/final-main-native/results.json) passes all
**17 selected methods**, with zero failures/errors/skips, exact coverage and
unchanged inputs. It includes both complete Para 2/3 sweeps at both widths,
all eight newly added Para 2/3 methods and the retained regression cases.
The original nine archive tests and eleven composition tests pass, as do the
eleven portable verifier controls. The
[independent composition review](tests/final-main-identity/independent-composition-review.json)
confirms the exact real-Git reconstruction chain and unchanged old live assertions.
Final Android phases run again on this composition; the pull request's complete
155-method native and offline packaging jobs are required on its exact head.

The full native run and Android gates use the final combined code while the pull request
workflow runs independently on its exact commit. Android gates include
debug/release packaging, the release bundle and lint. Completed native batch XML,
logs, aggregate results and input hashes are published in the workflow's
`native-reader-verification` artifact; final CI status belongs to the actual pull
request commit, not the earlier baseline logs. Committed [tests](tests/) retain
completed content, baseline and diagnostic execution records. Local namespace creation is unavailable
in this host; actual network-isolated content verification is provided by that
GitHub workflow rather than claimed for the local process.

Retained native expectations were reconciled with the reviewed content, without
removing a method: 2:213's clearer disagreement phrase, 2:234's noun versus verb
pronoun, 2:237's noncontiguous half-dower predicate, 2:222's separate words 18/19
and the 5,557 Hindi target count. The 2:222 split leaves **143 current Para 1–2
phrase groups**; the original 144-group historical receipt remains intact.
All **41 retained hardcoded Para 2 literal masks** were checked statically
against final data before the complete run. The initial stale-count failure
and a deliberately interrupted preflight are retained as diagnostic records,
not counted as passing complete suites.

### Retaining the earlier Para 1–2 audit

The earlier reading receipts are unchanged. The original pinned, exact three-layer
[reverse archive](retained-para2-identity.json.gz) authenticates every current
changed row and reconstructs the old whole-file bytes **in memory only** for
historical identity/count assertions. The archive accepts only the 89 authored,
87 export and 89 runtime changes within 2:142–252, and its original bytes remain
unchanged after the concurrent integrations. A separately pinned Para 3 reverse
delta first authenticates the 24 incoming changed rows in each layer at
2:253–286 and reconstructs the exact prior Para 2-reviewed whole-file bytes.
The original Para 2 archive then reconstructs its earlier baseline in memory.
Original full-file hashes authenticate every step and all untouched bytes.
Mutation tests exercise both the original archive and the composed live layers.
The earlier semantic regression checks still
run against the live reviewed data; the new verifier protects the new meanings,
links, clauses and reading identities.

## Reproduce the static review gate

```sh
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-01-02-final-audit-2026-12-06/verify.py
python3 docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/verify.py
python3 docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/test_retained_identity.py
python3 docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/test_upstream_para3_identity.py
python3 docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/test_review_gate.py
```

See the [native harness instructions](../native-reader/README.md) and
[verification workflow](../../../.github/workflows/verify-offline-content.yml)
for the pinned API 35, full reader and packaging commands.

## References used in the readings

The receipts identify the exact local files and focused external comparisons.
The full Arabic source is Tanzil Uthmani; archived Saheeh English was compared
throughout. Hindi Omari and Urdu translations were consulted for particular
contexts. Focused checks included:

- [2:143 Arabic word analysis](https://corpus.quran.com/wordbyword.jsp?chapter=2&verse=143).
- [2:187 circumstantial وَأَنتُمْ](https://corpus.quran.com/wordmorphology.jsp?location=%282%3A187%3A50%29).
- [2:188 coordinated prohibition](https://corpus.quran.com/treebank.jsp?chapter=2&token=8&verse=188).
- [2:217 comparison of translations](https://corpus.quran.com/translation.jsp?chapter=2&verse=217).
- [2:222 Arabic word analysis](https://corpus.quran.com/wordbyword.jsp?chapter=2&verse=222).
- [2:228 archived Hindi reference counterpart](https://quranenc.com/en/browse/hindi_omari/2/228).

These references informed the authored Hindi corrections. Their texts were not
changed or substituted for the app's attributed reference editions.
