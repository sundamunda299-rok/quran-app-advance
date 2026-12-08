# Para 23: complete Arabic/Hindi reading and exact native word taps

## Scope and review

The two reviewers independently read all **357 ayahs and 2,628 Arabic body word positions** in **36:28–83, 37:1–182, 38:1–88 and39:1–31**. They inspected every Arabic token, Hindi base/context meaning, Hindi sentence, primary and shared Hindi span, clause boundary, and relevant teaching/glossary/editorial note. The three opening Bismillahs add **12 Arabic positions** to the native reader traversal.

The accepted starting point was main commit `452e5d322be2a7f0f904bad8ca4215003c4c2fe7`. Earlier Para23–24 work was already on main; it was used as a baseline, not credited as a new reading. Both reviewers read the entire para independently, then each cross-reviewed the other's changed rows. Formatting/counting scripts displayed the text and checked recorded identities; they did not decide the meanings.

The first compact display omitted `sharedLinkIds`. Both reviewers noticed this, explicitly reread all41 existing shared spans, and withdrew preliminary missing-particle suspicions. Existing correct negation/exception and resumptive-pronoun sharing is retained.

This is an AI editorial and software review. It does not claim human scholarly certification or prove that a religious translation is incapable of further improvement.

## Corrected behavior

**157 source rows** changed. Of these,30 have changed full Hindi prose,96 have changed explicit word-card entries, and152 have clause/link changes; these categories overlap. The other200 rows were read and retained. The71 neighboring source rows in36:1–27 and39:32–75 are pinned unchanged, as are the canonical Arabic text and coordinates. Other surahs retain their accepted-main Hindi files, including the concurrently merged Para 19 publication described below.

All **31 multi-position Arabic groups** in this para now have independently selectable Arabic identities. Genuine indivisible Hindi meaning is shared only over its precise contribution: the single numeral `निन्यानवे` in38:23 still represents nine plus ninety; `बाद`, `जैसी`, and an explicitly repeated subject can have narrow shared ownership. Hindi taps select the reviewed primary Arabic word. A shared Hindi span never causes both adjacent Arabic words to be selected as one group.

Examples of the editorial decisions:

| Ayah | Correction and reason |
|---|---|
|36:31;38:3|The partitive relationship is explicit in `पीढ़ियों में से कितनी ही`; feminine agreement is retained.|
|36:34|Springs and the preposition have separate targets; the note explains the contextual addition of water.|
|36:36;39:3;39:21;39:22|Joined Hindi forms such as `उनमें`, `उसके`, `इसमें` and `जिसका` have precise internal ownership.|
|37:58–59;37:165–166|The notes identify the human speaker in Paradise and the angels' own speech correctly.|
|37:102|The father/son vocatives remain with complete statements; four authored clauses preserve the dialogue.|
|37:130;38:48|Each written Arabic part of a proper name has its own corresponding Hindi part, while the note keeps it one name.|
|37:141|Drawing lots is explained in ordinary Hindi; the explanatory wording does not assert the material used for the ancient lots.|
|37:147|`सौ हज़ार` permits separate hundred/thousand targets, with an explicit note that the number is one lakh.|
|38:33;38:70;39:22|Word cards retain the attached first-person/possessive meanings instead of a bare preposition or noun.|
|38:55;39:9,19,24|Legitimate elliptical completions remain, with notes distinguishing the contextual completion from a literal one-word gloss.|
|39:3|The relative `जिन` and preposition `पर` have distinct precise ownership; the resumptive pronoun shares only `जिन`.|
|39:8|The causative verb explicitly says leading others astray.|
|39:9|The night prayer description uses natural Hindi participles and time wording.|
|39:17;38:75|The infinitive connector owns the appropriate `करने`/`से` contribution, without swallowing the lexical action.|
|39:22|The sentence directly describes hearts hard toward Allah's remembrance; the summary and clause note now match.|
|39:28|`जिसमें कोई टेढ़ापन नहीं है` provides a natural complete relationship with exact individual owners.|
|39:29|The analogy explicitly expresses several disputing partners' ownership rights, avoiding people being described as literally inside a man.|

Cross-ayah notes explain continuing oaths, conditions, exceptions and descriptions. Complete vocatives and oath statements no longer split solely at an exclamation mark.

## Production reader fix

