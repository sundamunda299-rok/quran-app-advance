# Para 11 complete word review — edition 1.3.47

## Scope and method

This audit covers **9:93–129, all of Surah 10, and 11:1–5**: **151 verses, 2,657 Arabic body words and eight opening words**. Three AI reviewers divided the first reading into ranges, then rotated assignments for a complete independent second reading. Each verse received both readings, including its Arabic words, full Hindi paragraph, summary, individual base/context meanings, explanatory notes, Hindi ownership segments and effective clause boundaries. Scripts displayed and validated the material; they did not supply automated semantic-reading credit. See [scope.json](scope.json) and [reading-ledger.json](reading-ledger.json).

The final change inventory records **134 source rows changed, 20 full Hindi paragraphs revised and 384 word cards corrected**. Many changes concern individual meanings, notes or linking without rewriting the paragraph. The resulting reader data contains **387 clauses** and **27 genuine two-word phrase groups**, each retaining individual Arabic word cards. [change-inventory.json](change-inventory.json) lists the affected references and fields.

## Meaning and Hindi ownership corrections

The review follows the Arabic source while allowing ordinary Hindi sentence order. A supplied Hindi case marker, pronoun or auxiliary needs a defensible grammatical owner; attaching it to the nearest displayed word is insufficient. Representative corrections include:

| Area | Actual correction |
|---|---|
| Natural, fully linked sentences | **9:107** now expresses the mosque’s purposes in one sentence, removing repeated unowned pronouns. **11:1** presents one connected description of the book, with both divine attributes linked. |
| Compositional words | **10:4** uses **खौलते पानी / का / पेय** for the boiling-water noun, **مِنْ**, and drink noun respectively. The previous combined selection hid the preposition inside its neighbour’s meaning; the card explains पेय as पीने की चीज़. |
| Pronouns and particles | In **10:34–35**, joined **उनमें** has separate owners for **उन** and **में**. In **10:12**, conditional **तो** and comparative **ऐसे** belong to their condition/comparison particles. |
| Auxiliaries and emphasis | In **10:28**, tapping the worship verb no longer includes neighbouring **थे**. In **9:125**, **ही** belongs to the circumstantial **की हालत में ही**, while the death verb selects its own action. |
| Possession and shared grammar | **9:111–112, 9:120 and 9:129** distinguish the possessor’s Hindi case marker from the possessed noun. The single **को** following “आसमानों और ज़मीन” in **10:3** legitimately serves both coordinated objects. |
| Missing or misleading meaning | **10:61** restores a speck’s **weight**, rather than only its size. **10:79** uses the human-expertise meaning **माहिर** for the magician. **10:92** explains recovery of Pharaoh’s body without implying that he survived or that a particular surviving mummy has been identified. |

Native card checks exposed **31 stale compact-runtime contexts across 23 Yunus verses**, despite correct reviewed source/export cards. The accepted source correction synchronizes those glosses with the reviewed contexts, preserving paragraphs and ownership. Comparing every runtime card with its reviewed export is now an explicit verification requirement; the native word-card and reverse-target rechecks passed after this correction (see execution evidence below).

The retained phrase groups reflect genuine combined constructions, such as **مِنْ دُونِ**. Their cards distinguish each word’s base meaning from the expression’s contextual result. Shared Hindi text remains possible where Arabic grammar warrants it; independently authored expectations define the precise selected characters and the primary owner used by reverse taps.

## Clauses, continuing speech and interpretive notes

Dependent units remain together where automatic sentence splitting obscured their relationship. **9:118** keeps the “यहाँ तक कि जब…” situation through its result. **10:22** joins the voyage condition to the storm and surrounding danger; its notes identify the storm’s arrival as the conditional turn and the following prayer as the response to that danger. **10:23** retains the vocative with its address, **10:53** the oath with its assertion, and **10:55** each attention call with its statement.

Notes also explain continuations across verse boundaries: the qualities in **9:112** describe the believers of **9:111**; **9:118** continues the preceding mercy/repentance construction; the partners’ speech spans **10:28–29**; Noah’s speech spans **10:71–72**; and **11:2–3** continue the book’s message introduced in **11:1**.

Interpretive choices are visible. **9:112** retains the established fasting interpretation of **السائحون** while showing its travel-related base. **9:122** explains the selected learning-party interpretation and acknowledges the alternative reading. **10:87** restores the dual address to Moses and his brother, distinguishes the lexical direction sense of **قبلة** from the selected places-of-prayer rendering, and adds no unstated compass direction.

## Evidence and final identities

The expectations comprise **225 literal-selection, 201 reverse-owner, 181 word-card and five clause cases**. [fixture-provenance.json](fixture-provenance.json) records independently authored inputs and exact duplicate removal. Native traversal defines **5,889 Hindi lexical tap targets per width and layout**, covering the requested **360 px and 510 px** configurations. These are coverage counts; successful execution, lint and build results must be established by the accompanying run reports.

The [readings](readings/) receipts bind each reviewer’s specific assessment to the final canonical source-row SHA-256. Changed rows were reread and accepted after peer corrections, including the final supplemental changes. Original proposals, reading identities and decisions remain in [reading-history.json.gz](reading-history.json.gz). Unchanged rows retain their original reading provenance rather than being falsely described as newly reread. Hashes establish which material was reviewed; they do not prove semantic correctness or substitute for reading.

