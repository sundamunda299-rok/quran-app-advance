# Para 23 — fresh Arabic, easy Hindi and reader review

**9 December 2026 · Easy Hindi edition 1.3.79**

This review covers every ayah from **36:28 through 39:31**: 357 ayahs,
2,628 Arabic body words, and the 12 separate opening Bismillah words of Surahs
37, 38 and 39. The team performed two independent complete semantic readings,
then reread corrections and exercised the final packaged data with real Android
`MotionEvent` events under Robolectric native graphics.

The reading began at `c3d3baeebbf023ca6e46cbbface4cfdd1fd6f07e`.
While it was in progress, Para 24 work reached main at
`31aaaede180cda2b1ee81ca315a44479f3475b68`. That complete main snapshot is the
integration predecessor. Its Para 24 content and test additions are retained.

## Coverage and changes

| Reviewed range | Ayahs read | Arabic body words | Changed source rows | Changed full Hindi paragraphs | Changed effective word cards |
| --- | ---: | ---: | ---: | ---: | ---: |
| 36:28–83 | 56 | 513 | 27 | 7 | 35 |
| 37:1–182 | 182 | 861 | 27 | 5 | 35 |
| 38:1–88 | 88 | 733 | 22 | 8 | 23 |
| 39:1–31 | 31 | 521 | 18 | 7 | 31 |
| **Total** | **357** | **2,628** | **94** | **27** | **124** |

A changed card means its base meaning, contextual meaning or teaching note
changed. These figures do not imply 94 mistranslated ayahs. Many corrections are
small grammatical owners, a clearer note, or a more natural Hindi word order.
The final data contains 374 authored clauses, 527 effective reader clauses,
3,115 Hindi spans and 154 explicitly shared spans.

[review-ledger.json](review-ledger.json) identifies all 357 final source rows and
compiled exports, their exact scope counts and both reading reports.
[changes.json](changes.json) records the 94 before/after rows, changed source
fields, card deltas and reasons. Hashes identify the reviewed data; semantic
review is documented separately and is not inferred from a passing checksum.

The first reading was divided between root (36 and 39), reviewer 37 and
reviewer 38. Reviewer 37 independently read all of root's 87 ayahs; reviewer 38
independently read all 182 ayahs of Surah 37; root independently read all 88
ayahs of Surah 38. Reviewer 38 also inspected the complete 94-row final delta.
The individual reports in this directory preserve initial reading checkpoints,
final correction rereads and source comparison notes.

## Meaning and everyday Hindi

Examples of substantive editorial decisions:

- **36:39:** “खजूर के पुराने डंठल” makes clear that the stalk is old. The object
  suffix in the verb also shares only “चाँद”, rather than borrowing its whole
  surrounding phrase.
- **36:68:** the aging passage now says “उसे शरीर के लिहाज़ से फिर कमज़ोर कर देते
  हैं”. The card preserves the literal reversal meaning and explains its bodily
  context. It does not turn the passage into an unrelated developmental claim.
- **36:69:** “ठीक” replaces an unnecessarily difficult expression, and “साफ़
  समझाने वाला क़ुरआन” makes the explanatory sense explicit.
- **37:69, 37:117:** plural agreement in “भटके हुए” and the meaning of a book
  that explains clearly are corrected. Fused “यही” at 37:60/106 has precise
  demonstrative/emphatic ownership.
- **38:20, 38:51, 38:69:** “समझ-बूझ”, “पीने की चीज़ें” and “जानकारी” replace
  less familiar wording. At **38:61**, the word card for `فَزِدْهُ` now includes
  the missing increase meaning: “तो उसके लिए बढ़ा दे”.
- **39:7, 39:21, 39:23:** “तुम्हारा मोहताज नहीं है”, “फसल उगाता है”, and a
  grammatical description of the consistent, repeated teaching improve clarity
  while preserving the Arabic relationships.

Existing interpretive qualifications were retained where the Arabic or tafsir
permits more than one established reading, including 36:41/75 and 38:32/33/57.
Canonical Arabic, source archives and original attribution are unchanged.

## Exact taps, shared grammar and supplied comparisons

Every Arabic word has a lexical Hindi realization. Shared subjects such as
“हम”, “तुम”, “वे” and shared case markers such as “को”, “का”, “की”, “ने” are
split from adjacent words before adding another owner. A noun or conjunction
therefore does not acquire the whole neighboring phrase. Past auxiliaries such
as “थे” remain attached to the word that supplies the past construction.

