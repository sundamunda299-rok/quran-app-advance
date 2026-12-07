# Para 4: complete Arabic–Hindi word and reader review

Date: **7 December 2026**. Starting main commit: **`1fd5422`**.
Scope: **Al Imran 3:93–200 and An-Nisa 4:1–23: 131 ayahs, 2,506 canonical Arabic body words, and the four opening Bismillah words before 4:1**.
Hindi edition: **1.3.42** after integrating main’s Para 6 review; the original Para 4 content draft was 1.3.40.

This is a fresh reading of the complete para. The work changes **101 source ayahs**, including **21 full Hindi paragraphs**. Paragraph changes include clearer wording, corrected context and punctuation that removes supplied conjunctions. Other changes correct individual meanings, notes, clause continuity and exact Hindi ownership. The [scope receipt](scope-stats.json) lists the original Para 4 changes against the starting main commit. The subsequent integration preserves every upstream ayah outside Para 4, as recorded below.

## Actual reading coverage

Each range was read manually by its author and then independently by a different AI reviewer. Both readings included every canonical Arabic token, the actual base/context/teacher-note records, full Hindi, summary, source and expanded clauses, and each primary/shared Hindi owner. The reviewers reopened clipped displays. Scripts displayed text, applied explicitly authored edits and checked structure; they did not decide whether a translation was correct.

| Range | Ayahs | Body words | First reading | Independent second reading |
|---|---:|---:|---|---|
| 3:93–146 | 54 | 846 | [Primary ledger](reading-3-93-146.json) | [Independent ledger](independent-3-93-146.json) |
| 3:147–200 | 54 | 1,058 | [Primary ledger](reading-3-147-200.json) | [Independent ledger](independent-3-147-200.json) |
| 4:1–23 | 23 | 602 | [Primary ledger](reading-4-1-23.json) | [Independent ledger](independent-4-1-23.json) |

The root reviewer also read the four opening Bismillah meanings and their Hindi owners. These reuse the accepted Fatiha 1:1 data: the divine name/genitive, name/preposition, the two mercy descriptions and their shared relative/copula. No opening source change was needed.

All corrections were reread after application. A final script-integrity scan found five occurrences of mixed Arabic/Devanagari spelling in teaching notes at 3:105, 3:165, 4:3 and 4:23. These four notes were corrected and independently reread after the initial d7a07df CI snapshot; Hindi meanings, paragraphs and owners did not change. The final scan found zero such defects across all 131 ayahs. Initial CI evidence is labeled separately, and the final note-corrected head requires its own complete CI. The independent first-range reviewer reread the complete final 15 affected rows and checked every visible conditional **तो** in that range. The second-range reviewer independently read the final changes, then checked the complete **तो** owner set; five remaining conditional consequences were corrected and reread. The root independently read all 23 final An-Nisa ayahs, including the inheritance fractions, pronouns and marriage-condition exceptions.

## Main corrections

| Area | Examples and resulting behavior |
|---|---|
| Separate word meanings | **ईमान / वालो**, **इनकार करने / वालों**, nominalizers, completion particles, and interrogative/relative combinations have separate owners wherever Hindi has distinct meaningful pieces. |
| Conditional consequences | In 3:100,119,120,149,154,156,165,168, the supplied Hindi **तो** follows the actual condition word when the consequence verb has no Arabic connective. Existing explicit **فَـ** and consequence **لَـ** retain their own meanings. |
| Restriction and negation | 3:102,147,185 separate negative, verb and exception meanings. Only the actual restrictive **ही / बस** fragment is shared when the construction requires it. |
| Cases and coordinated phrases | **में, से, की, के, का** belong to their actual preposition, noun/genitive relationship or precise coordinated owners. Examples include 3:152,164,165,180,183–186,189–191,195,198 and several inheritance clauses. |
| Contextual Hindi | 3:151 and186 explicitly say associating partners; 3:156 states the resulting regret clearly; 3:165 removes an unsupported arrival phrase; 3:170 has a readable complete relative clause; 3:174 says **उन्हें कोई नुक़सान नहीं पहुँचा**; 3:196 uses countries/lands rather than limiting **البلاد** to cities. |
| An-Nisa meanings | Checked orphan-property protection, spouse/gift conditions, every inheritance fraction, repentance timing, coercion, intimate-relationship idioms and every prohibited kinship category in 4:23. Literal bases and sentence-specific renderings remain distinct. |
| Individual word cards | Each member of every retained group has an explicit base meaning, context meaning and teaching note. Singleton context wording is also synchronized to its runtime link gloss. |

