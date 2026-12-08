# Para 29: complete Arabic/Hindi reading and precise word ownership

This review covers **67:1–77:50**, all **431 numbered ayahs**, **2,661 Arabic body words**, and the **44 unnumbered Bismillah words** in the eleven openings. The accepted starting commit is `a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e`. The resulting Hindi content edition is **1.3.67**.

Two complete source-reading passes were performed. The root reviewer read all 431 ayahs, every Arabic/Hindi word card and note, every clause, and both directions of ownership. Independent reviewer A read all 206 ayahs in Surahs 67–71; independent reviewer B read all 225 ayahs in Surahs 72–77. The root reviewer and the relevant independent reviewer subsequently cross-read the changed source fields. The four distinct opening cards and all eleven instances were separately checked.

**46 ayahs changed, including 22 main Hindi translations.** The remaining 385 ayahs were retained after reading. Surah 76 required no source changes. Production content changes are confined to Para 29. The Arabic source, production Java reader, shared Hindi compiler logic, and other paras remain unchanged.

## What was corrected

| Area | Examples and resulting behavior |
| --- | --- |
| Relative and possessive boundaries | In 67:1, `जिस` belongs to the relative word and `के हाथ में` belongs to the following word. The corresponding boundaries in 67:27, 70:24, 71:21 and 74:31 also exclude avoidable neighbouring-word highlights. |
| Grammatical endings inside Hindi words | In 71:1, `आ` and `ने` in `आने` have distinct owners. The same principle separates `बढ़/ना` and `रह/ना` in 74:37, `बना/ने` in 75:4, and `कर/ने` in 75:40. Whole grammatical verb meanings remain available in the cards. Notes explain the contribution of Arabic **an**. |
| Negation, indefinites and emphasis | Intrinsic `न` in 72:23 stays with the disobedience verb. The `कोई` contribution in 67:3 and 69:8 is distinguished from the following noun. Emphatic `कितना/कितनी` and `कम` have precise separate owners in 67:23 and 69:41–42. |
| Clearer everyday Hindi | Examples include `तुममें किसका काम बेहतर है` (67:2), `हद पार करने` (68:12, 31), `उलट दी गई बस्तियाँ` (69:9), `मेरी बात नहीं मानी` (71:21), `सुन चुके थे` (72:13), and `पनाह की कोई जगह` (72:22). |
| Scope of meanings | The 69:42 card expresses a claim to hidden knowledge without narrowing it to astrology. The 70:25 card keeps the meaning of a deprived needy person broad. The extra `खड़ा` was removed from the bringing-out expression in 71:18. |
| Clause flow | The second statement of 68:51 now begins with its own `और वे कहते हैं`. Vocatives remain attached to their propositions in 71:2, 5 and 26. In 71:28 the first prayer stays together through word 10, followed by the distinct final petition. |
| Context and agreement | Contextual `पर` is used naturally for being or travelling on earth in 70:14 and 73:20. Agreement is corrected in `ज़्यादा बड़ी भलाई`. The human recipient `वह` is explicit in 74:15. |
| Participation in false speech | 74:45 reads `और हम बेबुनियाद बातें करने वालों के साथ ऐसी ही बातें करते थे।` The people phrase, `के साथ`, and participation verb have separate ownership. |
| Visible explanations | Card and clause notes were checked with their sentences. The 77:6 note quotes the excuse being ruled out. The existing interpretive explanations for 68:42 and 77:23 are preserved. |

The exact 46-ayah change inventory, reasons, before/after main translations, changed fields and source-row hashes are in [changed-ayahs.json](changed-ayahs.json). The full two-pass record contains an individual observation from each reading for **every ayah**, rather than only the changed examples: [reading-ledger.json](reading-ledger.json).

## Ownership decisions that remain deliberate

The final runtime has **533 compiled clauses**, **5,777 local body Hindi targets**, and **132 opening Hindi targets**: **5,909 local Hindi targets** in total. There are **202 genuinely shared body spans** and no grouped Arabic links. Shared spans are retained where a single Hindi expression has a real grammatical contribution from more than one Arabic word. Each Hindi target still has a deterministic reverse primary owner.

Three explained fragments are handled separately from local word targets:

| Ayah | Hindi fragment | Reason and behavior |
| --- | --- | --- |
| 69:34 | `था` | Continues **kāna** from `Q:69:33:W:2`; the stored external link and explanatory note identify that earlier word. |
| 77:42 | `में` | Continues **fī** from `Q:77:41:W:3`; the stored external link and note identify that earlier word. |
| 72:23 | `मेरे ज़िम्मे है` | An explicitly explained supplied predicate completes the Hindi sentence. It has no separate literal Arabic word and retains its intentional neutral status. |

