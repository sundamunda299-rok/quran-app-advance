# Para 3: fresh Arabic–Hindi reading and tap-alignment audit

Date: 10 December 2026. Scope: **2:253–286 and 3:1–92**, the complete third para. Accepted baseline: `6e57ebdb05fff2bc59a812d89bf5717125f20447` (tree `959f7bae5cef5055074578ab3a767fa167753840`).

## Result and coverage

Two independent AI reviewers actually read every ayah in their assigned ranges: **126 ayahs and 2,622 Arabic body words in each complete reading**. The **four opening Bismillah words** were checked separately, using the accepted opening model. Reviewers read the Arabic, complete easy-Hindi paragraph, summary, each clause, every effective base/context/note card, and every primary and shared Hindi target. They compared the text with the archived Jalandhari Urdu and Sahih International English translations. The second readers used the revised complete content; amended rows received further complete readings and independent crosschecks.

The review changes **20 main paragraphs, 5 summaries and 129 effective word cards**. Final source-row, clause and mapping counts are recorded below and in [change-statistics.json](change-statistics.json). These counts describe the changes; they do not substitute for the recorded readings.

| Final inventory | Count |
| --- | ---: |
| Changed authored ayah rows | `72` |
| Runtime clauses in Para 3 | `392` |
| Lexical Hindi segments / touch targets | `3072` / `5,746 body + 12 opening` |
| Shared Hindi segments | `71` |
| Retained multiword Arabic groups | `9` |
| Independent full forward / exact reverse cases | `144` / `167` |
| Independent complete card / clause / text cases | `139` / `35` / `3` |

[reading-coverage.json](reading-coverage.json) pairs the two distinct reviewers for every ayah. First-reading hashes identify the accepted baseline rows; second-reading hashes identify the final authored rows. Each row has an ayah-specific decision and body-word count. The hash is SHA-256 of UTF-8 JSON with `ensure_ascii=False`, sorted keys and comma/colon separators.

## What changed

Corrections cover meaning, ordinary Hindi, literal versus contextual cards, exact word ownership and complete clause selection. Examples illustrate the decisions:

| Location | Reviewed correction |
| --- | --- |
| 2:266 | **“हर तरह के फलों में से कुछ”** expresses kinds of fruit naturally while retaining the partitive meaning. |
| 2:280 | In **“और उसका क़र्ज़ माफ़ कर देना”**, `وَأَن` owns “और” and shares the nominalizing “देना”; the charity/forgiveness verb remains the primary owner of “देना”. |
| 3:8, 3:35 | A single **“बेशक, तू ही”** replaces the doubled pronoun. The genuine shared pronoun remains linked; emphasis stays with its own Arabic word. |
| 3:18 | **“जानने”** belongs to knowledge, while **“वाले लोग”** belongs to the possessors expression. Tapping one no longer selects the other's contribution. |
| 3:19, 3:61 | Only **“आ जाने”** is shared with the event-form `مَا`. **“उनके पास” / “तुम्हारे पास”** belongs to the following verb with its attached recipient pronoun. |
| 3:24 | `مَا` keeps **“जो” / “उसी ने”**; **“झूठ”** belongs to the fabrication verb. Subject and past-auxiliary sharing are retained where they contribute meaning. |
| 3:33, 3:61, 3:84, 3:87 | A single Hindi case marker such as **“को”** or **“की”** is shared across the intended list members. Each person's or group's own name remains exclusive. |
| 3:47 | **“ऐसा ही होगा। अल्लाह जो चाहता है, पैदा करता है।”** gives the answer a clear, natural pause without shifting the word owners. |
| 3:73 | In **“वह जिसे चाहता है उसे देता है”**, the recipient **“उसे”** belongs to `مَن`. The object suffix of the giving verb refers to the bounty. |
| 3:81 | **“किताब और समझ-बूझ के रूप में जो भी दूँ”** makes the kind of gift clear. The preposition, scripture and wisdom keep their separate targets. |

Literal cards now distinguish an Arabic pronoun or grammatical relation from the name or phrase supplied by its context. Mixed Devanagari letters accidentally embedded in Arabic teaching examples were corrected. The final group review separates the compositional event/temporal groups in 2:253 and 3:65: only आने or बाद is shared; उनके / उनके पास stays with its suffix-bearing word. Nine documented idiom/particle groups remain, with separate word cards for all 18 Arabic members. See the per-ayah findings and the final exact expectations for each change.