`LinkedAyahTranslation.learningNote` previously selected a word/group note instead of a distinct clause note. It now combines the specific word note, group note and clause note, preserving contained notes once. The specific/group combination happens before the clause is appended, retaining the existing group-note deduplication behavior. The group details panel uses the same two-note combination.

The new regression was run against the accepted-main renderer with the new reviewed data. It failed because the36:36 clause explanation was absent. The corrected renderer passes the same regression at360/510px in both layouts, including fresh Hindi taps and holds. The existing group/member note regression also passes.

## Independent regression evidence

The expected answers were written by the reviewers before exercising the production renderer. They were not copied from generated span ownership or from the result of a forward tap.

| Fixture | Count | Checked behavior |
|---|---:|---|
|Literal Arabic-to-Hindi cases|103|Exact highlighted Hindi letters, including split and shared fragments|
|Independent Hindi reverse cases|56|Primary Arabic owner for each Hindi word/morpheme; tap and hold in both layouts|
|Base/context/note cases|39|Exact word-card meaning and visible explanation|
|Clause boundary cases|15|Complete authored clause ranges|
|Distinct word/clause-note cases|4|48native note-visibility checks across widths, layouts and gesture paths|

The previous443 literal cases,83 note cases and2 reverse cases remain in the native suite. Twelve old literal expectations and eight old note expectations have explicit same-ayah/same-word replacements in `case-lineage.json`; no case is dropped, and Para24 cases are unchanged. `prior-fixtures.json` preserves the exact predecessor expectations.

The full Para23 traversal checks **357 ayahs,2,628 Arabic body targets,12 opening targets and5,700 Hindi targets at each width**. All5,700 Hindi targets are also exercised in the expanded-clause layout at each width. The native runtime is **Robolectric4.16.1, Android API35, native graphics**, using production Java and real `MotionEvent` dispatch. This is a simulation, not a physical-device or Android Virtual Device run.

The existing169 native test methods are retained. The new independent cases and clause checks extend the existing Para23 methods, so old coverage cannot disappear through a changed test inventory. `run_all.py` uses fresh bounded JVM batches and rejects missing, extra, duplicate, failed, skipped or rerun test results and any input mutation during the full run.

`verify.py` authenticates all reviewed row identities, canonical Arabic, neighboring rows, complete lexical ownership, source/runtime/expanded consistency, all independent cases and every predecessor-oracle replacement. Eighteen negative controls demonstrate that neighboring highlights, wrong reverse owners, multi-word Arabic groups, unlinked text, cross-clause shares, missing suffix meanings, detached vocatives, missing continuation notes, changed Arabic, changed neighbors, stale reading records, removed fixtures and unauthenticated publication transitions/archives are rejected.

The Para23 publication adapter advances only exact accepted SHA256/Git-blob identities. Earlier publication receipts and archives remain unchanged. Authenticated predecessor bytes allow historical checks to replay their original evidence while the live Para23 verifier and native suite always read the current checkout.

## Verification status

Completed locally: Hindi regeneration and whole-pack structural validation; all96 Hindi validation tests; the new Para23 verifier and18 negative controls; focused complete Para23 traversal and independent fixtures; the note visibility regression and existing group-note deduplication regression. The accepted-main-renderer negative control fails for the intended missing clause note.

The full169-method native suite, retained historical gates, Android lint and debug/release APK/AAB packaging are required before merge. Their final receipts and GitHub Actions result are recorded in the PR after completion.

## Reading references

