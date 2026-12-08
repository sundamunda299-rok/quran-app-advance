# Para 22 — independent second reading

Date: 2026-12-08. Reviewer role: `para22_second_review`.

## Scope and evidence

I independently read the canonical Arabic token, effective base meaning, effective
context meaning, and rendered Hindi ownership for every word in all 169 verses
below. I also read the source summaries, glossary/editorial notes and custom word
notes, then inspected the effective runtime notes for the idioms where a custom
note can override a glossary note. This was a linguistic and alignment review;
it does not itself claim that an emulator, Robolectric, lint, or build passed.
Those results belong in the lead review's test evidence.

The reviewed starting commit was
`452e5d322be2a7f0f904bad8ca4215003c4c2fe7`.

| Covered range | Verses | Canonical Arabic words | Baseline Hindi spans |
| --- | ---: | ---: | ---: |
| 33:31–73 | 43 | 768 | 886 |
| 34:1–54 | 54 | 883 | 984 |
| 35:1–45 | 45 | 775 | 875 |
| 36:1–27 | 27 | 212 | 247 |
| Total | 169 | 2,638 | 2,992 |

Inputs were `source-vault/easy-hindi/surah-033.json` through `surah-036.json`
and their expanded `data/easy-hindi/033.json` through `036.json` exports, limited
to the ranges above. Surah 33 before ayah 31 and Surah 36 after ayah 27 were not
part of this reading.

Baseline expanded-file SHA-256 values:

| File | SHA-256 |
| --- | --- |
| `033.json` | `1d8e05ecc3f880c804df4c58f0670ffeea8204fd2a8d8b09c218003a6d41c9d0` |
| `034.json` | `3ffeea3594f3a1d32cec80aaead481b7f29bee5f514a137730272f334723924a` |
| `035.json` | `54d01b798b91b5e25a0f3ddd1e4f4ff12a9eb60f1f50a5c33ecef89ecf93cd4b` |
| `036.json` | `d094f7ac2d58fa6704e49c4f46e382a3138736dcbe6df7cd78202325d979e551` |

## Reading ledger

Every range was read in order; the observations list findings and especially
important meanings checked, rather than pretending that every verse required
a rewrite.

| Range read | Observations |
| --- | --- |
| 33:31–40 | Women's address and pronoun suffixes; obedience; display/impurity; masculine/feminine pairs; marriage idiom and divorce context; the finality wording. Findings include 33:32 w15, 33:33 w6, 33:34 w2, 33:35 w13, and 33:37 idiom popups. |
| 33:41–54 | Cognate remembrance phrase; Allah/angels' differing uses of salat; 33:45–46 continuation; marriage permissions and relations; pre-consummation divorce; invitation etiquette; latent conjunction/case markers. Findings include 33:43 w3, 33:49 notes, 33:50/52 ownership idioms, 33:53 extra auxiliary sharing, 33:54 prefixed case ownership. |
| 33:55–73 | Hijab context from 33:53; salat; blame and slander; jilbab; conditional threat and continuation; resurrection/reward/punishment; leaders' dialogue; speech and its consequences; trust and responsibility. Findings include 33:55 implied Hindi, 33:56 w4, 33:60 w19 sharing, 33:68 verbal base meaning and missing continuation notes. |
| 34:1–15 | Praise/ownership; unseen knowledge; resurrection; Dawud and Sulaiman; armour-making; implied wind subjection; death and the staff; gardens. Findings include 34:11 reversed relative/verb ownership and 34:14 extra auxiliary sharing. |
| 34:16–30 | Flood and replacement vegetation; safe journeys; dispersion; Satan's lack of coercive authority; intercession; accounting; universal mission; appointed time. Findings include 34:19 a remote conjunction owner, 34:23 a remote answer-verb owner and 34:25 oversized relative-pronoun popups. |
| 34:31–42 | Leaders/followers dialogue; temporal idiom; wealth and reward; spending; angels' disavowal and judgment. Findings include 34:31 prefixed case ownership, 34:32 fused उससे, 34:33 redundant shared pronouns/auxiliary, 34:40–41 auxiliary sharing, 34:41 مِن دُونهم, and 34:42 dative-relative ownership. |
| 34:43–54 | Three denial statements; earlier communities; reflection and warning; creation/return interpretation; distant attainment and previous disbelief; final restriction. Findings include 34:43 auxiliary sharing, 34:45 fused pronouns, 34:46 temporal-idiom popup, and 34:54 a relative pronoun absorbing adjacent words. |
| 35:1–15 | Creation and angels; mercy; deception; rhetorical ellipsis; resurrection; honour and good deeds; life/age; two bodies of water; dependence on Allah. Findings include 35:8 the supplied answer, 35:10 auxiliary sharing and 35:13 مِن دونه ownership. |
| 35:16–30 | Replacement creation; individual responsibility; blindness/light/shade/life comparisons; warning; varied colours; knowledgeable servants; unfailing trade metaphor. Confirmed correct subject/object in 35:28. Findings include 35:20–21 missing cross-verse verb ownership, 35:22 relative-pronoun popup, 35:24 restrictive logic and 35:29 oversized relative popup. |
| 35:31–45 | Revelation confirming earlier scripture; three groups; gardens and praise; punishment; pleading and sufficient lifetime; knowledge; successors; evidence; holding the heavens/earth; oath and arrogance; respite. Findings include 35:31 oversized relative popup, 35:41 prevention construction, 35:44 auxiliary ownership and 35:45 omitted possessive base meaning. |
| 36:1–14 | Separate opening letters; oath and response; mission and revelation; hardened denial; barriers; warning; records and continuing effects; messengers and reinforcement. Opening letters retained without inventing a meaning. Continuations and supplied referents checked. |
| 36:15–27 | Messengers' replies; superstition and threat; the city man's exhortation; worship and failed intercession; conditional consequence; faith; paradise and wish. Findings include 36:19 supplied threat verb, 36:21 oversized relative popup, 36:23 مِن دونه, and 36:26–27 punctuation/continuation. |

