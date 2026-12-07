# Juz 6: complete Arabic–Hindi, word lesson and reader-tap audit

Review date: **2026-12-07**. Starting commit: `3a61b4c8d802d2fc51a593775993b29095ec9da1`.

## Current integration with concurrent Para 11 corrections

The first combined Para 5/6 head, `9c0ba8623facd91e86d55de7da28c9e1a302e7d7`, passed **all 141 native reader methods**, **21 runner regressions**, and both jobs in [CI run 575](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47821482455). Its 45 batch receipts and 204 stable input hashes were independently checked. The [reader CI receipt](para5-integration-ci-reader.json) and [data/build/lint CI receipt](para5-integration-ci-verify.json) retain those completed results. Every Hindi asset, fixture, Java source, Arabic input and font matched the published files; the two generated core database/manifest differences are explicitly explained in the reader receipt.

As that run completed, main incorporated **Para 11 PR #139** at `1fd54220d61528a19deeebfad944b6c0b635468e`. The final combined Hindi edition is **1.3.41**. It preserves the reviewed Para 5/6 rows from `9c0ba862` and the **151 Para 11 rows** from that new main parent. No meaning data is edited during integration. [Exact Para 11 integration identities](integration-with-para11.json) record the parents, unchanged scopes and zero new semantic-reading credit.

The complete reader union now contains **142 methods**, including the upstream Para 11 method with 22 literal expectations and its expanded-layout traversal. [Focused integration results](para11-integration-native-results.json), [frozen inputs](para11-integration-native-inputs.json), and [integration verification](para11-integration-verification.json) describe this integration separately. All earlier reading ledgers, archives and JSON receipts remain unchanged. The current PR must pass the complete 142-method suite and all build/lint gates before merge.

## Earlier concurrent Para 5 integration

The original Para 6 correction is commit `89c3c37968587c840383074ba8855caf760ceb48`, edition **1.3.39**. Its complete 136-method local suite and both GitHub jobs in [run 571](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47815113694) passed. During that CI run, main incorporated the separate Para 5 review in PR #138 at `96595dfcb665fab9d18bb8374dc948064da12308`.

The first combined edition was **1.3.40**. All **124 Para 5 rows** matched that upstream parent, all **110 Para 6 rows** matched the reviewed Para 6 parent, and every other content row was retained. No meaning data was edited during that merge. [Exact integration identities](integration-with-para5.json) document those parents and zero new semantic-reading credit.

That reader union contained **141 test methods**. Original 136-method receipts remain byte-identical and describe the original Para 6 run. [Combined focused results](integration-native-results.json), [combined input hashes](integration-native-inputs.json), and [integration verification](integration-verification.json) record the first merge separately. The complete 141-method CI and all packaging/lint gates subsequently passed in run 575, as recorded above.


## Scope and result

The app's checked-in Tanzil Juz table starts Juz 6 at **4:148** and Juz 7 at **5:82**. This review therefore covers **An-Nisa 4:148–176 and Al-Maida 5:1–81: 110 ayahs, 2,503 canonical body words, and the four separate opening Bismillah words before 5:1**.

All ayahs and words were read in three contiguous assignments. The reviewers read the Arabic, full Hindi, each authored span, individual word cards and notes. Extraction scripts displayed selected-ayah batches; they did not translate, infer ownership or replace semantic reading. Changed rows were reread and independently examined. No claim is made that a hash comparison is a semantic review.

| Assigned reading | Ayahs | Arabic body words | Detailed record |
| --- | ---: | ---: | --- |
| 4:148–176 | 29 | 566 | [An-Nisa review](review-nisa.md) |
| 5:1–40 | 40 | 985 | [Al-Maida first section](review-maida-1-40.md) |
| 5:41–81 | 41 | 952 | [Al-Maida second section](review-maida-41-81.md) |
| Total | **110** | **2,503** | [Independent review and dispositions](independent-review.md) |

