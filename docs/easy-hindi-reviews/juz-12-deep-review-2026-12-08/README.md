# Para 12: complete Arabic/Hindi word review

Reviewed on **8 December 2026**, for Hindi edition **1.3.49**. Scope:
**Hud 11:6–123 and Yusuf 12:1–52**, 170 ayahs, 2,693 Arabic body words and
the four separately identified opening Bismillah words in Surah 12.

Every ayah received an actual first reading and a complete independent second
AI reading. Reviewers read the canonical Arabic, full Hindi, each effective
base/context meaning and teaching note, every Hindi ownership fragment, and
clause/continuation notes. Scripts displayed, edited and validated the data;
they did not supply semantic reading credit. There is no human scholarly
certification claim.

| Segment | Ayahs | Body words | First reader | Independent reader |
| --- | ---: | ---: | --- | --- |
| 11:6–64 | 59 | 1,016 | hud_first_review | hud_last_review |
| 11:65–123 | 59 | 830 | hud_last_review | yusuf_review |
| 12:1–52 | 52 | 847 | yusuf_review | hud_first_review |

The original author subsequently reread and accepted the peer's exact returned
changes: 20 Hud-first rows, 27 Hud-last rows and 13 Yusuf rows. The six separate
[final reading receipts](readings/) bind all 170 final source-row hashes, with
two different reviewers for each row. [reading-ledger.json](reading-ledger.json)
maps every ayah to those receipts. The compressed reading history preserves
the original proposals, displayed projections, verse assessments, sources,
independently authored expectations and acceptance records.

## Changes that reach the reader

The final change affects **163 source ayahs and 473 effective word cards**.
Fourteen full Hindi paragraphs change wording; another 27 change only quotation
punctuation. Across the changed cards, 396 lexical bases, 196 contextual meanings
and 429 notes change; these categories overlap. The exact before/after values
and clause ranges are in [change-inventory.json](change-inventory.json).

| Reference | Reviewed correction |
| --- | --- |
| 11:6 | **जिसकी** follows the possessive provision noun; indefinite **एक** follows the noun rather than its adjective. |
| 11:12 | **بِهِ** refers to the revealed message; **أَن يَقُولُوا** supplies the cause. The Hindi now distinguishes **इस पैगाम को लेकर** from **क्योंकि वे कहते हैं**. |
| 11:20, 11:36 | Past states and habitual past actions are distinguished from present ability or an ongoing action. |
| 11:31 | The awkward eyes-looking-down wording becomes **जिन्हें तुम अपनी नज़रों में छोटा समझते हो**, with precise individual ownership and an idiom note. |
| 11:62 | The missing bound object **हमें** is restored, and the doubt clause reads naturally with **शक में हैं**. |
| 11:66, 11:94 | The final shared **को** belongs to both coordinated objects, while **और**, the name and **वालों** remain separate. |
| 11:71 | The temporal **مِن وراء** relation shares only **के बाद**. **और** remains exclusive to word 6, and the second **इसहाक़** to word 8. |
| 11:87, 11:89 | Both repeated **छोड़ दें** realizations follow **نترك**; **पर** in **तुम पर** follows the verb's object, rather than later community nouns. |
| 11:111, 11:116 | **उन / सब / को / ज़रूर** have precise owners. The genuine luxury collocation retains natural **जो उन्हें मिला था** and separate accurate member cards. |
| 11:117 | **अन्याय करके** makes the chosen interpretation clear; the note acknowledges the other established interpretation. |
| 12:9, 12:35 | **बन जाओगे** expresses the brothers' claimed future result; **के बाद भी** restores the explicit temporal relation. |
| 12:18, 12:21, 12:23 | Passive **المستعان**, the dwelling sense of **مثوى**, and the human-master reading retain accurate lexical bases and contextual notes. |
| 12:37, 12:44, 12:52 | The chosen food description becomes intelligible as **कि वह कैसा होगा**; the human courtiers' **हम** has a human-speaker note; the alternate speaker at 12:52 is described as an interpretation, not a different Arabic text. |

Genuine shared Hindi grammar uses explicit primary and additional owners.
Sharing never automatically extends to a neighboring conjunction, noun or verb.
Reverse taps select the deterministic primary owner. Every one of the 2,693
runtime word cards is checked against its reviewed expanded base, context and
note; genuine phrase members keep individual cards.

## Clauses, dialogue and supplied grammar

The final runtime has **425 clauses**. Vocatives and their statements/questions
stay together; restriction, condition, exception and cross-ayah continuation
notes retain the complete thought. Speech quotation endings now follow the
actual continuing dialogue, including 11:28–31, 50–52, 53–54, 54–57, 63–64,
84–86, 88–90, 92–93, 121–122 and 12:5–6, 11–12, 37–41, 47–49.
Explicit quotation oracles also protect the witness's two conditions in
12:26–27 and the continuations at 11:25–26, 33–34 and 38–39.