## Findings sent to the lead

The following describe the **starting data**, not a claim that each finding is
still present after implementation. The lead owns the source, generated data,
production reader and semantic fixture files. This reviewer did not edit those
files; the separately assigned native harness enhancements are described below.

### Wrong or oversized word meanings

| Reference / word | Starting problem | Recommended correction |
| --- | --- | --- |
| 33:32 w15 `قلبه` | Base `दिल` omits the possessive suffix. | Base `उसका दिल`; explain the distributed Hindi `जिसके दिल`. |
| 33:34 w2 `ما` | Context `जो पढ़ा जाता है` includes w3's verb. | Restrict to `जो / उसे`; retain the verb on w3. |
| 33:35 w13 | Feminine plural has masculine base `झुकने वाले`. | Feminine base, including the conjunction where appropriate. |
| 33:37 w27/30/42/44 | Main Hindi correctly uses the marriage-ending idiom, but popup contexts remain literal completion/need. | Retain literal bases; put the contextual divorce idiom in context meanings and explain it in notes. |
| 33:43 w3 | Owns both mercy and angels' prayer, while context names only mercy. | Context/note must cover the two coordinated uses without confusing their subjects. |
| 33:56 w4 | Context includes `नबी पर`, belonging to w5/w6. | Keep the verb's own context; explain divine mercy and angels/believers' prayer separately. |
| 33:68 w6 | Base `और उन पर कर` omits the verb's curse meaning. | Restore the lexical verb `लानत कर`; explain the cognate noun separately. |
| 34:11 w10/w11 | `بما` owns `कामों को`, while `تعملون` owns only `तुम्हारे`. | Use an explicit relative construction: `जो कुछ तुम करते हो...` with correct ownership. |
| 34:25 w4/w8 | Relative/preposition contexts swallow the following action. | `जो / उसके बारे में`, keeping each verb's meaning independent. |
| 34:46 w22 | `सज़ा आने से` includes w23's punishment noun. | Restrict the temporal-idiom context to this word's contribution. |
| 34:54 w4 | Base/context include `और...बीच` and `वे चाहते हैं`, belonging to w3/w5. | Relative-only base/context, such as `जो / जिसे` and `जिसे / उसके`. |
| 35:22 w14 | Context `जो क़ब्रों में हैं` includes w15/w16. | `जो / उन्हें`; explain the complete phrase in a note. |
| 35:29 w9 | Context `हमारी दी हुई रोज़ी में से` includes w10. | `जो / उसमें से`. |
| 35:31 w9 | Context `पहले की किताबों की` includes the following temporal idiom. | `जो / उसकी`; explain previous scripture in the phrase note. |
| 35:45 w10 | Base `की सतह` omits the Arabic possessive pronoun. | Base `उसकी सतह`, context `ज़मीन की सतह`. |
| 36:21 w2 | Context includes following negation, asking verb, and payment. | Relative-only context `उनके / जो`. |

### Incorrect extra ownership and exact Hindi case markers