The Para 6 correction changes **81 editable ayah records**, including **30 main Hindi paragraphs**, **one summary**, and **270 expanded word records' base/context meanings or notes**. These counts describe changed records, not 270 distinct theological errors. **27 unlinked lexical Hindi spans become zero**. All **147 members of retained genuine phrase groups** have an individual base meaning, contextual meaning and explanatory note. [Exact coordinates and counts](content-statistics.json).

Original Tanzil Arabic, archived publisher translations and imported source glosses are unchanged. At the original Para 6 commit, source and generated verse objects outside the requested Juz range were equal to the starting commit. That authored correction advanced the edition to **1.3.39**; the subsequent **1.3.40** and **1.3.41** integrations described above retain the separately reviewed upstream Para 5 and Para 11 rows.

## Important repairs

| Passage | Problem found | Result |
| --- | --- | --- |
| **4:148** | The explanatory preposition `مِنَ` was taught as the standalone Hindi object marker **को**. An added **और** between attributes was unlinked. | Natural **बुरी बातें** uses the genuine `مِنَ الْقَوْلِ` phrase, with separate lessons for the preposition and noun. A comma preserves the attribute list without an invented unowned conjunction. |
| **4:150–152** | An unlinked reported-speech **कि**, overly broad pronoun/emphasis grouping, and a missing recipient contribution in the lesson for `يُؤْتِيهِمْ`. | Direct quotation punctuation, separate **ये लोग / ही**, and shared **लोगों को** for the attached recipient pronoun. Common case endings are owned by all the nouns they actually govern. |
| **4:155–161** | An entire supplied first-person result was unlinked and had no separate Arabic verb in 4:155; causal continuation was insufficiently explained. | The explanatory result moves to the note. The source's causal ellipsis stays visible, with the continuation through 4:156–157 and the alternative connection to 4:160 explained. The negative/exception assertion is split into accurate targets. |
| **4:159, 4:162–164** | Broad phrase groups swallowed book/people/prepositions or knowledge/firmness; some word lessons included the neighboring day-name or direction. | Separate **किताब / वालों / में से**, **ज्ञान / में / पक्के हैं**, precise day lessons, and both repeated **की ओर** spans linked to the actual preposition. The adopted death-pronoun interpretation in 4:159 is disclosed alongside the other established reading. |
| **4:166, 4:171** | Awkward **गवाह के लिए**, supplied unowned **ख़ुदा / यही / सब**, and an unnecessarily split deity/adjective assertion. | **गवाह के तौर पर**; quoted actual **तीन** with its explanatory note; one complete **अल्लाह एक ही ख़ुदा है** assertion. |
| **5:5** | The repeated **तुम्हारे लिए हलाल हैं** was unlinked because its true predicate lay across an authored clause boundary. Partner wording was awkward. | The clause model retains the real relation to `أُحِلَّ` and `لَكُم`, including both displayed occurrences. Chastity/partner wording and individual lessons are clarified. |
| **5:13, 5:17–19, 5:31** | Ambiguous actor/possessor grammar, unlinked resumptive or reporting text, and **बदक़िस्मती** obscuring the lament. | **उनके अपने वादे को तोड़ने**, direct dominion constructions, explicit reporting links, and **हाय मेरी बर्बादी**. |
| **5:41–54, 5:60, 5:62, 5:80** | Unsupported list conjunctions or reporting **कि**, overbroad word meanings, and Hindi agreement in 5:52. | Natural punctuation/direct constructions, corrected action/auxiliary boundaries, and **जो उन्होंने … छिपाई थीं**. |
| **5:46, 5:48** | Individual cards could display literal hands in the contextual meaning of the prior-scripture idiom. | Literal bases remain accurate; contextual fields and notes explicitly identify the idiomatic meaning of previously existing scripture. |
| **5:68, 5:70–79** | Broad preposition/noun and name/descendant groups; six assertion words compressed into two targets at 5:73; badness wrongly attached to the action verb at 5:79. | Precise separate targets, distinct repeated **ख़ुदा** occurrences, correct literal **तीसरा** lesson, and badness retained with its actual noun. |

