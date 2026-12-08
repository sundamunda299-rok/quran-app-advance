# Para 16: Arabic/Hindi word, clause and reader review

Review date: 8 December 2026. Easy Hindi edition: **1.3.51**.
Publication baseline: `0fbb5720d13e34e6971e7b9830facc9f908377b1` (observed published main; tree matches the inspected Para 13 publication).
Semantic reading began on `df9bf2f7464056d071d3d8cd7e30392a1a50b47b`.

## Scope and actual reading

| Passage | Ayahs read | Changed source rows | Changed full Hindi paragraphs |
| --- | ---: | ---: | ---: |
| Al-Kahf 18:75–110 | 36 | 30 | 3 |
| Maryam 19:1–98 | 98 | 50 | 7 |
| Ta-Ha 20:1–135 | 135 | 99 | 16 |
| Total | **269** | **179** | **26** |

The reading covers all **2,747 canonical Arabic body words**, their effective
Hindi base/context cards and notes, the complete Hindi paragraphs, and their
authored selection spans. The two opening Bismillahs add eight Arabic words.
There are **205 changed effective word cards**: 174 base fields, 67 context
fields and 203 note fields changed; these sets overlap. The 26 paragraph changes
include punctuation and the boundaries of continuing speech. They are not a
claim that 26 complete translations were wrong.

Two readers divided the initial word-by-word reading: one read 18:75–110 and
19:1–98, and one read all of 20. The lead also read all 269 Arabic/main-Hindi
paragraphs and the changed word cards. Each of the 179 changed rows then received
an independent correction review by the other first reader. This is one complete
distributed word reading with independent review of corrections, not two complete
independent word readings. The per-ayah receipts contain actual observations and
hashes of the final source rows. No script generated semantic approval, and no
human scholarly signoff is claimed.

References were the archived Tanzil Arabic and Jalandhari, Saheeh and Omari
translations, with targeted primary grammar/translation checks recorded in the
reading receipts. Existing defensible contextual readings were distinguished
from literal word meanings instead of being treated as errors simply because
another translation is possible.

## Material corrections

| Location | Result |
| --- | --- |
| 18:77 | The wall's impending fall is explained as an idiom; the Hindi realization of the Arabic verb and subordinating particle has separate ownership. |
| 18:78 | The repeated “between” relation has deliberate shared ownership. The relative pronoun owns its own Hindi phrase, and the note uses the correct Arabic `مَا`. |
| 18:94 | “इस शर्त पर कि” distinguishes the preposition and subordinating particle. |
| 18:107 | `لَهُمْ` selects “उनके … के लिए”; `نُزُلًا` selects “स्वागत”. The adjacent case marker no longer attaches to the wrong Arabic word. |
| 19:17 | “उन” and “से” have distinct Arabic owners. The effective context card agrees between exported data and the app. |
| 19:18 | The supplied appeal to leave Maryam alone is explained in a note; it is no longer presented as the lexical meaning of `تَقِيًّا`. |
| 19:38, 53, 58, 90 | Pronouns, coordinated phrases and repeated Hindi expressions are linked to the words that supply their meaning. A noun card no longer absorbs an entire supplied clause. |
| 19:64, 82 | Supplied speaker/antecedent explanations are kept in notes instead of being attached to unrelated local Arabic words. |
| 19:71, 87, 93 | Negative and exception constructions retain their actual basic meanings alongside the natural Hindi restriction. |
| 20:15 | The near-action verb's basic meaning is distinguished from the established contextual interpretation; the alternative reading is explained. |
| 20:44 | The imperative's two addressees are explicit in its word meaning. |
| 20:69 | “जो” belongs to the relative component of `إِنَّمَا`, not the neighboring verb. |
| 20:103–104 | Negative `إِن` is identified as negative in its base card; the restrictive Hindi sentence remains natural. |
| 20:126, 128 | Context-card parity is restored; “इस” and “में” select the demonstrative and preposition separately. |
| 20:25–35, 105–107 | A continuing prayer/reply has one opening and one final closing quotation mark. No premature closing quote interrupts it. |

The full before/after inventory is in `kahf-maryam-changes.json` and
`taha-changes.json`; the tables above are examples, not the complete change list.

## Cross-ayah clauses

All six supplied Hindi spans that continue an actual preceding Arabic verb now
carry an explicit previous-ayah word identity. Their nine lexical tap targets
are checked individually.

| Displayed ayah | Hindi spans | Actual Arabic source |
| --- | --- | --- |
| 19:13 | “हमने उसे”, “दी” | `Q:19:12:W:5`, `وَآتَيْنَاهُ` |
| 19:14 | “वह”, “था” | `Q:19:13:W:5`, `وَكَانَ` |
| 19:32 | “उसने मुझे”, “बनाया है” | `Q:19:31:W:1`, `وَجَعَلَنِي` |

The visible clause note explains each continuation. The source and shipped
runtime are required to have exactly the reviewed remote owners, with no
unrecorded lexical fragment assigned to owner zero. There are **zero unlinked
Hindi lexical fragments**. A continuation is a link to its actual previous
Arabic word, not an invented local word.

Six continuing speeches are checked across source, export and runtime:
20:25–35, 36–44, 47–48, 105–107, 117–119 and 123–124. Eighteen independently
specified clause examples check rendered word boundaries and visible notes.