| Reference | Starting problem / required distinction |
| --- | --- |
| 33:33 w5/w6 | Cognate display noun highlights only `जैसा` while the verb owns the whole display phrase. Review distribution so `تبرج` is not taught as the bare word `जैसा`. |
| 33:40 w15/w16; 33:54 w9/w10 | Hindi `को` is on the thing noun, although Arabic `بـ` is on `بكل`. Separate the case-marker span and attach it to the prefixed word. |
| 33:53 w29/w30 | `था` belongs to `كان`; w30 already owns `तकलीफ़ देता` and should not additionally acquire that auxiliary. |
| 33:53 w48/w49 | Shared final `के लिए` must preserve the earlier prefixed `لقلوبكم` without making the whole second noun a shared highlight. |
| 33:60 w15/w18/w19 | The restrictive `ही` arises from negation+exception. w19 already owns `बहुत थोड़े समय तक` and should not be an extra shared owner of `ही`. |
| 34:9 w27/w28 | `के लिए` belongs to prefixed `لكل`, not only to the following `عبد`. |
| 34:14 w20/w21 | `होते` belongs to `كانوا`; the `जानते` verb has its own span. |
| 34:19 w10/w19 | Final inserted `और` between patient/grateful adjectives incorrectly links to the much earlier dispersal verb. Attach locally to the grateful adjective and explain Hindi coordination. |
| 34:19 w11/w12 | `كل ممزق` shares `पूरी तरह`; an explicit total-dispersion rendering can provide separate truthful word targets. |
| 34:23 w16/w19 | Answer `हक़ कहा` reuses the question's earlier `قال` as owner of the answer's `कहा`. A one-word `हक़`/`सच` answer avoids the invented long-distance link. |
| 34:31 w6/w7 | `पर` belongs to prefixed `بهذا`, not the unprefixed Quran noun. |
| 34:32 w8/w9 | Split fused `उससे` into `उस` (the anaphoric guidance noun) and `से` (`عن`). |
| 34:33 w32/w33/w34 | Separate relative `जो / उसके`, auxiliary `वे / थे`, and lexical verb `काम / करते`; remove extra shared owners. |
| 34:40 w9/w10; 34:41 w8/w9; 34:43 w15/w16 | Repeated verbs acquire auxiliaries already assigned to `كان/كانوا`. Keep auxiliary and lexical action separate. |
| 34:41 w5/w6; 35:13 w23/w24; 36:23 w2/w3 | `من دون` currently makes `من` own `सिवा`/`बजाय` while `دون` owns only the pronoun. Preserve the idiom but distribute `उस/उन ... सिवा/बजाय` to `دون` and the Hindi connective `के` to `من`. |
| 34:42 w9/w10 | Dative `उनसे` is on the speaking verb although it comes from `للذين`; move it to the relative/preposition word. |
| 34:45 w6/w8 | Split `ये उसके` into subject and relative-resumptive spans instead of sharing the whole fragment. |
| 35:10 w2/w3 | `हो` is a `كان` auxiliary, not an extra fragment of `يريد`. |
| 35:24 w6/w7/w9 | Universal `हर` comes from the combined negative/any/exception construction. If this rendering is retained, include the negative particle in its documented logical ownership. |
| 35:25 w10/w11/w12 | Coordinated `लेकर` expresses all three prefixed `بـ` words. Share only the connective fragment where needed, not the entire final noun. |
| 35:44 w12/w13 | `थे` is attached to the comparative `أشد`; it should belong to `وكانوا`. |

### Ellipsis, continuing verses and notes

* **34:12:** `वश में किया` translates the understood but unprinted verb in
  `ولسليمان الريح`. It should be a documented neutral contextual fragment, not
  falsely owned by Sulaiman or wind. The natural Hindi may stay.
* **33:55:** `पर्दा न करने में` is supplied from the context of **33:53**. It has
  no local Arabic noun/verb to own it. `في` can own the genuine connective
  `के मामले में`/`के सामने`; the supplied explanation needs neutral treatment.
  The old glossary's vague `पिछली आयत` should cite 33:53 explicitly.
* **35:8:** `सही राह वाले जैसा हो सकता है?` supplies the omitted comparison in
  the rhetorical question. It should not all be a lexical meaning of `أفمن`.
* **35:20–21:** the supplied Hindi `बराबर` has an explicit antecedent
  `يستوي`, **35:19 w2**. A supported cross-verse continuation target is more
  precise than attaching it to the two negations. The lead proposed
  `[0, "बराबर ", "Q:35:19:W:2"]`; I agree, with tap/hold/navigation tests.