Genuine shared phrases are retained where Hindi has one word or an inseparable grammatical construction for multiple Arabic words. A number such as twelve and a negative/exception construction should not acquire invented independent surface translations merely to satisfy a one-to-one count. Their individual lessons now explain each member accurately. Hindi reverse selection has one explicit primary owner; Arabic selection also honors the explicitly declared shared contributors.

## Clause and idiom decisions

- **4:150–151** and **4:168–169** retain their sentence completion across ayah boundaries.
- **4:155–157** preserves the original causal ellipsis. The supplied result belongs to an explanatory note, not to a falsely linked first-person source verb. QuranEnc's archived comparison editions explicitly supply a result, and the English edition records the alternative connection to 4:160.
- **4:160–161**, **5:33–34**, and **5:78–79** retain their cause/exception/continuation relationships and have relevant notes checked.
- **5:5** keeps a source clause wide enough for its genuinely repeated permission predicate. Safe refinement cannot cut through that source relationship.
- Temporal phrases, infinitives, relative-plus-verb nouns, the negative/exception construction, and **بَيْنَ يَدَيْهِ** have independent member lessons. A positive verb is not incorrectly taught as intrinsically negative when the negation arises from the surrounding purpose or exception.

## Reader verification design

The production reader is exercised with **Robolectric native text/graphics on Android API 35**, the bundled Arabic font and real `MotionEvent` taps. This is Android API simulation; it is not a physical-device test or a booted emulator.

The complete Juz 6 traversal now fails on any unlinked lexical Hindi word. It checks all **2,507 Arabic targets** and **5,455 Hindi targets per width/layout** at **360 px and 510 px**. Hindi taps run in both collapsed and expanded layouts. Arabic taps are also repeated with the clause already expanded. Every visible Hindi highlight, reverse primary owner, word lesson and legitimate shared contributor is checked. The expected Hindi count includes **5,443 body targets and 12 opening Bismillah Hindi targets**.

Separate, manually authored expectations provide semantic oracles beyond data/render consistency:

- [Literal selections](literal-cases.json): **100 cases**.
- [Reverse targets](reverse-cases.json): **75 cases**, both widths and both layouts.
- [Individual base/context lessons](base-cases.json): **42 cases**.
- [Contextual notes](note-cases.json): **12 cases**.
- The short **को** tap/hold boundary regression now uses **4:149 word 8**, whose actual Hindi rendering contains that target, after the inaccurate historical 4:148 mapping was removed.

Eight historical Juz 6 neutral-word expectations retain their former wording as evidence, and now assert that the reviewed replacement is present and the old wording absent. Historical fixture counts were preserved. An additional [independent test-design review](independent-test-review.md) examined the actual helper logic and fixture migrations. The new full traversal independently ensures that replacements do not leave any lexical text unlinked. Changed literal and word-card expectations were reviewed against Arabic, rather than silently skipped.

### Validation evidence

The original Para 6 local execution receipts, input hashes, test counts and GitHub gate names are retained in [verification.json](verification.json). They describe commit `89c3c379`, before the concurrent Para 5 integration. The pull request checks provide the commit-specific CI results. The [native method results](reader-test-results.json) and [frozen native inputs](reader-test-inputs.json) record actual simulation execution separately from the manual content-review ledgers.

The first strict baseline run failed at the unlinked **और** in 4:148, while the existing short-word gesture test passed. During integration, the builder rejected one newly added heavy Hindi word in a note; it was changed to ordinary **और**. Focused tests also caught a still-incomplete 4:159 popup context after the new shared selection; its actual runtime source gloss was corrected to **और … हर एक**. In 5:35, the explicit subject suffix in `لَعَلَّكُمْ` is the deterministic primary reverse owner of **तुम**, and the plural verb retains its genuine shared contribution. Two substring-ambiguous test anchors and obsolete pre-correction expectations were repaired without weakening the target assertions.

The older Para 6–7 historical verifier initially rejected the newly reviewed files because its preserved whole-file hashes described the previous edition. A separate pinned before/after archive now authenticates the six current content files, permits only the recorded Juz 6 row changes, restores their exact baseline bytes, and then runs all original historical checks. The old reading receipts, pins and normalized coverage remain unchanged; they are not presented as a reading of this edition.