The work began at `a1c497da`; a separately published Para 13 update at `c7a9bd65` was preserved. [upstream-preservation.json](upstream-preservation.json) records exact upstream content for Surahs 12–14 and the retained follow-up receipt. Shared manifests incorporate both content sets. This preservation earns no new Para 13 semantic-reading credit. Before final publication, Para 14 PR #145 also advanced main to `3a692323`. [upstream-para14-preservation.json](upstream-para14-preservation.json) pins its six Surah 15/16 content files, original follow-up receipt, exact review metadata and all 157 upstream native methods. Edition 1.3.47 preserves those published bytes alongside the unchanged, twice-reviewed Para 11 content; this integration adds no semantic-reading credit.

## Consulted references and limits

Primary text, grammatical annotation and classical commentary were consulted where needed, including:

- [Quranic Arabic Corpus, 10:4](https://corpus.quran.com/wordbyword.jsp?chapter=10&verse=4): drink, material relation and boiling water.
- [Corpus grammar, 10:22](https://corpus.quran.com/grammar.jsp?chapter=10&verse=22) and [Arabic grammatical analysis](https://quranpedia.net/e3rab/yunus/22): voyage, storm and prayer relationships.
- [Corpus, 10:61 word 26](https://corpus.quran.com/wordmorphology.jsp?location=(10:61:26)): weight meaning.
- [Corpus, 10:87](https://corpus.quran.com/wordbyword.jsp?chapter=10&verse=87): dual/plural/singular addressees.
- [Al-Tabari, 9:112](https://quran.ksu.edu.sa/tafseer/tabary/sura9-aya112.html) and [comparison translations, 9:122](https://corpus.quran.com/translation.jsp?chapter=9&verse=122): documented interpretive choices.

These are two complete **AI editorial readings**, not certification by a human Arabic/Hindi scholar. Interpretive diversity remains explicitly acknowledged. Android coverage uses **API 35 native-graphics Robolectric simulation**; it does not constitute a physical-device or Android Emulator run. Semantic review, test coverage and successful execution are separate claims, with execution outcomes reported from their actual evidence.

## Execution evidence and regression gates

The retained baseline distinguishes the previous test coverage from the stronger
checks added here. The original two focused reader methods passed on the starting
content. Requiring a link for every Hindi lexical fragment then failed at **9:107**
on the unlinked text `। वे `. Both reports are retained under
[tests/baseline](tests/baseline/).

After the two complete readings, the six-method focused run passed the full
Para 11/12 traversal at both widths, the older Para 11 literal cases, the new
225 literal cases and both Bismillah openings. It also correctly exposed the
stale compact contexts and the 11:1 fixture locator crossing an expanded clause
boundary. The failed run remains under
[tests/pre-final-runtime-fix](tests/pre-final-runtime-fix/).

The corrected recheck passed both affected methods: **181 visible individual
base/context/note cases** and **201 independent reverse-owner cases** at each
width. The latter performed **948 fresh tap/hold checks per width** across
collapsed and expanded layouts. See [tests/focused-recheck](tests/focused-recheck/).
Only the 11:1 locator changed to remain inside its clause; its `यह` target,
word-2 primary owner and all native interaction assertions stayed intact.
[native-fixture-adjustments.json](native-fixture-adjustments.json) records that
exact change.

The broader native run also exposed four legacy phrase expectations that still
included an adjacent auxiliary or the superseded 10:35 wording. The two readers
rechecked the Arabic and retained the method's exact selected-character equality.
Four expectations were corrected and twelve adjacent-word guards added; for the
9:94/105 predicates, only the shared subject overlaps between the action and
auxiliary selections. See [legacy-oracle-reconciliation.json](legacy-oracle-reconciliation.json)
and the preserved [failed batch](tests/legacy-oracle-failure/).

Before the Para 14 integration, local content checks and all four Android phases passed on the 160-method candidate: Debug APK,
Release APK, core/app lint and Release AAB. The reconciled legacy reader method
also passed its 46 exact cases at both widths. The 17 content/check commands,
build tasks, exit codes and compressed exact logs are recorded in
[tests/final-local/results.json](tests/final-local/results.json). A final Para 11
gate recheck binds the post-reconciliation harness to the unchanged reviewed
content. These reports describe the earlier candidate and are retained unchanged. Its restarted complete local native run was stopped after 115 passing methods when main advanced; an interrupted run is not a complete-suite pass. The integrated 161-method candidate requires a fresh complete run below.

The final workflow must pass all **161 distinct native methods**, all Hindi
validation and prior-audit gates, offline Quran/Hadith checks, Debug and Release
APK builds, core/app lint, and the Release AAB build. The native runner uses
47 bounded batches with fresh JVMs, rejects failed/skipped/missing/duplicate or
recovered-flaky methods, and verifies that its input hashes did not change during
execution. The pull request's exact-head **Verify offline content** run and its
`native-reader-verification` artifact provide the complete execution receipt.
Merge is gated on both full workflow jobs succeeding on that candidate.

`verify.py` additionally checks all **2,657 runtime cards** against the reviewed
expanded base/context/note values, exact independent selection/owner fixtures,
clause-local reverse anchors, all final reading identities, complete scope and
zero unlinked lexical fragments. `test_retained_identity.py` has nine adversarial
controls: changed current bytes, out-of-scope source/runtime rows even after
refreshing the outer hash, changed archives/transitions, and extra/missing paths
must be rejected. The original Para 2 scope and receipts remain unchanged; a
pinned transition authenticates the new Para 11 content before supplying the
original bytes to that historical whole-file check. The separately preserved
Para 13 and Para 14 content still have their separate exact upstream pins. Both historical follow-up chains are validated before the authenticated Para 11 baseline bytes are returned for shared metadata.