**Six Hindi fragments are deliberately neutral:** **हमने** and **भेजा** at
11:50, 11:61 and 11:84. These ayahs contain a new elided sending verb;
the written **وإلى** supplies **और … की ओर**, not that missing verb.
The natural Hindi keeps the supplied grammar, explains it in the visible note,
and does not invent a current or remote Arabic word. The gate allows exactly
these six documented fragments and rejects every unexplained unlinked lexical
fragment. Neutral taps/holds preserve the selected word, Hindi paint, Arabic
underline and pin state, and emit no selection callback of either origin.

This is not a claim of zero neutral Hindi text. The precise result is
**six documented implied-verb fragments and zero unexplained unlinked lexical
fragments**. The [independent grammatical cases](implied-cases.json) and
negative controls prevent this finite exception from masking an unlinked noun
or another missing owner.

## Independent regression expectations

| Expectation | Cases | Check |
| --- | ---: | --- |
| Complete Hindi selection | 231 | Exact equality of selected lexical characters, including rejection of extra neighbors |
| Reverse Hindi ownership | 187 | Exact primary Arabic word, fresh tap/hold callback, both layouts and widths |
| Individual base/context/note | 169 | Reviewed card values and visible note text |
| Clause division/explanation | 37 | Exact word ranges and independently authored note fragments |
| Quotation boundaries/continuations | 29 | Source, runtime and expanded layers, including uninterrupted anchored speech |
| Implied sending fragments | 6 | Exact fragments, explanation, no false owner |

Expectations were authored during the semantic readings, separately from runtime
output. [fixture-provenance.json](fixture-provenance.json) records original file
hashes and accepted supersessions. Original expectations remain in the reading
history; obsolete first-pass 11:116 wording does not remain a contradictory
final oracle.

Four retained oracle expectations were reconciled openly:

- The old 11:71 word-6 test expected only **और**. Both readers and the integrating
  reviewer accepted the genuine shared temporal **के बाद** relation. Complete
  character equality remains, and a new word-8 noun guard protects **इसहाक़**.
- The old 12:23 note test searched for **जिसके घर में यूसुफ़ रहते थे**; the final
  note uses **जिसके घर यूसुफ़ रहते थे**. Its exact master/emphasis ownership
  assertions remain. Additional checks protect the acknowledged alternative
  interpretation and the word-16 **बेशक वह** base.
- The older general 10–20 phrase method still expected **उसका मतलब** at
  12:37:8. It now asserts the already independently read **कि वह कैसा होगा**,
  with a separate word-7 **मैं तुम्हें बता दूँगा** neighbor guard.
- The same method expected **उनकी इन बातों से** at 11:12:10. The accepted
  causal **क्योंकि** now has its own assertion; separate guards protect word 8's
  message referent, word 9's heart and word 11's **वे कहते हैं**.

[legacy-oracle-reconciliation.json](legacy-oracle-reconciliation.json) records
these decisions. Initial failing logs remain visible; neither was treated as a
passing execution or repaired by weakening the ownership assertion.

An independent gate review found and closed two coverage gaps: the neutral
callback counter now observes both origins and preserves Arabic underline
bounds, and the quotation fixtures now have active three-layer assertions.
The [independent closeout](tests/gate-review-closeout.json) records 30 passed
new/retained adversarial controls and six rejected quotation mutations.

## Scope preservation and reproducibility

The baseline is commit `bac85b8da8e24c829ba4aab88cf76fbda8e28f60`.
Canonical Arabic, archived translations and every content row outside Para 12
remain unchanged. `baseline-identity.json` records 437 original content-file
identities and all 161 original native method names. No prior native method is
removed; existing Para 12 methods gain the reviewed assertions.

Historical Para 2/11 audits pin entire files that also contain Para 12.
`retained_identity.py` first authenticates the exact 13-file publication
transition, including all unchanged external rows, then supplies their original
bytes to those historical checks in memory. The separate current Para 12 gate
checks the shipped content, final row hashes and both readers. Original review
receipts and semantic assertions remain intact. The negative controls reject an
out-of-scope change even if its outer file hash is refreshed.

Run the current gate with:

```sh
python3 tools/build_content.py
python3 docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py
python3 docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/test_review_gate.py
```

The existing [offline-content workflow](../../../.github/workflows/verify-offline-content.yml)
also runs all current Hindi/content checks, retained audit checks, the complete
native runner, Android lint, debug/release APK packaging and release AAB packaging.

## Executed verification

The first final focused API 35 run passed **4 tests, 0 failures, 0 errors, 0 skips**.
It covers every Para 12 Arabic word from clear and different-selected states,
and **5,925 Hindi lexical targets per width/layout** at **360 and 510 px**.
Both collapsed and expanded Hindi layouts pass. The independent reverse cases
exercise **768 fresh tap/hold gestures per width**; the six implied fragments
exercise **48 neutral gestures**. The opening has separate Arabic/Hindi
identity tests. [Focused logs and XML](tests/final-focused/) preserve the actual
executed harness hash.