## Native reader coverage

The existing production reader harness uses **Robolectric 4.16.1, Android API
35, native graphics, the bundled Arabic font and real MotionEvents**. This is
Android runtime simulation; it is not an AVD boot or a physical-device session.
The assertions run at **360 px and 510 px**, including collapsed and expanded
Hindi layouts.

The exhaustive Para 16 traversal covers all 2,747 body words and eight opening
words. It checks taps starting with another selected word and requires each
word's meaning card. At each width/layout, Hindi coverage comprises **5,833 body
targets**, **24 opening targets**, and the **nine continued targets** described
above. The continuation test independently performs 72 gestures: nine targets ×
two widths × two layouts × tap/hold. It requires exactly the expected remote
navigation callback and rejects an incorrect local selection or highlight.

Four additional native methods exercise reviewed literal highlights, reverse
Hindi ownership, word meanings and opening identities. The suite retains every
previous test method: **169 methods in 47 bounded batches**. Existing literal
expectations for the corrected 20:128 mapping also distinguish “इस” from “में”.

The independent expectations are:

- 124 exact complete-highlight cases, including shared/discontinuous fragments;
- 127 reverse Hindi-to-Arabic ownership cases;
- 82 exact base/context/note cases;
- 18 clause-boundary/note cases;
- six continued spans covering nine lexical targets;
- six cross-ayah quotation ranges.

Exhaustive traversal checks every target against the shipped model. The separate
literal expectations supply linguistic assertions independent of that model.
Passing automated tests does not establish the correctness of every possible
interpretation; the reading records supply the semantic review.

## Concurrent Para 13 integration

This isolated integration candidate combines the accepted Para 13 publication
with Para 16. Its nine Para 13 source/export/runtime files remain byte-identical
to PR 150; its nine Para 16 content files remain byte-identical to the first
Para 16 head. The upstream Para 13 publication does not change Surahs 18, 19 or
20 relative to the original Para 16 reading baseline. Therefore all final row
hashes, reading ledgers, primary and independent correction receipts, and
before/after journals retain their original evidence and remain unchanged.

The Para 13 baseline archives, scope, readings and publication receipts also
remain unchanged. Exact named successor hashes allow its historical verifier
to recognize the later shared metadata, harness and Surah 18 publication. Its
live Arabic/Hindi semantic, word-card, span, clause, quotation and shared-owner
checks still read the current files. The separate Para 16 gate rejects any
change before 18:75 and checks all 269 accepted rows. The combined identity
snapshot covers 538 paths, including all retained Para 13 evidence.

The current suite is the exact 165-method upstream set plus four Para 16
methods. Calling the production runner's discovery and batching functions gives
169 methods in 47 batches at the default batch size of eight. The saved
`tests/integrated-final/native-plan.json` records this plan and explicitly does
not claim execution. Earlier 165-method logs are historical results for their
original inputs. New integration command receipts are stored separately under
`tests/integrated-final`; final native/build CI must run on the published
integration candidate.

## Preservation and repeatable verification

`baseline.json.gz` contains the exact previous versions of the 20 explicitly
changed publication inputs. `baseline-identity.json` pins that archive, the
previous method set and the broader preserved inputs. `verify.py` pins the raw
identity file itself, checks every row against the baseline, and rejects any
content edit outside Para 16. The source rows before 18:75, canonical Arabic,
other surahs, production Java, fonts and translation reference inputs remain
covered by preservation checks.

`tools/para16_publication.py` records exact before/after transitions so earlier
audit verifiers accept this successor publication while retaining their old
evidence. It does not grant an unrestricted filename exception. Para 11/12's
native-method checks retain the old 161-method set, the four Para 13 additions
and exactly the four Para 16 additions. The new gate also rejects stale reading hashes, self-review
claimed as independent, wrong span ownership, changed continuation targets and
broken speech boundaries. Its 20 control tests exercise these rejection paths.

Local command outputs and honest environment diagnostics are retained under
`tests/local-initial` and `tests/local-final`. The local container lacks the full
Java 17/Android toolchain; the initial host compilation failure is recorded as an
environment limitation, not an Android pass. Java syntax inspection is likewise
not a substitute for native execution.

The authoritative Android execution is the **Verify offline content** workflow
on the final PR commit. Its `reader-taps` job executes all 169 native methods and
uploads per-batch receipts, Surefire XML, logs and input hashes. Its `verify` job
rebuilds and checks all offline evidence with networking disabled, then runs
debug/release APK packaging, core/debug/release lint and release AAB packaging.
The PR must have both jobs passing on its final code before merge.

Useful direct checks:

```sh
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 tools/test_quran_gloss_mapping.py
python3 tools/check_offline_contract.py
python3 docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08/verify.py
python3 docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08/test_review_gate.py
python3 docs/easy-hindi-reviews/native-reader/test_run_all.py
```

The workflow also reruns the retained Para 1/2/3/6/7/11/12/13 audit gates and their
control suites, the complete content/core checks, Hadith data/runtime checks and
the full native reader suite. Source, readable export and compact app assets are
regenerated together; `scope.json` and `reading-ledger.json` bind the final
publication to the actual reading receipts.