* **36:19:** `धमकाते हो` fills in the rhetorical question from the preceding
  threat. It is not the meaning of `أئن`; preserve it as documented contextual
  ellipsis or retain the shorter elliptical question.
* **36:26–27:** `काश मेरी क़ौम जानती` continues with `कि...` in the next verse.
  A full-stop-only presentation should be replaced by a clear continuation
  punctuation/note.
* **35:41:** the Hindi prevention construction `हट न जाएँ` expresses the
  whole `يمسك ... أن تزولا` relationship. Do not remove `न` just because the
  individual verb is positive; explain the construction.
* **33:49:** custom boilerplate masks the useful glossary explanations of
  marital contact and `इद्दत`. Put explicit explanations in effective word
  notes; ordinary touching is not the intended meaning here.
* **34:11 / 34:33:** glossary keys `ज़िरहें` and `तौक़` no longer match the
  active glosses `पूरे शरीर को ढकने वाले कवच` and `लोहे के पट्टे`. Direct word
  notes prevent these explanations from disappearing silently.
* **34:23:** custom word notes mask the intercession-permission glossary;
  retain a clear, effective explanation.
* Stale notes still claim `marker 0` for already-linked words at 33:37,
  33:53, 34:5, 34:14, 34:21, 34:38 and 35:12. Update implementation-specific
  notes to match the resulting data.

Continuations checked or recommended for explicit notes:

| Range | Relation |
| --- | --- |
| 33:38–39 | The messengers described in the second verse continue the prior account. |
| 33:45–46 | Further predicates of the Prophet's sending. |
| 33:60–61 | Conditional threat and its continued consequence; existing 33:61 note is sound. |
| 33:64–65 | Punishment and remaining in it. |
| 33:67–68 | One continuous plea in direct speech. |
| 33:70–71 | Right speech followed by its promised consequence. |
| 33:72–73 | Trust/responsibility followed by the stated outcome. |
| 34:3–4 | Resurrection/accounting followed by the purpose of reward. |
| 34:10–11 | Dawud's favour and the instruction beginning `أن`. |
| 34:12–13 | Jinn work and its concrete examples. |
| 34:51–54 | Capture, belated belief, earlier denial, and barred attainment. |
| 35:19–22 | Linked comparisons; the omitted comparison verb in 20/21 comes from 19. |
| 35:29–30 | Unfailing trade metaphor followed by full reward. |
| 35:32–33 | Inheritance/favour followed by gardens. |
| 35:34–35 | One continuous declaration of praise. |
| 35:42–43 | Increased aversion followed by arrogance and evil plotting as its cause. |
| 36:2–4 | Oath, answer, and straight-path description. |
| 36:5–6 | Revelation and the purpose of warning. |
| 36:13–14 | The settlement example and its two/three messengers. |
| 36:16–17 | The messengers' reply and duty. |
| 36:20–21 | The man's command and its description of whom to follow. |
| 36:23–24 | Taking other gods and the conditional consequence. |
| 36:26–27 | Wish that his people knew, completed by forgiveness and honour. |

## Primary source spot checks

The complete word-by-word pass used the repository's canonical Arabic. External
checks were targeted corroboration of scope and the important linguistic issues;
this is not a claim that every third-party page was separately read.