Speech and prayer clauses also received a complete reading. A speech introducer or vocative now stays with its immediate message: for example **“उन्होंने कहा, ‘मेरे रब! …’”**, the short prayer in 3:53, and **“कह दो, ‘ऐ किताब वालो! आओ …’”** in 3:64. Subsequent complete sentences remain independently selectable where their Arabic words and Hindi ownership permit it. The explicit clause cases protect both the complete Hindi text and the first/last Arabic word; punctuation alone is not treated as a semantic boundary.

## Interpretive decisions retained

The review preserves supported, documented readings instead of silently replacing them with another translation's choices. These include the bring-close wording and separately explained cutting in 2:260; the selected stop and continuation in 3:7; the documented army/sight interpretation in 3:13; the comparison in 3:36; the contextual teaching and miracle wording in 3:48–49; and the existing take/raise reading in 3:55. The notes distinguish literal words from explanatory context.

In 3:73, the reported speech resumes after the divine reply under the documented Jalandhari reading. The alternative rhetorical-question reading is acknowledged without combining its speaker boundaries with the chosen reading. The attributed explanation of 3:90 remains distinct from the repentance-and-reform exception in 3:89. No new historical or theological conclusion is inferred from a mapping correction.

## Evidence and executable checks

The [first](first-baqarah.json) and [second](second-baqarah.json) Baqarah records, the [first early-Imran](first-imran-first.json) and [second early-Imran](second-imran-first.json) records, and the [first late-Imran](first-imran-last.json) and [second late-Imran](second-imran-last.json) records document the actual readings. [opening-review.json](opening-review.json) covers the separate opening. [crossreview-early-boundaries.json](crossreview-early-boundaries.json), [crossreview-late-additions.json](crossreview-late-additions.json) [crossreview-final-253.json](crossreview-final-253.json), [crossreview-final-365.json](crossreview-final-365.json) and [final-group-decisions.json](final-group-decisions.json) record correction reviews.

Independent expectations are in [literal-cases.json](literal-cases.json), [reverse-cases.json](reverse-cases.json), [card-cases.json](card-cases.json), [clause-cases.json](clause-cases.json) and [text-cases.json](text-cases.json). Forward checks compare the entire selected lexical extent, including discontiguous and shared pieces. Reverse checks require the correct primary word and exact owner set. Cards check base, context and the specific word's note. Clause and text checks use complete literal expectations.

[verify.py](verify.py) checks final authored source, regenerated export and shipped compact runtime, all **2,622 effective card triplets**, canonical Arabic identity, complete ownership and the reading hashes. [test_review.py](test_review.py) supplies negative controls for extra neighboring highlights, wrong primary owners, another card's note, stale runtime data, mixed-script examples and changes outside Para 3. [verification.json](verification.json) records the final result.

Native evidence uses the production Android reader classes and packaged assets with **Robolectric 4.16.1, Android API 35 and native text/graphics**, at **360 and 510 px**. The checks cover Arabic-to-Hindi and Hindi-to-Arabic gestures, complete cards, shared ownership, collapsed/expanded layouts, clause boundaries and reselection. Exact executed methods, input hashes, results and environment are recorded in [native-evidence.json](native-evidence.json).

**Final focused native result:** **25 tests passed, zero failures/errors/skips**, in one complete run on the final data; all **538 authenticated inputs** were unchanged before and after. See [native-evidence.json](native-evidence.json) and [native-output.txt](native-output.txt).