The review does not force these fragments onto an unrelated neighbouring word. The live gate requires exactly these three explained cases and rejects new unaccounted nonlocal text. [opening-review.json](opening-review.json) records all 44 opening identities, the four active cards, and their forward/reverse mappings.

## Executed reader checks and merge gate

The Android reader is exercised with **Robolectric API 35 native graphics**, at **360 px and 510 px**, in both **collapsed and expanded** translation layouts. These are executed production-reader touch and paint checks, in addition to the manual mental tracing recorded in the reading ledger.

For Para 29, every local Hindi token is tapped and long-pressed from a cleared selection in the collapsed layout and from a different word in the expanded layout. The test requires a new callback with the exact expected word and gesture type, then checks selection and pin state. Forward checks compare exact selected Hindi character sets. Arabic checks require that only the intended Arabic word is underlined. Independent reverse fixtures also require that the detail card identifies only the expected word.

Four new native methods add independently authored regression cases:

| Fixture | Count | Purpose |
| --- | ---: | --- |
| Literal forward targets | 63 | Exact Hindi character sets, including exclusions of neighbouring lexical material. |
| Reverse targets | 132 | Exact Arabic owner for Hindi words, case markers and nominalizing endings. |
| Word cards and notes | 63 | Exact base/context meanings and visible explanation excerpts. |
| Native clause cases | 6 | Clause ranges, first/last-word gestures, paint boundaries, paragraph order and visible notes. |
| Full text and summaries | 20 | Independent complete Hindi expectations in the live data gate. |

There are **284 new authored expectations** and **25 mutation/preservation controls**. The latter demonstrate rejection of wrong neighbours, suffix owners, negation owners, Arabic changes, stale exports, missing cases, altered continuations, invented ownership for the neutral predicate, and removed historical checks.

The inherited native suite has **204 tests**. **203 original method bodies are byte-identical**. The one changed original body has exactly four reviewed 74:45 literal expectation substitutions for the new sentence. No original method was removed or renamed; four new methods bring the full suite to **208 tests**. All **124** necessary legacy fixture updates are individually recorded with their original values and reasons. Fixture inventory, order, reference and word identity are preserved, and all Para 30 entries are unchanged. The independently reviewed helper fingerprint is enforced by the preservation gate. See [native-code-review.json](native-code-review.json), [legacy-reconciliation.json](legacy-reconciliation.json), and [native-inline-reconciliation.json](native-inline-reconciliation.json).

Completed local execution is recorded in [local-verification.json](local-verification.json), including the exact method results and frozen input hashes. **Merge additionally requires the exact published head to pass the full 208-method native CI suite**, all existing Hindi/content/reader/Hadith checks, Android debug and release packaging, and core/app lint. The successful run and merge commit belong in the pull request record; this source report does not substitute a future CI claim for an executed result.

## Reproduction and preservation

From the repository root:

```sh
python3 tools/build_easy_hindi.py
python3 docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/verify_review.py
python3 docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/test_review_gate.py
python3 tools/build_content.py
python3 docs/easy-hindi-reviews/juz-29-line-review-2026-12-08/preserve_main.py
python3 tools/test_easy_hindi_validation.py
```

The preservation check requires the accepted commit to be present locally. CI fetches that exact commit and authenticates its tree as `c0ae4f6645de433da1baa0b2beeade9f15a5f0e9` before entering the existing offline build and verification step. The complete workflow remains `.github/workflows/verify-offline-content.yml`; the native runner remains `docs/easy-hindi-reviews/native-reader/run_all.py` with 53 bounded batches. The separate read-only review of the gates and their final workflow ordering is recorded in [gate-code-review.json](gate-code-review.json).

The live gate checks all 431 ordered source, expanded and compact-runtime rows against the canonical Arabic. It verifies the exact 2,661 Arabic positions and cards, singleton links, complete ownership, compilation parity and independent expectations. The preservation gate authenticates all 2,626 accepted files, retains earlier audit receipts and prevents changes outside the narrow allowed scope. Historical Para 27 snapshot checks and the live Para 24, 27 and 28 gates remain in their original order.

The compiler change is confined to edition/review metadata. The previous Para 29 review receipt remains intact, and the previous latest Para 28 audit is retained as `priorJuzTwentyEightWordReviewAudit`.

## Evidence and limits

Primary linguistic and tafsir references used for disputed details are listed in [reference-sources.md](reference-sources.md). Hindi subword ownership is an editorial alignment derived from the Arabic grammar and the Hindi sentence, and is explicitly distinguished from a published Hindi alignment.

This record separates actual reading, machine structural validation, and executed Android simulation. It makes no claim of external scholarly certification or testing on a physical Android device.