* [Quran.com — Juz 22](https://quran.com/juz/22?translations=227): start 33:31.
* [Quran.com — Ya-Sin 36:27](https://quran.com/ya-sin/27?translations=49):
  marks Juz 22 and shows the 36:26–27 continuing sentence.
* [Quranic Arabic Corpus — 34:11](https://corpus.quran.com/wordbyword.jsp?chapter=34&verse=11):
  separates preposition/relative `بما` from the actual doing verb `تعملون`.
* [Quranic Arabic Corpus — 34:18–19](https://corpus.quran.com/wordbyword.jsp?chapter=34&verse=19):
  separates totality/dispersion and identifies the two closing adjectives;
  no conjunction from the earlier dispersal verb belongs to the final pair.
* [Quran.com — Fatir 35:28](https://quran.com/fatir/28) and
  [Quranic Arabic Corpus — 35:28](https://corpus.quran.com/translation.jsp?chapter=35&verse=28):
  knowledgeable servants are the ones who fear Allah; the app's role assignment
  here is correct.
* [Quranic Arabic Corpus — 36:23–26](https://corpus.quran.com/wordbyword.jsp?chapter=36&verse=26):
  corroborates the conditional consequence and the unfinished wish in 36:26.

I deliberately did not overwrite a legitimate documented interpretive choice in
34:49: the source distinguishes its Jalandhari-based creation/return rendering
from Ibn Kathir's preferred explanation. Likewise, Arabic letters, scriptural
names, and sensitive historical/marital contexts were not replaced with invented
details.

## Implementation recheck

After the lead regenerated the data, I reread every newly authored word override
and clause-note addition, then inspected the changed high-risk Hindi ownership
sequences. All 117 changed word overrides matched their effective expanded
base/context/note fields exactly. The 109 changed source rows were confined to
Para 22. Canonical Arabic token identities and text were unchanged.

The recheck accepted the separate relative/action/auxiliary meanings, the split
34:19 and 34:46 idioms, local ownership of 34:19's final conjunction, 34:23's
short answer, the three genuine ellipses, and the exact 35:19 source for the two
continued comparisons. It also caught and corrected `हर चीज़ को` to `हर एक को`
at 33:40/54, separated `लोगों` from `ग़ुलाम` at 33:55, and accepted the final
nominative `मर्द` / `औरतें` popup forms at 33:35. The optional word-order
suggestion for 34:11 was not a meaning defect; the lead retained its grammatical
existing order. The final brief 36:19 question and the 36:14–27 quotation and
continuation punctuation preserve the respective speakers.

I separately extended `native-reader/ReaderHitTest.java`. Para 22 now requires
one Arabic token per link, exhaustive Hindi traversal in collapsed and expanded
layouts, and every Arabic target from both an empty selection and a different
selected word. The only new neutral exceptions are the three exact reviewed
phrases, with no owners or continuation target and with explicit explanatory
clause notes. Both repeated comparison fragments must navigate to
`Q:35:19:W:2`; they cannot highlight a local negation.

The final focused native run used Java 17, Robolectric 4.16.1's native graphics,
and the actual Android API 35 runtime at **360 px and 510 px**. All eight selected
test methods passed, with zero failures, errors or skipped tests:

| Check | Observed coverage |
| --- | --- |
| Exhaustive Para 22 traversal | 169 ayahs; 2,638 Arabic body targets and 12 opening targets at each width |
| Every local Hindi target | 5,494 targets at each width, each tested in both collapsed and expanded layouts |
| Arabic selection state | All 2,650 Arabic targets also tested from a different selected word at each width |
| Independently authored literal selections | 101 cases at each width |
| Independently authored reverse selections | 100 cases; 400 fresh tap/hold checks at each width, covering both layouts |
| Independently authored visible meanings/notes | 41 cases in the eight-method run; all 42 cases separately rerun after the final 35:41 note addition |
| Exact neutral contextual words | 112 tap/hold checks across both widths and layouts |
| Cross-verse comparison links | 16 exact-source tap/hold navigation-request checks, plus independent selection of the source word |
| Existing Para 21/22 regressions | Original boundary and literal cases, plus the complete Para 21 traversal, remained passing |

The fixed local-Hindi count changed from 5,510 to 5,494 after the reviewed
wording/ownership changes; the exact count assertion remains enabled. The first
fixture run correctly rejected stale 33:35 grammatical forms/anchors. The lead
corrected those independent expectations and the two popup contexts, then all
eight methods were rerun successfully. A final explanatory note at 35:41 now
distinguishes the positive lexical verb `تَزُولَا` from the whole prevention
construction, and its context matches `वे अपनी जगह से हट न जाएँ`. I reread this
addition and then reran the complete note method: all 42 note cases passed at both
widths, with zero failures, errors or skips. No old literal oracle was weakened or
deleted. The focused results are recorded in the execution transcript and the lead's
full-gate evidence; it is not a physical-device or Android Virtual Device claim.

Final rechecked expanded-file SHA-256 values:

| File | SHA-256 |
| --- | --- |
| `033.json` | `90109d6bd6c4184df02f517bfbcb4f695e1ba71eae07f67e3384ee904e545a80` |
| `034.json` | `0ca22628c3bdde481b94c883827411a2ec6caabf2c2edb1f26bb0bb381e7daef` |
| `035.json` | `6a593161225c345823f1a89748a615ca5ce43c2d59e12c437e8fe88d1dbfcfdd` |
| `036.json` | `24d51004df79b0fefb0c4252bed2af4eda48f25a79f312046e1dc7bd8a7a6e67` |

The lead remains responsible for the complete repository tests, lint/build,
final input manifest and publication. This second-reading result does not
substitute a focused subset for those gates.