The unrestricted full reader run ended with JVM exit 137 before it could produce a completed suite report. It is not counted as a pass. The complete suite now uses the same `native-reader/run_all.py` entry point locally and in CI: bounded fresh JVM batches, every discovered method exactly once, no skipped/failed/recovered-flaky method, fresh XML per batch, and unchanged pre/post input hashes. Independent review exercised the runner's failure and stale-report guards before the final run.

All three completed pre-integration lint tasks have zero errors. The app Debug and Release lint reports each retain 45 nonfatal warnings; the core lint report has no issues. This audit does not describe those warnings as zero. The final combined PR must pass these lint tasks again.

### Original Para 6 local gates before integration

| Gate | Recorded outcome |
| --- | --- |
| Complete native reader suite | **136/136 passed**, no failures, errors or skips; 44 fresh JVM batches; 199 unchanged inputs; 1,292.852 seconds |
| Strict complete Para 6 traversal | Both widths, both layouts, all 2,507 Arabic and 5,455 Hindi targets per width/layout, all 147 grouped member lessons passed |
| Hindi regressions | **89 passed** |
| Core/content/resource/Java verification | **163 core checks + 7 mapping tests passed**; all 6,236 ayahs and 77,881 word ranges verified |
| Historical evidence checks | Both retained verifiers passed; **9 overlay regression tests passed** |
| Native runner safeguards | **21 tests passed** |
| Hadith content and production runtime | Passed |
| Lint | Core, Debug and Release passed; zero errors; each app variant has 45 nonfatal warnings |
| Packaging | Debug APK, Release APK and Release AAB passed; embedded final Hindi assets matched |

The independent receipt review compared every method outcome with raw Surefire XML and the original frozen files. The table above reports that completed pre-integration execution. Current combined execution is recorded separately, and the PR `reader-taps` and `verify` checks cover the final integrated revision.

## Reproduce

Use the existing repository workflow **Verify offline content**, which executes the full native reader suite, offline content/Hindi/core/host checks, Debug and Release APK packaging, lint, and Release AAB packaging.

For local checks with JDK 17 and Android SDK 35:

```bash
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 tools/prepare_open_hadith_data.py
python3 tools/build_hadith.py --source build/generated/hadith-source
python3 tools/check.py --android-jar "$ANDROID_HOME/platforms/android-35/android.jar" \
  --aapt2 "$ANDROID_HOME/build-tools/35.0.0/aapt2"
python3 tools/check_hadith.py
```

Prepare the native harness in an empty temporary directory as described in [the harness README](../native-reader/README.md), then execute **all** `ReaderHitTest` methods. Fetch the pinned host-search dependencies from `tools/host-search/dependencies.json`, verify their hashes, and run `tools/check_hadith_runtime.py` with that dependency directory. The CI workflow also preloads and verifies the API 35 instrumented runtime to avoid a dependency-rate-limit failure being mistaken for a reader failure.

```bash
./gradlew --no-daemon --no-parallel --max-workers=1 :app:assembleDebug
./gradlew --no-daemon --no-parallel --max-workers=1 :app:assembleRelease
./gradlew --no-daemon --no-parallel --max-workers=1 :core:lint :app:lintDebug :app:lintRelease
./gradlew --no-daemon --no-parallel --max-workers=1 :app:bundleRelease
```

## Source comparison and limits

The source list and exact inspected coordinates are in each reading record. Primary comparisons include the archived **Tanzil Uthmani**, **QuranEnc Hindi Omari / English Saheeh**, **Urdu Jalandhari** where used, and targeted **Quranic Arabic Corpus** morphology/syntax. These original editions retain their attribution and bytes; the revised Hindi is the app's independently authored Aaris layer.

This is a complete AI reading and engineering verification for the stated scope. It is not human scholarly certification, a guarantee about all possible interpretations, or a claim about every device/font configuration. The final passing test receipts establish the behavior actually exercised at the requested widths and API level.