The source had **132 multiword groups containing 285 Arabic members**. The final source has **41 groups containing 84 members**. All 84 remaining members have their own explicit meanings and notes. Genuine constructions remain where a Hindi expression cannot honestly be divided further, including nominalized actions, prepositional constructions and idioms. Selecting an individual Arabic member still shows that member's own card; shared Hindi follows the documented expression.

### Clause continuity and idioms

The review explicitly checks the continuation from 3:146 into 147, 3:152 into 153, 3:166 into 167–168, 3:169 through 171, the description in 3:172–173, the extended prayer in 3:191–194 and its answer in 195, and the temporary enjoyment in 196–197. It also checks the earlier relative descriptions and purpose clauses in 3:93–146, and that 4:23 continues into the following para at 4:24.

Notes distinguish literal forms from contextual senses: turning on heels, suppression of anger, hands sending deeds ahead, throwing a covenant behind backs, tasting death, misappropriated property, the sacrifice consumed by fire, divine wrath being incurred, hospitality, and steadfastness/readiness in 3:200. Supported existing interpretation notes were preserved rather than silently turning one rendering into the only possible reading.

## Every unlinked lexical fragment was read

Most accidental neutral conjunctions and consequences were linked correctly or removed through natural punctuation. The final body contains **five deliberately supplied explanatory fragments**, comprising **14 lexical runs**:

| Reference | Fragment | Reason it has no single Arabic word owner |
|---|---|---|
| 3:106 | **उनसे कहा जाएगा,** | Makes the following direct address explicit; this clause has no separately written Arabic saying verb. |
| 4:11 | **यह बँटवारा** | Resumes the preceding inheritance provisions before the after-will/debt qualification. |
| 4:12 | **यह बँटवारा** | Resumes the preceding shares before their will/debt qualification. |
| 4:23 | **और** | Joins two Hindi descriptions where Arabic uses direct attachment of the prepositional description. |
| 4:23 | **उनकी बेटियों से निकाह करने में** | Explicitly supplies the understood object of the no-sin condition. |

Assigning these phrases to an adjacent negation, noun or verb would teach a false word meaning. Their contextual purpose is documented. Native tests exercise neutral text separately so it cannot select an unrelated new Arabic word. Punctuation and layout spaces are accounted for independently from lexical content.

## Verification

The full local Hindi rebuild passed for **6,229 authored ayahs plus seven Fatiha ayahs**. The full source validator passed with no missing ayahs or pending clauses. **All 89 Hindi validator tests passed** after regeneration.

The Para 4 harness initially retained all **138 previous test methods** and added **three** review-specific methods, for **141**. Integrating main’s separately reviewed Para 6 work preserves the exact union of both parents: **145 methods**, with none removed. It includes **193 literal selections**, **228 independently specified reverse targets**, and **31 base/context/note fixtures** in this review directory. The [independent code review](independent-code-review.md) checks the test contract and exact historical identity reconstruction. It asserts both Robolectric's actual API level and Android's `SDK_INT` are **35** before each method. The complete Para 4 traversal covers **360 px and 510 px**, collapsed and expanded clauses, every Arabic body/opening word, individual cards, and every linked Hindi lexical touch target. It repeats Arabic taps after a different word is already selected, so a stale selection cannot satisfy the check. Separately authored literal, reverse and note fixtures assert concrete expected results, rather than deriving those expectations from the same mapping under test.

The final [GitHub verification workflow](../../../.github/workflows/verify-offline-content.yml) must pass on the exact PR head before merge. It executes the complete native reader suite, all offline/Hindi and retained review gates, corpus/core checks, Hadith data/runtime checks, Debug APK, Release APK, Release AAB, Core Lint, and Debug/Release App Lint. CI outcomes and links are recorded in the PR. The [local environment receipt](tests/local-environment.json) makes clear that Android execution uses CI: this host lacks the Android SDK, compiler and Maven. The simulation is **Robolectric API 35 with native graphics and production reader classes**, not an AVD or physical-device run.

### Initial complete CI and final note correction

[CI run 583](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47829585570) passed both jobs on initial content commit `d7a07df98dea7e5802007407b837362429148818`. The complete native suite ran **141 tests, zero failures, zero errors and zero skipped tests**. Both Para 4 traversals verified 131 ayahs, 2,506 body and four opening targets, 5,574 linked Hindi targets and 84 group-member lessons. Both widths also passed all expanded Hindi taps, all 2,510 Arabic reselections, 193 literal expectations, 228 reverse fixtures with 1,472 fresh gesture checks per width, and 31 popup fixtures.

