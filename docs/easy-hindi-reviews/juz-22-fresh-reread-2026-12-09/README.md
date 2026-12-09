# Para 22: complete fresh reading and precise Hindi selections

Edition **1.3.77**, reviewed on **9 December 2026**, contains **85 source-ayah
corrections**, **10 changed main Hindi paragraphs**, and **200 changed effective
word cards** within **33:31–36:27**. The starting point is accepted main commit
`23dc4622397386c1f2b3b559bd116190f7648ad6`, tree
`ea05a41690cf500a7b866c89b3c25eba6eb60b8c`.

During this work, main accepted the Para29 reread as
`d11874a4b6bab6253733fcbd065a08bb7f6c1a7a` (tree
`b56a42dca93a3f3ac60b7ba1e9b666061503c608`). That first integration passed the complete 228-method CI suite on
`881a5a514b0d6b1ee6ead627b6d4400fdb370535`. The four Para22 predecessor source files are byte-identical
between the reading and integration baselines. The accepted Para29 data and
production reader are preserved.

While that CI was running, main accepted the Para20 reread as
`7200dccee529bcfaae322b8278fa1da0a2737def` (tree
`b363fe71b304550cf905cbca053dc980295d014c`). The second publication integrated on
that accepted main and passed its 23 focused native methods. The Para22 predecessor content and all reviewed
Para22 successors remain identical. The accepted Para20 data, fixtures and
publication checks are preserved; the combined native inventory is 233 methods.
Validation was rerun after that integration.

Main then accepted the Para24 publication as
`dd3e027c6f2488f11214347a2594b03641857771` (tree
`7d9c8d198397c38a11407c8f7c5bcf070a224b6f`). This publication now integrates on
that accepted main. The unchanged Para22 corrections are combined with all
233 accepted native methods and their Para20/Para24 fixtures; the four Para22
methods make 237 total. Production Java and executable builder logic are
unchanged. The complete 233-method job for the preceding revision was still
running when main advanced; it is not reported as passed.

The dd3 integration was subsequently verified completely: publication
`05bfd59d570c6d1d2fce24a330166096eeb66b3e` passed **237/237 native methods**
with exact coverage and unchanged captured inputs, plus offline/Android jobs in
[run48219058656](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48219058656).

