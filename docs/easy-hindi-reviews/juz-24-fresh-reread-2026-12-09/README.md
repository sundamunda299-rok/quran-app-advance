# Para 24 — fresh Arabic, Hindi and tap review

Date: 2026-12-09. Accepted starting commit: `23dc4622397386c1f2b3b559bd116190f7648ad6`.

This review covers **39:32–75, 40:1–85 and 41:1–46**. Every ayah in that range received a fresh Arabic/Hindi reading, an inspection of its clause boundaries and word cards, and a trace of the Arabic-to-Hindi and Hindi-to-Arabic owners. The lead reader independently reread the entire range. An additional reader cross-reviewed the integrated corrections.

## Scope and evidence

| Range | Ayahs | Arabic body words | Rendered clauses | Final Hindi fragments |
| --- | ---: | ---: | ---: | ---: |
| 39:32–75, Az-Zumar | 44 | 651 | 100 | 781 |
| 40:1–85, Ghafir | 85 | 1,219 | 190 | 1,452 |
| 41:1–46, Fussilat | 46 | 650 | 99 | 790 |
| **Total** | **175** | **2,520** | **389** | **3,023** |

The two opening basmalas add **8 independently selectable Arabic words**. A Hindi fragment is an authored selection segment; it can contain more than one visible Hindi word. Splitting a segment to isolate a pronoun or case marker increases the fragment count without adding text to the ayah.

The canonical Arabic, production Java selection code and content outside this para are preserved. In particular, **39:1–31 and 41:47–54** retain their accepted source and generated rows. The exact source successor of each corrected ayah is recorded in [changes.json](changes.json), including its complete predecessor and an explanation. [coverage.json](coverage.json) records the resulting counts and file hashes.

**82 ayahs have corrections; 93 retain their accepted content.** Only **16 main Hindi paragraphs** change. Most corrections concern precise selection ownership, complete standalone meanings, and explanations on word cards. These figures do not imply 82 mistranslated paragraphs.

## Main Hindi corrections

| Ayah | Correction and reason |
| --- | --- |
| 39:47 | Replaced the less familiar “गुमान भी न था” with “जिसके बारे में उन्होंने सोचा भी न था”; retained the unexpected disclosure and its negation. |
| 39:50 | Completed “कह चुके हैं” and the natural “जो वे कमाते थे, वह…” construction. The two relative clauses retain distinct referents. |
| 39:59 | Used “और तू … था” for `وَكُنتَ`; kept the earlier ergative “तूने” with denying and showing pride. |
| 39:62 | Repaired the Hindi collocations to “निगरानी रखने और देखभाल करने वाला”. |
| 39:68 | Completed the exception as “सिवा उनके जिन्हें अल्लाह चाहे”. The two trumpet events remain distinct. |
| 40:5 | Clarified the hostile plan against the messenger, preserving the explicit object “उसे” on the capture verb. |
| 40:7 | Used “जिन्होंने तौबा की और तेरे रास्ते को अपनाया” so both Hindi verbs agree with the relative subject. |
| 40:9 | Restored the explicit first addressee in the result: “तो तूने सच में उस पर रहम किया”. |
| 40:20 | Added the correlative “वे”, distinguishing those invoked from the people invoking them. |
| 40:35 | Used “की नज़र में” for the evaluation expressed by `عِندَ`, avoiding the misleading physical “के पास” construction. |
| 40:49 | Added the natural relative-clause answer “वे” and a clause comma. |
| 40:53 | Put “हमने” in natural subject-first Hindi order and shared only that subject between giving and making heirs. |
| 40:58 | Distinguished “जो ईमान लाए” from the ergative “जिन्होंने नेक काम किए” without changing the people described. |
| 40:66 | Replaced the awkward prohibition “मुझे रोका गया है कि … करूँ” with “मुझे … इबादत करने से मना किया गया है”. |
| 41:11 | Used “रुख़ किया” and “जबकि वह धुआँ था”, preserving the circumstantial clause and its reference to the sky. |
| 41:46 | Made the result of good and evil explicit in everyday Hindi: the benefit and harm return to the person acting. |

The review retains supported meanings and deliberate ellipses. Examples include the letters `حم`, the two deaths/two lives of 40:11, the repeated-day accounting in 41:9–12, and the unfinished warning construction in 41:41. No speculative meaning is assigned to the opening letters. The primary reading reports document these decisions ayah by ayah.

## Selection corrections

### Minimal shared Hindi

Arabic can express a subject or possessive suffix in several words while natural Hindi states it once. The shared list therefore contains only the Hindi that actually belongs to both words:

- **39:41:** “हमने” belongs to both `إِنَّا` and `أَنزَلْنَا`; “बेशक” remains with `إِنَّا`.
- **39:35:** the reward verb and reward noun share “बदला”; the possessive “उनका” stays with the reward noun.
- **40:8:** “उनके” is shared by fathers, spouses and descendants; their three nouns remain separate.
- **40:11:** both relevant verbs include the same addressee and object, so “तूने हमें” is shared; the two actions remain separate.
- **40:26, 40:66 and 39:64:** the controlled Hindi “मुझे … करने” construction retains the same person while keeping the surrounding commands, prohibition and worship/kill predicates on their own words.
- **40:77:** only “हम” is shared between the three first-person divine verbs. “उन्हें” remains on the warning verb; the alternatives do not exchange their objects.
- **41:20:** “उनके” and the appropriate conjunction are shared across the coordinated body parts. कान, आँखें and खालें retain their own Arabic identities.
- **41:39:** the two coordinated finite predicates share only “वह” and the final “है”.

### Correct relative referents and reverse taps

In **39:61**, “उन्हें” was previously attached to the saving verb, although that Arabic word contains no object suffix. It now belongs to the relative pronoun describing the people saved. Similar correlative subjects are reviewed separately from the lexical verbs in 39:50, 40:20, 40:30, 40:38 and 40:49.

Hindi reverse taps preserve an explicit single primary Arabic target. A shared Hindi pronoun is not permission to select unrelated neighboring Arabic words. Each Arabic owner can highlight its appropriate shared Hindi fragment; tapping that fragment in Hindi selects its independently reviewed primary owner. New reverse expectations protect this distinction, including boundaries and nearby unselected text.

Discontinuous word meanings use visible separators, such as “जिन्होंने ... उन्हें”, so the word card does not present separated Hindi pieces as an unnatural continuous phrase. Base meanings, contextual meanings and teacher notes are inspected separately.

## Independent reading records

- [Az-Zumar primary reading](primary-reading-zumar.json): 44 specific ayah observations, every body word and clause, proposed changes and retained interpretations.
- [Ghafir primary reading](primary-reading-ghafir.json): 85 specific ayah observations and the source comparisons actually performed.
- [Fussilat primary reading](primary-reading-fussilat.json): 46 specific ayah observations, mapping findings and interpretation cautions.
- [Lead second reading](root-reading.json): 175 distinct observations tied to the final word and clause inventory.
- [Effective card changes](word-card-changes.json): exact old/new base meanings, contextual meanings and notes, including changes introduced through compilation.

These records describe manual semantic reading. A script-generated inventory or a passing structural check is not counted as a semantic reading.

## Sources used

The accepted repository's [Tanzil Uthmani text](../../../source-vault/tanzil/quran-uthmani.txt) is the exact Arabic word inventory. External checks used [Quran.com Juz 24](https://quran.com/juz/24), [QuranEnc Hindi](https://quranenc.com/en/browse/hindi_omari/40), and the [Quranic Arabic Corpus](https://corpus.quran.com/wordbyword.jsp?chapter=40&verse=66) for wording, morphology and difficult constructions. The reading reports list URLs actually opened separately from useful per-ayah reference URLs.

Specific cross-checks include the [40:66 first-person passive and infinitive construction](https://corpus.quran.com/wordbyword.jsp?chapter=40&verse=66), the [41:11 circumstantial clause](https://corpus.quran.com/wordbyword.jsp?chapter=41&verse=11), and [41:46 parallel translations](https://corpus.quran.com/translation.jsp?chapter=41&verse=46). One Corpus annotation for 39:46 labels `تَحْكُمُ` as third-person feminine; the explicit preceding `أَنتَ` establishes the second-person masculine reading here. That annotation was not copied into the app.

## Regression and publication checks

The new verifier binds the reviewed source successors and reproduces the three runtime/export pairs exactly. It checks every body word and lexical Hindi target, all retained semantic expectations, the new independent expectations, and preservation of the surrounding paras. Negative controls exercise incorrect owners, changed meanings, forged source receipts, stale generated content and changes to retained tests.

Historical review files remain unchanged. Their old publication contracts are replayed on authenticated accepted Git snapshots; live semantic tests then run against this correction using explicit old-to-new fixture transitions. This allows a documented correction without silently rewriting its earlier evidence. The 223 inherited native test methods and 110 inherited Python tests remain present, and three native tests cover the fresh forward selections, reverse targets and complete word cards.

The native reader checks use the production Android code under **Robolectric, Android API 35, native graphics, 360 px and 510 px widths, and collapsed/expanded Hindi layouts**. They exercise rendered touch positions, selected Arabic identities, Hindi spans, detail cards and selection reset. These are emulator-runtime tests, not physical-phone tests. Human scholar review is not claimed.

[Validation receipt](validation.json): the 110 existing Python tests, 25 negative controls, five retained Para 24 native methods and three fresh native methods pass. The authenticated historical replay also passes all eight top-level commands and their earlier nested review chains. The fresh fixtures contain 179 exact forward cases, 256 reverse cases and 134 complete word-card cases. The native traversal checks all 2,528 Arabic targets and 5,335 Hindi targets, including the openings, at each width. Full native CI evidence is required before merging; its artifacts identify the tested commit.