| Check | Final observed result | Evidence |
| --- | --- | --- |
| Focused Para 12 native methods | 4 passed; no failures, errors or skips | [Focused XML/logs](tests/final-focused/) |
| Corrected focused methods and remaining local methods | 5 corrected focused + 4 previously unrun methods passed; 0 failures/errors/skips | [Five-method receipt](tests/corrected-focused/result.json), [four-method receipt](tests/remaining-native/result.json) |
| Complete native reader suite | Required final gate: all 161 methods on the exact published head, in fresh bounded JVMs | [Branch CI runs and complete-suite artifact](https://github.com/sundamunda299-rok/quran-app-advance/actions?query=branch%3Afix%2Fpara-12-deep-word-review) |
| Current Python/Hindi/content gates | 18/18 commands passed; 186 Python unittest cases, plus the separate Para 2 gate | [Data summary](tests/data/summary.json) |
| Core checks | 163 passed | [Core receipt](tests/core/result.json) |
| Debug APK, release APK, release AAB | All passed; final packaged manifests and both Surah assets match edition 1.3.49 | [Build and package receipt](tests/android/results.json) |
| Core/app debug/release lint | Passed; 0 errors | [Lint reports and baseline comparison](tests/android/) |

The app debug and release lint reports contain the same **45 pre-existing
warnings**: 38 DrawAllocation, three ViewConstructor, two UsableSpace, one
InlinedApi and one DataExtractionRules. Every affected source file matches the
baseline. No warning was suppressed or downgraded. Core lint has zero issues.
The debug APK signature was verified; the local release APK/AAB are unsigned.

The complete local discovery run reached **157 methods: 156 passed, one failed,
zero errors/skips, and four were not reached** after the fail-fast stop. That
failure is the obsolete 12:37 literal anchor described above. The other obsolete
11:12 expectation in the same method was found during its direct Arabic/source
comparison. [The original full-run receipt and all batch evidence](tests/full-discovery/)
are retained as a failed discovery run, not described as an all-pass result.
The independently accepted fixes retain character equality and add neighbor
guards. [The independent final oracle review](tests/legacy-final-review.json)
binds those decisions to the unchanged accepted source rows.

Fresh local runs then execute the four Para 12 methods plus the corrected
general phrase method, and the four previously unrun methods in a separate JVM.
The exact final commit must additionally pass the **entire 161-method CI runner**
before merge. Its check result and complete input/method receipts are attached
to the matching workflow run and recorded with the pull request; a union of
local runs is not presented as a fresh complete-suite result.

The Python runner additionally bound ignored generated database assets and
reran their two consumers successfully. All recorded inputs remained unchanged.
Local network namespace isolation was unavailable; the receipt says so. The CI
workflow performs the content rebuild/check phase in a separate network namespace.

Final toolchain: Temurin Java 17.0.21.1+2, Gradle 8.11.1, Android SDK 35 revision 2,
Build Tools 35.0.0 and the pinned API 35 Robolectric runtime. The initial missing
compiler/stale proxy configuration was corrected before successful compilation
and packaging; application code and test severities were not changed for it.

API 35 here means production Android classes under **Robolectric native
graphics**, real `MotionEvent` events and the bundled AmiriQuran font. It is
not an Android Emulator/AVD or physical-device execution. Test success is a
claim about the recorded software checks, not a proof of unique religious
interpretation. The final notes preserve established alternatives where needed.

## Primary reference comparisons

The full readings used the repository's immutable Tanzil Arabic and archived
Omari/Saheeh translations; Hud-last also compared the archived Jalandhari text
without importing its known duplicate row at 11:108. Specific interpretive
checks and their limited purpose remain in each original reading record.

- [Corpus grammar, 11:50](https://corpus.quran.com/grammar.jsp?chapter=11&verse=50),
  [11:61](https://corpus.quran.com/grammar.jsp?chapter=11&verse=61), and
  [11:84](https://corpus.quran.com/grammar.jsp?chapter=11&verse=84): omitted sending clauses.
- [Corpus, 11:12](https://corpus.quran.com/wordbyword.jsp?chapter=11&verse=12)
  and [Tabari, 11:12](https://quran.ksu.edu.sa/tafseer/tabary/sura11-aya12.html):
  revelation referent and the opponents' separate statement.
- [Corpus, 11:71:6](https://corpus.quran.com/wordmorphology.jsp?location=(11:71:6))
  and [11:71:7](https://corpus.quran.com/wordmorphology.jsp?location=(11:71:7)):
  the distinct preposition and temporal noun underlying the reviewed Hindi alignment.
- [Tabari, 12:37](https://quran.ksu.edu.sa/tafseer/tabary/sura12-aya37.html)
  and [Zamakhshari, 12:37](https://www.greattafsirs.com/Tafsir_Library.aspx?AyahNo=37&FromMainTafsir=1&LanguageID=1&MadhabNo=1&SoraNo=12&TafsirNo=2):
  documented food-description/dream interpretations; no universal preference is claimed.
- [Tabari, 12:52](https://quran.ksu.edu.sa/tafseer/tabary/sura12-aya52.html):
  support for the retained Yusuf-speaker choice, with the established alternative
  acknowledged in the visible note.
