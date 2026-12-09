# Para 15: complete Arabic–Hindi rereading and precise word taps

Review date: **9 December 2026**. Reading and accepted-main baseline: `82cef20175e6ab9be1cbeeb500fb9602541c9904`. Easy-Hindi edition: **1.3.83**.

The scope is exactly **Al-Isra 17:1–111 and Al-Kahf 18:1–74**: 185 ayahs, 2,684 Arabic body words, eight opening words, 284 authored clauses and 402 runtime clauses. The remainder of Al-Kahf, beginning at 18:75, belongs to Para 16 and is preserved. Canonical Arabic, imported reference translations and production reader algorithms are unchanged.

## What was read

The two semantic reviewers each read every Arabic word, complete Hindi paragraph, summary, clause, base/context card, note and Hindi owner in their assigned range. They compared the existing text with archived reference translations and investigated individual grammatical questions using the Quranic Arabic Corpus. Both then reread their entire assigned range after the repairs, including every changed row. Their before/after ledgers contain a specific decision for every ayah.

Root independently read all 185 Arabic word sequences, base/context meanings, complete Hindi paragraphs, summaries, clauses and Hindi primary/shared owners, then reread all 58 changed rows and their changed notes. Unchanged generic boilerplate notes were covered by the semantic reviewers; this is not a claim that root independently reread every unchanged boilerplate note. The interaction reviewer separately traced all word mappings and all retained phrase groups.

The readings did not identify a definite large mistranslation requiring replacement of a whole ayah. Most defects were in isolated word cards, ownership of small Hindi fragments, or the way an explanatory continuation was attached. Existing defensible interpretations were retained. These are AI reviews, not human scholar certification.

## Changes and their actual scope

| Change measure | Count |
| --- | ---: |
| Changed authored ayahs | 58 |
| Changed expanded-export ayahs | 52 |
| Changed Android runtime ayahs | 55 |
| Changed complete Hindi paragraphs | 1 |
| Changed effective runtime word cards | 76 |
| Cards with a changed base meaning | 47 |
| Cards with a changed context meaning | 36 |
| Cards with a changed teaching note | 66 |

The card categories overlap. These are measured runtime differences, including five cards whose expanded export was already correct while the compact runtime gloss was stale. Source-only editorial changes explain some of the different row counts. All 184 other complete Hindi paragraphs are unchanged.

### The one paragraph refinement