- [Tanzil Arabic source and distribution terms](https://tanzil.net/docs/text_license): the repository's canonical Arabic remains verbatim.
- [Quranic Arabic Corpus36:28](https://corpus.quran.com/wordbyword.jsp?chapter=36&verse=28): preposition and attached temporal/possessive morphology.
- [Quranic Arabic Corpus37:130](https://corpus.quran.com/wordbyword.jsp?chapter=37&verse=130): the proper name remains one lexical name even though the app's canonical written segmentation has two positions.
- [Ibn Kathir37:141](https://quran.ksu.edu.sa/tafseer/katheer/sura37-aya141.html): drawing lots and losing the draw.
- [Ibn Kathir38:19](https://quran.ksu.edu.sa/tafseer/katheer/sura38-aya19.html): the retained obedience/praise interpretation.
- [QuranEnc Hindi39:22](https://quranenc.com/hi/browse/hindi_omari/39/22): hearts' hardness toward remembrance and the implicit comparison.
- [Ibn Kathir39:29](https://quran.ksu.edu.sa/tafseer/katheer/sura39-aya29.html): the shared ownership analogy.

See `independent-review.md` and `reading-ledger.json` for the reading record. Alternate established interpretations were not replaced merely to force one-to-one word alignment.

## Concurrent main integration

While this review was being published, Para 19 merged as `da72868e700a417f613155590fb3a2441bf17ccb`. The combined edition is **1.3.57**. Both Para 19 and Para 23 metadata and native expectations are retained. All 357 reviewed Para 23 source rows and all new independent expectations are unchanged from the independently reviewed tree `f15e09e18d5bd7d6fc6fe91d018bf5ac97ecc607`.

The nine incoming source/runtime/export files for surahs 25–27 have exact original-to-accepted-main identities in `scope.json`; every other preserved Hindi identity remains in force. Three additional negative controls reject an extra exception, a changed predecessor identity or drift from accepted upstream content. No extra semantic-reading credit is claimed for the incoming Para 19 work. Its publication adapters and archives are retained byte-for-byte.

## Resumed integration with accepted Para 22

The existing Para 23 review was resumed from PR #161, commit
`6ece1299e4cccf9b6d756a67610335b6b8230e5e`. In the meantime, Para 22 was
accepted on main as `f977b4fb466a6efc5be9717185d7547c04df9a33` (PR #159).
The combined edition is **1.3.58**. Both original scopes, two-reader ledgers,
independent fixtures, earlier publication tables, and compressed predecessor
archives retain their original identities; earlier test receipts still describe
the generations they actually tested.

Surah 36 is the only intersecting Quran data file. In all three layers, verses
**36:1–27** come unchanged from accepted Para 22 and **36:28–83** come unchanged
from the previously reviewed Para 23 branch. Thus the earlier claim that all
71 neighbors match the original Para 23 baseline is historical: the 27 Para 22
neighbors now match accepted main. All 357 reviewed Para 23 source rows and all
independent expected answers remain unchanged. Compared with accepted main,
there are still exactly **157 changed Para 23 source rows and 30 changed full
Hindi sentences**, with no source-row changes outside Para 23. Canonical Arabic
and archived comparison translations are unchanged.

`para22-integration.json` records both exact parent identities, the combined
successor SHA-256/Git-blob pairs, and every inherited Surah 36 row. The live
Para 22 and Para 23 gates accept only those narrow authenticated successors.
Their original scopes are not repinned, and unknown predecessor digests or
Git blobs are rejected. The two archives share three Surah 36 paths; these
are merged only after both archived identities and their byte equality pass.
Additional negative controls cover unknown parents, altered records or reading
ledgers, both sides of the 36:27/28 boundary, and conflicting archive bytes.

All **174 accepted native methods** are retained exactly once. Para 23's checks
extend its existing methods, so the integration removes no accepted method and
adds no substitute inventory. The full native API 35 run, both widths, all Hindi
and retained gates, lint, APKs and AAB must pass on this combined generation
before merge. This continuation does not claim a new semantic reading of Para
22, nor reuse the earlier successful workflow as evidence for the new merge.

## Concurrent accepted Para 18 integration

After the complete 174-method Para 23 publication passed GitHub workflow `48003947612`, Para 18 joined main as `ff72bb15fc462d1f83ea4fdd48703e4284871b50`. The next combined Hindi edition is **1.3.60**. Every reviewed Para 23 row remains identical to `f23cec81e910863ea8a7ac65ebd3df587b573b49`; every source row outside Para 23 is inherited unchanged from accepted main. No new semantic-reading credit is claimed for the incoming Para 18 data.

The live renderer retains the complete word/group/clause-note combination and deduplication fix; this includes the narrower incoming Para 18 clause-note correction. All **180** accepted native test methods remain enabled exactly once, including the six new Para 18 methods and all 174 earlier methods.

The Para 18 verifier deliberately authenticates its entire accepted checkout. Its original scopes, reading records, verifier, controls, archives and prior-review replay are preserved verbatim. The new retained-Para-18 wrapper authenticates the current combined inputs and live Para 18/22 word oracles, then reconstructs the exact accepted Para 18 tree to run its original full verification and controls. That unchanged replay also runs all five original Para 16/22 gates against their authenticated predecessor. Para 23 live verification and the complete native suite continue to test the combined production app.

Final API 35, offline verification, lint and APK/AAB results for this generation are recorded in PR #161 before merge.