That initial run also passed all offline checks, four Gradle build/lint invocations, Debug/Release APK and Release AAB. App lint had **zero errors and 45 existing warnings per variant**. The subsequent four note-spelling corrections leave every main translation, Arabic token, owner and count unchanged; [the exact note-only difference check](tests/note-spelling-refresh-verification.json) and [independent correction review](independent-note-correction-review.json) record this explicitly. Initial evidence remains under [tests/initial-d7a07df](tests/initial-d7a07df/index.json). These initial results are historical evidence; **the corrected final PR head must pass the complete CI again before merge**.

### CI dependency throttling repair

The first note-corrected run, [CI 586](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47832574845), stopped its verify job while fetching host-only test dependencies: Maven Central returned HTTP 429 before content tests began. The bootstrap now tries the same Google Maven mirror already used by the native reader job, then the original endpoint, while retaining all pinned SHA-256 checks and bounded retries. No app data, production dependency version, Arabic token, translation or reader mapping changes in this repair.

The [bootstrap verification](tests/ci-bootstrap-verification.json) executes the actual extracted workflow code with four controlled success/failure cases, including rejection of incorrect bytes before any file write. All three real pinned artifacts were also downloaded from the mirror and matched their unchanged lock hashes. The corrected workflow and content require a fresh complete final CI run before merge.

## Integration with main’s Para 6 review

While the Para 4 CI work was running, main merged PR137 at `878b7fbebbe5abc16e3e1d6bdad67063db713a90`. This integration combines that exact parent with our note-corrected, download-fixed `5ee79e2e807daa587e017e1de35430ee6bfae5d1` parent. **No reviewed word, translation, note or ownership record is edited during integration.**

The regenerated source, expanded export and runtime data preserve all **131 Para 4 ayahs** from our parent and all **110 Para 6 ayahs** from main. Surah3’s prefix, Surah4’s remaining 153 ayahs and the entire Surah5 retain the correct upstream records. The [actual-worktree proof](integration-proof.json) checks those records, all changed fixture-file identities, and preservation of both parents’ audit metadata. The new edition is **1.3.42**, above both parent versions.

The original Para 4, Para 5 and Para 6 receipts are unchanged. A new [combined identity](para4-para6-integration-identity.json) proves both restoration orders: reversing Para 4 recovers the exact upstream Para5+6 file; reversing Para 6 first recovers the exact original Para4 file. Both routes recover the same common Para5 state before the older unchanged verifiers run. The integration adds no semantic reading credit.

The native harness is the complete **145-method union**. It retains the API35 assertions, both screen widths, every parent fixture, Para4’s 5,574 Hindi targets and Para6’s 5,455 targets. Main’s bounded-JVM runner and its regression checks are preserved; per-batch Maven logs are included in the CI artifact so actual target/width diagnostics remain independently inspectable. The verified Maven mirror fix also remains intact. The [independent integration review](integration-review.md) assesses these guarantees. **All 145 native methods, the local identity/runner gates, full offline tests, lint and all Android packages must pass on the exact combined head before merge.**

## Integrity and references

Canonical Arabic and the archived reference translations are unchanged. Only the reviewed source rows and their generated Surah 3/4 outputs change. The prior Para 5 audit remains in the manifest when the latest review becomes Para 4. Historical Para 6–7 identity checks keep their original pins: an exact reversible receipt accounts for these reviewed Surah4 changes before the existing Para 5 receipt is applied, while every unaffected row and the reconstructed original file bytes remain protected.

The principal reading inputs were the repository's Tanzil Uthmani stream, original Hindi source, expanded cards, and the archived reference translations identified in the individual ledgers. Targeted primary checks included the [standard Juz4 boundary](https://quran.com/juz/4), Corpus word-by-word morphology for [3:175](https://corpus.quran.com/wordbyword.jsp?chapter=3&verse=175) and [3:200](https://corpus.quran.com/wordbyword.jsp?chapter=3&verse=200), the [comparative translations of 3:156](https://corpus.quran.com/translation.jsp?chapter=3&verse=156), and the specific An-Nisa grammar/tafsir pages listed in its primary ledger.

Grammar sources support the distinctions; the exact natural Hindi wording and its spans are editorial decisions from the complete sentence. Software tests establish the specified structure and interaction behavior. These records describe two independent AI readings and source comparison; they do not claim external human scholarly certification.