In **17:5**, the sentence `वे घरों को छानते हुए बस्ती में फैल गए।` becomes **`वे घरों के बीच घुसकर छानबीन करने लगे।`** The action, intervening location and houses now have clear individual Hindi counterparts. The surrounding sentences are preserved. The wording was compared with the Arabic and the [Corpus translation comparison for 17:5](https://corpus.quran.com/translation.jsp?chapter=17&verse=5).

### Representative word and tap repairs

| Ayah | Reviewed correction |
| --- | --- |
| 17:1 | The possessive in `حَوْلَهُ` includes the referenced mosque and its Hindi case marker. The relative-pronoun card selects its own `उस मस्जिद` slice. |
| 17:3 | `औलाद` and `उन लोगों की` have separate owners. The descendants noun no longer acquires the entire relative phrase. |
| 17:6, 17:9, 17:19 | Isolated cards now express returning, guiding and making an effort, without borrowing a neighboring noun or retaining an incomplete verb fragment. |
| 17:29 | `पूरा का पूरा` belongs to totality; `खोल दो` is shared by the opening verb and its cognate verbal noun. |
| 17:66 | `रोज़ी` belongs to the contextual bounty, while the seeking verb retains `ताकि तुम तलाश करो`. Its lexical bounty card stays `उसकी मेहरबानी`. |
| 17:76 | The emphatic opening is distinguished from a conditional or negative particle, and the expulsion verb retains its object `तुम्हें`. |
| 17:80 | Entering/leaving nouns and the two truthfulness nouns are separate cards. The entering/leaving Hindi actions are shared with their respective verbs; the two object suffixes are retained. |
| 17:85, 18:56 | Restriction expressed by a negative and an exception is shared correctly. The standalone negative card remains negative even where natural Hindi expresses the whole construction with `ही` or `सिर्फ़`. |
| 18:2 | `आने वाली` expresses origin with the preposition; `सख़्त` remains with severity. |
| 18:22 | The lexical card for `مِرَاءً` reads `बहस`; the contextual restriction on the discussion is retained. |
| 18:68, 18:70, 18:74 | The isolated cards distinguish understanding from the preceding negation, initiating a mention from a contextual explanation, and taking a life from neighboring descriptors. |

The repeated **min/dun** exclusion constructions were also reviewed individually. `मेरे` or `उसके` remains with the Arabic word carrying the pronoun; `सिवा` is shared by the two words that express exclusion. Shared Hindi case markers for coordinated nouns were made explicit without expanding the primary reverse selection to unrelated neighbors. All nine remaining multiword groups were read and retained as justified expressions; the two unnecessarily broad groups in 17:80 were split.

### Continuations and supplied context

Eight Hindi fragments now use explicit cross-ayah continuation metadata. They occur in 17:10, 17:51, 18:2, 18:4 and 18:24; 17:51 was already correctly linked and remains unchanged. Examples include the repeated revelation verb/book in 18:2 and 18:4, and `यह कहने के` continuing the speaking instruction in 18:23.

Exactly three meaningful fragments remain neutral because their predicate is supplied by context at that location:

| Ayah | Exact supplied fragment |
| --- | --- |
| 17:7 | `हमने उन्हें भेजा` |
| 17:87 | `इस पैगाम का बना रहना` |
| 18:48 | `उनसे कहा जाएगा, “` |

Each has a specific explanatory note. They no longer falsely select a nearby Arabic word. Their native tests check taps and holds with no selection, either neighboring selection, and pinned states; the prior selection and pin state must remain stable. The allowlist is exact by ayah, clause bounds, text and explanatory note. It is not a general exemption for unlinked Hindi words.

## Structural and semantic checks

All **2,684 base/context/note triplets** match between Android's effective compact data and the expanded export. The audit checks the canonical Arabic word order, complete Hindi reconstruction, every clause boundary, every forward owner, every primary reverse owner, shared aliases, continuation targets and word-card coverage. Final data contains nine retained phrase groups, 55 shared Hindi segments, three reviewed neutral lexical fragments and eight continuation segments.

The independent literal fixtures supplement this structural traversal. Expected Hindi character slices and reverse Arabic identities were specified from the reading rather than copied from the live selection result. The final **235 cases** comprise 84 forward slices, 64 reverse owners, 76 cards, eight continuations and three neutral fragments. The historical baseline fails **148** of these expectations: 43 forward, 19 reverse, 76 card, seven continuation and three neutral cases. All final cases pass on the repaired data.

A preliminary frozen set of 23 expectations is also retained as stage-specific evidence: 12 failed and 11 matched the baseline. Some preliminary expectations were refined during the subsequent full reading; the final 235-case fixtures are authoritative. Baseline native traversal passed against the old declared mappings, illustrating why mechanically consistent data still needs independent semantic expectations.

The complete offline Hindi validator passes for all 6,229 authored ayahs, and all 111 existing validator tests pass. The new scoped verifier also protects all other surahs and every 18:75–110 row against the accepted baseline.

## Native execution

The final consolidated run passed **eight methods with zero failures, errors or skips**, in **85.958 test seconds**. It includes all six new methods and both retained Para 15–16 methods on the same final snapshot. All **160 distinct recorded inputs** match the tested snapshot: 49 before/after inputs plus 115 assets extracted from the actual native test APK, with four overlapping paths. The final Java and all 76 card fixtures are covered by these receipts.

Native results are recorded in the accompanying receipt and JUnit report. They use the production reader classes, real `MotionEvent` dispatch, Robolectric and Android API 35 at widths **360 and 510 pixels**. The focused traversal covers all Para 15 Arabic targets from clear and already-selected states, and Hindi targets in collapsed and expanded layouts with short taps and long presses. Independent fixtures test forward slices, exact reverse owners, visible cards, cross-ayah continuation navigation and the three supplied-context fragments.

| Focused interaction coverage | Count |
| --- | ---: |
| Arabic targets per width and selection state | 2,692 |
| Arabic taps across both widths and states | 10,768 |
| Linked Hindi body targets per width and layout | 5,716 |
| Opening Hindi targets per width and layout | 24 |
| Hindi taps/holds across widths and layouts | 45,920 |
| Independent forward character-set checks | 168 |
| Independent reverse taps/holds | 808 |
| Visible card taps | 152 |
| Continuation interaction checks | 136 |
| Neutral-fragment interaction checks | 220 |

The 17 lexical runs in continuation fragments and 11 in neutral fragments are excluded from the 5,740 ordinary linked-Hindi targets; their separate fixtures cover them. Nine retained phrase groups include 18 individual member cards. The two retained Para 15–16 native methods run alongside the six new Para 15 methods. All 266 accepted test bodies remain unchanged, bringing the suite inventory to 272 methods.

Independent verification caught a test-hint false positive during preparation: the short note hint `नकार` also occurred inside the unrelated clause word `इनकार`. The final Para 15 card checks require the hint in the selected word's own note, require that complete word note to be visible, and use the distinctive restriction explanation for 18:56. The data was already correct; the native assertion is now stricter.

This is native simulation, not a physical-device or AVD test. Final full-suite and Android packaging results belong to the actual PR checks; a local focused run does not substitute for them.

## Preserving accepted main

The publication wrapper preserves accepted main's data and evidence outside the exact Para 15 successor paths. It replays the accepted Para 17 integration and its existing historical routes from an authenticated baseline checkout, without rewriting those accepted gates. Existing native tests and CI jobs remain enabled. The builder change adds this review's metadata and increments the edition; its compilation algorithm is preserved.

All **eight new semantic mutation controls** and **16 publication/replay controls** pass. The unchanged accepted Para 17 publication guard and its **seven tests** pass on the authenticated predecessor, as do the forwarded Para 18 suites with **18 integration tests and 36 verification tests**. These local replay results preserve the existing safeguards; the full historical CI matrix remains enabled separately.

The local publication record and final PR show the exact accepted baseline and successors. If concurrent work changes main before merge, the reviewed data must be combined with that work and the preservation checks repeated against the newly accepted baseline.

## Evidence and reproduction

The every-ayah reading records are `surah-17-first-review.json`, `surah-18-first-review.json` and their `postfix-review` companions. `root-reading-review.json` records root's actual coverage and limitations. `source-changes.json` contains all 58 complete before/after source rows and reasons; `effective-card-deltas.json` records the actual 76 runtime card changes. The five `*-cases.json` fixtures are independently specified interaction expectations.

Run the source build and established validation from the repository root:

```bash
python3 tools/build_easy_hindi.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09/verify.py
python3 docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09/test_review.py
python3 docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09/integration.py --current-only
python3 docs/easy-hindi-reviews/juz-15-deep-review-2026-12-09/test_integration.py
```

The integration script's help documents authenticated predecessor replay. The workflow prepares the pinned snapshots and runs the complete retained offline, native and packaging checks.