**Merge gate:** the current complete CI suite must run all **336 native test methods**, with zero failures, errors or skips and unchanged authenticated inputs. The focused run is additional evidence; it does not satisfy that complete-suite requirement. GitHub records the exact-head result in the pull request checks and the [offline workflow runs](https://github.com/sundamunda299-rok/quran-app-advance/actions/workflows/verify-offline-content.yml). This immutable report is prepared before that remote execution; the merge decision must use its final result.

This is an AI reading audit with automated native Android evidence. No human-scholar review or physical-device test is claimed. The recorded decisions, source references and exact fixtures make the changes reviewable without claiming that automation proves every possible interpretation correct.

## Publication and preservation

[publication.json](publication.json) and [integration.py](integration.py) authenticate the scoped successor against all **4,030 baseline files**. Unrelated accepted files retain their exact identities; each permitted successor has explicit before/after hashes and a reason. Canonical Arabic, para boundaries, the accepted opening and adjacent-para data remain protected. A concurrently arriving change must be reconciled and rechecked against the final accepted tree before merge.

The publication retains all **331 baseline native methods** and adds five, giving the required **336**. [native-contract.json](native-contract.json) records exactly **five inline assertion successors** and the added methods. [native-fixture-transitions.json](native-fixture-transitions.json) preserves all **442 archival cases** in four unchanged files, applying exactly **13 reviewed successors** at pinned indices. Every transition authenticates its complete predecessor, preserves ayah/word identity and assertion fields, and records its semantic or anchor reason. Earlier overlays stay active. [fixture-peer-review.json](fixture-peer-review.json) records the independent transition check.

Historical offline commands replay from the **exact accepted baseline checkout**, whose tree and files are authenticated before and after execution. The current source, full fixtures, publication scope and native suite are checked separately on the final successor. [test_integration.py](test_integration.py) protects these boundaries; [integration-peer-review.json](integration-peer-review.json) records their independent review.

## Reproduction

From the repository root, use the sealed final audit and the pinned native dependencies described in the [native-reader instructions](../native-reader/README.md):

```bash
python3 tools/build_easy_hindi.py
python3 docs/easy-hindi-reviews/juz-03-fresh-reread-2026-12-10/verify.py
python3 docs/easy-hindi-reviews/juz-03-fresh-reread-2026-12-10/test_review.py
python3 docs/easy-hindi-reviews/juz-03-fresh-reread-2026-12-10/integration.py
python3 docs/easy-hindi-reviews/juz-03-fresh-reread-2026-12-10/test_integration.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 tools/build_content.py
```

The complete native runner discovers every method and writes fresh per-batch evidence; use a new work/results directory:

```bash
PARA3_NATIVE_WORK="$(mktemp -d)"
python3 docs/easy-hindi-reviews/native-reader/prepare.py \
  --repo "$PWD" --workdir "$PARA3_NATIVE_WORK"
python3 docs/easy-hindi-reviews/native-reader/run_all.py \
  --repo "$PWD" --workdir "$PARA3_NATIVE_WORK" \
  --results-dir "$PARA3_NATIVE_WORK/results"
```

For historical replay, prepare a separate clean checkout of the accepted baseline at `/tmp/accepted-para3-baseline`, then run the sealed integration adapter with `--replay verify --snapshot /tmp/accepted-para3-baseline`. The inherited historical matrix is replayed with `--replay historical --parent main` and `--replay historical --parent para26`, using the same snapshot. The [offline workflow](../../../.github/workflows/verify-offline-content.yml) contains the complete current gates and exact replay steps.

## Source references

The canonical Arabic and archived translation files are identified in the reading receipts. Targeted live checks include [2:260](https://quran.com/al-baqarah/260), [2:266](https://quran.com/al-baqarah/266), [3:55](https://quran.com/ali-imran/55) and [3:64](https://quran.com/ali-imran/64). Grammatical checks include [3:18:9](https://corpus.quran.com/wordmorphology.jsp?location=(3:18:9)), [3:37:3](https://corpus.quran.com/wordmorphology.jsp?location=(3:37:3)), [3:61:6](https://corpus.quran.com/wordmorphology.jsp?location=(3:61:6)), [3:66:6](https://corpus.quran.com/wordmorphology.jsp?location=(3:66:6)), [3:73:27](https://corpus.quran.com/wordmorphology.jsp?location=(3:73:27)), [3:81:8](https://corpus.quran.com/wordmorphology.jsp?location=(3:81:8)) and [3:92:7](https://corpus.quran.com/wordmorphology.jsp?location=(3:92:7)). Darwish's [primary grammar discussion of 3:19](https://quranpedia.net/tafsir/aal-imran/19/book-64) supports the retained event-form explanation. The Hindi alignment decisions are editorial inferences checked against these sources, not quotations from them.

Detailed retrieval purposes are retained in [references-baqarah.json](references-baqarah.json), [references-imran-last.json](references-imran-last.json), [second-references-imran-first.json](second-references-imran-first.json) and the final parity/read receipts.