The existing reader uses a deterministic primary owner for a Hindi tap and
explicit additional owners for Arabic-to-Hindi selection. This handles shared
Hindi grammar without pretending the languages have a one-to-one word order.
Independent reverse fixtures check the primary Arabic identity, and complete
forward fixtures check every selected Hindi lexical character, including shared
and noncontiguous pieces.

Six contextual completions have no separate Arabic word in the ayah:

| Ayah | Supplied Hindi explanation |
| --- | --- |
| 38:55 | नेक लोगों का हाल। |
| 39:3 | वे कहते हैं, |
| 39:9 | इनकार करने वाले जैसा है? |
| 39:19 | बच सकेगा? |
| 39:22 | सख़्त दिल वाले जैसा है? |
| 39:24 | सुरक्षित आदमी जैसा है? |

These remain visible and are explained in the visible clause note. They are
neutral tap targets: tapping or holding them does not select a neighboring
Arabic word or change an existing selection/pin state. Ordinary Hindi grammar
and actual translated words remain linked. No broad permission for unlinked
Hindi was added.

## Native event evidence

[native-receipt.json](native-receipt.json) and the raw Maven/Surefire evidence in
[tests/native](tests/native) record **12 successful methods, zero failures,
zero errors and zero skipped tests** on the final input hashes.

The run used production reader classes, bundled Arabic font, Android API 35,
Robolectric 4.16.1 and native text/graphics at **360 and 510 pixels**:

- All 2,628 body words and 12 opening words were tapped from both a clear state
  and a different selected word: **10,560 Arabic taps** across both widths.
- All **5,689 linked Hindi lexical targets** (including 36 opening targets)
  received fresh taps and long holds in collapsed and expanded layouts at both
  widths: **45,512 gestures**.
- The six neutral phrases contain 23 lexical runs. **460 additional gestures**
  checked neutral behavior across selection, pin and layout states.
- Separately authored expectations cover **121 complete forward selections,
  114 reverse cases (936 gestures), 59 word cards, 15 clause boundary cases and
  48 visible clause-note checks**. Retained Para 23/24 fixtures and the incoming
  Para 24 card regression also ran, along with existing neutral-target tests
  for Paras 26 and 27.

The traversal checks all runtime targets; the independent fixtures separately
check the semantic corrections. All 324 captured execution inputs remained
unchanged during the run. This is native Android component testing under
Robolectric, **not a physical-phone or Android Emulator session**.

## Reproducibility and preservation

[verification.json](verification.json) records the final build, structural,
validation, mapping and core-check results. Use a complete JDK with Java 17
release support for `tools/check.py`.

```sh
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 tools/check.py
python3 docs/easy-hindi-reviews/juz-23-fresh-reread-2026-12-09/test_mapping.py
python3 docs/easy-hindi-reviews/juz-23-fresh-reread-2026-12-09/test_review.py
python3 docs/easy-hindi-reviews/juz-23-fresh-reread-2026-12-09/verify.py
```

The publication gate protects every authored/source/runtime/export row outside
Para 23, including 36:1–27 and 39:32–75, and restricts this review to the exact
94 reviewed successors. Prior review fixtures are unchanged. Exactly 26
superseded expectations have explicit, hash-bound before/after transitions;
unchanged expectations continue to run. All 111 existing validation cases and
all 248 inherited native methods remain present. The fresh native methods add
four cases to the method inventory.

The existing historical publication checks are executed with their original
commands on authenticated accepted Git snapshots. Scoped semantic regressions
also run on the live data. Workflow changes route the old publication checks
through the accepted 31aaaed snapshot and add the new live Para 23 gate; they do
not rewrite old audit hashes to endorse new content. Corruption controls reject
out-of-scope changes, altered successors, wrong Arabic, stale generated data,
forged seals, removed tests and the wrong historical snapshot.

Primary comparison references include the [QUL Juz metadata](https://qul.tarteel.ai/resources/quran-metadata/68?juz=23),
[the Hafs reading of 36:32](https://quran.com/ya-sin/32/qiraat),
[the explanation of 36:68–69](https://quran.com/ya-sin/68/tafsirs/en-tafisr-ibn-kathir),
and [39:23](https://quran.com/az-zumar/23/tafsirs/en-tafisr-ibn-kathir).
Other targeted primary sources are listed in the individual reading reports.
This review records AI semantic review and engineering verification; human
scholarly review has not been performed.