The final integration now includes the separately accepted Para21 publication
`4174b8ac7fcd8f52b3c716dc8505deca5cfe57d2` and Para26 publication
`ff57365da24d0e55777268a089fd5726fb685173`, tree
`940cca31adc4d0746741e3b5038dd8afad8dbdd2`. All169 reviewed Para22 source rows
and all seven semantic fixture sets remain identical to the passed05bfd revision.
Surah033 is an exact boundary union: accepted Para21 rows1–30 and reviewed
Para22 rows31–73. All other accepted content, fixtures and production Java are
preserved. The incoming243 native methods plus the four Para22 methods give
**247 total**, executed by the unchanged accepted two-worker CI runner.
The older32-method local receipt below is historical; the final247-method CI
outcome is recorded separately in [PR183](https://github.com/sundamunda299-rok/quran-app-advance/pull/183).

These are change counts, not a claim that 85 whole translations were wrong or
that 200 cards each had a distinct mistranslation. Many corrections complete a
shared pronoun, a contextual gloss, an explanatory note or a clause boundary.

## What was actually read

| Scope | Ayahs | Canonical Arabic body words | Changed source ayahs | Changed effective cards |
| --- | ---: | ---: | ---: | ---: |
| Al-Ahzab 33:31–73 | 43 | 768 | 22 | 42 |
| Saba 34:1–54 | 54 | 883 | 34 | 79 |
| Fatir 35:1–45 | 45 | 775 | 17 | 52 |
| Ya-Sin 36:1–27 | 27 | 212 | 12 | 27 |
| Total | **169** | **2,638** | **85** | **200** |

The primary readers read every assigned Arabic word, complete Hindi paragraph,
summary, source clause, card's base/context/teaching note, and primary/shared
Hindi owner. The root then read the entire para separately, including all
Arabic, full Hindi, base/context meanings, clause ranges and both selection
directions. The three unchanged opening Bismillahs add **12 Arabic words**.

Every changed ayah also received a full independent reading, including its
cards and notes: **85 ayahs containing 1,501 Arabic words**. The root performed
that full changed-row reading for Fatir; a different reviewer performed it for
the other three surahs. Later corrections were reread in their affected clauses
and cards. The final 36:9 and 36:18 were independently reread in full.

The root's complete second pass is not a claim that the root reread every
unchanged teaching note in the entire para. The primary reading did cover all
those notes. The four surah reading files, `root-reading.json` and
`final-cross-review.md` distinguish these scopes. Their final bytes are bound
by the publication receipt. Hashes and tests do not perform linguistic reading.

## Ten clearer or more precise main paragraphs

| Ayah | Previous portion | Reviewed portion and reason |
| --- | --- | --- |
| 33:51 | और उनमें से जिन्हें अलग रखा था, जिसे भी फिर चाहो | **और जिन्हें अलग रखा था, उनमें से जिसे भी फिर चाहो** — restores ordinary relative-clause order. |
| 34:18 | जिन में | **जिनमें** — ordinary joined spelling, with precise owners for जिन and में. |
| 34:30 | पीछे नहीं हट सकोगे | **पीछे नहीं रह सकोगे** — makes the appointed time's lack of delay clear. |
| 34:40 | जिस दिन उन सबको इकट्ठा करेगा | **जिस दिन वह उन सबको इकट्ठा करेगा** — restores the verb's subject. |
| 34:50 | बस अपने ही नुकसान के लिए भटकूँगा | **भटकने से बस मेरा ही नुकसान होगा** — expresses adverse consequence without making harm the purpose. |
| 35:15 | और अल्लाह ही बेनियाज़, हर तारीफ़ के लायक़ है | **और अल्लाह को किसी की ज़रूरत नहीं। वही हर तारीफ़ के लायक़ है।** — explains self-sufficiency in ordinary Hindi and preserves the pronoun's owner. |
| 35:18 | चाहे क़रीबी रिश्तेदार ही हो | **चाहे नज़दीकी रिश्ते वाला ही हो** — preserves the distinction between relationship and its possessor. |
| 35:21 | जलती गर्मी | **तपती गर्मी** — natural Hindi for the contrast with shade. |
| 35:40 | धोखे का वादा देता है | **धोखे का वादा करता है** — correct Hindi verb construction. |
| 36:9 | और उनके आगे एक दीवार और उनके पीछे एक दीवार हमने कर दी | **और हमने उनके आगे एक दीवार और उनके पीछे एक दीवार खड़ी कर दी** — natural order and a complete barrier-making expression. |

The full before/after source rows are authenticated by `reviewed-inputs.json`.
All other main paragraphs in this para remain unchanged. Source rows outside
this para, including **33:1–30 and 36:28–83**, retain their accepted current-main
line bytes. The newly accepted Para21 owns33:1–30; our reviewed33:31–73 rows
remain unchanged.

## Precise word cards and both selection directions

### Shared subjects, objects and case markers

Hindi often states a subject or case marker once where Arabic repeats it. The
review adds only the exact shared Hindi contribution, preserving separate
Arabic word identities and the Hindi fragment's explicit primary owner.

For example, in **36:12**, the single Hindi **हम** expresses `إنا`, `نحن` and
`نحيي`. Each relevant Arabic word now selects that exact shared subject together
with its own contribution. **ही** remains with `نحن`, and **बेशक** remains with
`إنا`. A Hindi tap on **हम** selects its explicit primary word `نحن`; it does
not unpredictably choose a neighbour or combine unrelated Arabic words.

Other examples include:

- **34:16:** the replacing verb shares **हमने** and **उनके**, excluding the
  neighbouring **दो बाग़**.
- **34:22:** the resumed **उन्हें** belongs to the relative pronoun, while the
  imperative owns **पुकारो**. The imperative has no object suffix to justify
  assigning the pronoun to it.
- **35:40:** only **ज़ालिमों** is shared with the suffix in `بعضهم`; **में से
  एक** belongs to that partitive expression.
- **36:10:** both warning verbs share **तुम उन्हें चेतावनी**, while each
  occurrence of **दो** and the negation retain their own owners.
- **33:49, 33:61, 33:68 and 33:71:** cognate verbs and nouns share only the
  appropriate **विदा**, **क़त्ल**, **लानत** or **कामयाबी**, excluding the other
  verb endings and modifiers.

Repeated negatives and exception constructions also retain their contribution
when natural Hindi uses a single **नहीं**, **बस** or **हर**. The literal card
still explains the individual Arabic particle; the contextual card explains
its role in the complete Hindi sentence. In **35:24**, for example, the negative
and exception express **हर उम्मत**, without teaching that the particle मिन
always means हर.

Of the 200 changed effective cards, **121 standalone bases change**. These
include complete suffix meanings, more accurate noun/verb glosses and ordinary
Hindi wording. All 200 final base/context/note triples have independent fresh
fixture expectations.

### Six clause corrections

The reader now keeps the following independently reviewed ranges together:
**33:50, 34:10, 34:18, 35:37, 36:9 and 36:18**. A vocative remains with its
request, and a repeated subject's shared Hindi word remains inside the clause
that contains its contributing verbs. The complete authored and visible clause
inventories remain contiguous and cover every canonical word.

There are **203 authored clauses** and **383 visible runtime clauses** in the
final para. The additional visible splits are produced by the existing builder;
the executable builder logic and production reader Java are unchanged.

### Supplied Hindi and real continuations

Two contextual fragments previously pointed to inappropriate Arabic words:
**33:37 निकाह करने** and **33:53 कहने**. They are now visibly explained supplied
text with no invented local word target. A tap or hold on them must preserve the
current selection and cannot open a neighbouring card.

The three earlier supplied fragments remain active: **33:55 पर्दा न करने में**,
**34:12 वश में किया**, and **35:8 सही राह वाले जैसा हो सकता है**. These five
fragments contain **17 neutral lexical runs**.

The two instances of **बराबर** in **35:20 and 35:21** remain genuine
continuations to **35:19 word2**. They open that earlier comparison verb rather
than a local negative or noun. All quotation boundaries remain covered.

## What the automated checks establish

The source, expanded export and Android runtime pack are rebuilt through the
unchanged compilation logic and compared exactly. All **2,638 body cards** have
identical base/context/note values across the expanded and runtime layers; all
Arabic identities and the 12 opening identities remain canonical. There are
no grouped Arabic links within this para.

| Independent semantic assertions | Inherited | Fresh | Combined |
| --- | ---: | ---: | ---: |
| Exact Arabic-to-Hindi selections | 101 | 157 | 258 |
| Hindi-to-Arabic primary targets | 100 | 199 | 299 |
| Word-card base/context/note triples | 42 | 200 | 242 |
| Complete clause ranges | 16 | 6 | 22 |
| Earlier-ayah continuations | 2 | 0 | 2 |
| Neutral supplied fragments | 3 | 2 | 5 |
| Quotation cases | 9 | 0 | 9 |
| Total | **273** | **564** | **837** |

All 837 assertions pass. The current publication gate also passes all **15 gate tests**, including
the positive publication case and deliberate corruption controls and protects the accepted main files outside the explicit
change set. It checks the exact accepted predecessor and reviewed successors,
compilation parity, metadata, workflow routing, source boundaries, independent
fixtures and the six reading records.

The complete easy-Hindi structural validator passes all **6,229 authored
ayahs**, with the seven existing Fatiha ayahs retained. The content build and
seven Quran-gloss mapping tests also pass. All **111 easy-Hindi regression tests** also pass. The preceding dd3 focused native run
passed **32/32 methods**, with no failures, errors or skips and identical
before/after input hashes. It includes the full Para 22 traversal and the adjacent
Para 21 traversal at both widths, plus all nine incoming Para 20 paths, all nine incoming Para 24 paths and the accepted Para 29 continuation regression. Complete results are in `native-execution.json`
and `native-execution.md`. Its complete237-method CI also passed. The new
247-method integration is a separate full CI gate and is not inferred from
that earlier execution.

The final native harness preserves **all 243 inherited test methods** and adds four,
for **247 total**. The only changed inherited test body preserves the three
existing neutral cases and adds the two new cases. Its expected gesture count
rises from 112 to **136**. The new complete-clause test checks **152 boundary
taps** at 360/510 px in both starting layouts.

The exhaustive Para 22 traversal expects **5,462 local Hindi body targets plus
36 opening targets = 5,498**, along with the separately checked two continued
and 17 neutral runs. The previous local total 5,494 and all 169 before/after counts
remain in `native-count-transitions.json`. Six explained row deltas produce the
net change:33:37−2,33:53−1,34:40+1,35:15+4,35:18+1,36:9+1.

## Historical protection and reproducibility

No historical fixture, review or publication verifier was overwritten. Four
inherited literal expectations have exact, authenticated before/after
transitions in `inherited-fixture-transitions.json`; every other inherited
assertion remains unchanged and active. The fresh native overlay follows all
existing overlays and does not turn a previous reverse target into an exempt
neutral span.

The earlier Para 25 audit remains preserved verbatim in the manifest as
`priorJuzTwentyFiveFreshRereadAudit`. The newly accepted Para29 latest audit is
preserved as `priorJuzTwentyNineSecondReadingAudit`. The subsequently accepted
Para20 audit is preserved as `priorJuzTwentyFreshRereadAudit`. Its unchanged
publication gate and controls run on the authenticated 7200 snapshot. Its historical Para25 publication verifier runs
unchanged on the authenticated accepted 23dc snapshot, with its own earlier
snapshots retained. The new gate runs against the live checkout before and after
Hindi rebuilding and after content rebuilding, so rebuilding cannot hide stale
committed assets. The subsequently accepted Para24 audit is preserved as
`priorJuzTwentyFourMainTwentyIntegrationAudit`, while every earlier audit remains
intact. Its immutable publication gates run on the authenticated dd3 snapshot
with their complete inherited chain. Live semantic checks for Paras20,24,25,27
and29 continue on the current checkout through unchanged accepted code.
The preceding dd3 historical replay passed **72 scripted steps** (six outer
and 66 nested) across **eight authenticated snapshots**, including **315
successful control executions in 13 suites**, 12 Hindi builds and 12 complete
offline-content builds. These are execution counts; repeated inherited suites
are not represented as distinct new tests. The run took 443.224 seconds. All
631 captured current input hashes, all eight snapshots and all eight prior
evidence files remained unchanged. Its complete log SHA256 is
`6f6b41d6381de0147243df2f4588a67b0b885d7f401a8e01833e4218dd76c8b5`.

The newly accepted Para21 and Para26 audits remain preserved as
`priorJuzTwentyOneDeepReviewAudit` and `priorJuzTwentySixDeepReviewAudit`.
Their unchanged scoped semantic checks run against the live union, while their
complete sealed publication guards retain exact historical snapshots. The
accepted Para26 historical-replays matrix and two-worker native runner are
preserved; their complete current CI outcomes remain required before merge.

The final short ff publication replay passed all five commands and all61 unchanged
integration controls in53.104 seconds. All1,769 captured live inputs and12 prior
evidence files remained identical; the exact ff snapshot remained clean and was
authenticated before and after. This short replay excludes the two complete
parent workflows and native suite, which remain separate current CI jobs. Its
full log SHA256 is
`cab65a3acc77d41c719e260754df492a55e47bc68d74684c7889553b1745db27`.

Relative to accepted current main ff57365, the canonical Quran, original archived
translations, fonts and production reader implementation remain unchanged. This is an AI textual review with
automated native Android-view tests; no human scholarly certification or
physical-device session is claimed. Primary Arabic/translation references and
the reasoning for each ayah appear in the four surah reading reports.
