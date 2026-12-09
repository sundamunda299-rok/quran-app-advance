# Fresh Saba reading — Para 22 — 2026-12-09

## Actual scope and method

I read **34:1–54, all 54 ayahs and all 883 canonical body words** in the current checkout. For each ayah I read the full easy Hindi paragraph, teacher summary, every source clause and Hindi ownership span, every expanded Arabic token and all three effective card fields, then compared the paragraph with both archived QuranEnc Hindi Omari and English Saheeh translations. I traced Arabic-to-Hindi selection through primary/shared ownership and Hindi-to-Arabic selection through the primary owner. The opening formula is outside this assigned body-word audit and is handled by the parent task.

The first attempted print paired source and generated clauses, which have different boundaries. I discarded that incomplete view, rebuilt the reading packet with **every expanded clause independently**, and read contiguous packets 1–6, 7–12, 13–14, 15–18, 19–24, 25–30, 31–35, 36–42, 43–48 and 49–54. Where terminal output was truncated I fetched the missing blocks again. Existing historical conclusions were not used as evidence of a fresh reading.

Changed rows were reread after editing, including actual in-memory `enrich`, `refine`, and `expanded` output. This is textual review and data-model tap simulation, not a physical Android screen test. No global builder or generated asset was edited by this reviewer.

## Source checks

- Canonical Arabic coordinates: `source-vault/tanzil/quran-uthmani.txt`, through `validate_easy_hindi.canonical_words`.
- Every verse compared with checked-in `source-vault/translations/hindi_omari.json` and `english_saheeh.json`, chapter 34. These publisher snapshots were read, not modified.
- 34:7:10 passive verb **مُزِّقْتُمْ** includes disintegration, not just the Hindi auxiliary: [Quranic Arabic Corpus morphology](https://corpus.quran.com/wordmorphology.jsp?location=%2834%3A7%3A10%29).
- 34:19:10 **وَمَزَّقْنَاهُمْ** includes and, we, them, and the dispersing verb: [Quranic Arabic Corpus morphology](https://corpus.quran.com/wordmorphology.jsp?location=%2834%3A19%3A10%29).
- 34:48 has valid interpretive readings. The verse's sending-of-revelation explanation is retained rather than labelled wrong: [al-Tabari](https://quran.com/saba/48/tafsirs/ar-tafsir-al-tabari), [Ibn Kathir via King Saud University](https://quran.ksu.edu.sa/tafseer/katheer/sura34-aya48.html). The throwing truth against falsehood reading is also recorded: [al-Qurtubi](https://quran.ksu.edu.sa/tafseer/qortobi/sura34-aya48.html). These were checked live during this review.

## Concrete corrections

Thirty-four source ayah rows change. Four full paragraphs change: **34:18** joins `जिन में` to natural `जिनमें`; **34:30** changes temporal `पीछे ... हट सकोगे` to `पीछे ... रह सकोगे`; **34:40** restores the explicit subject `वह`; **34:50** removes the misleading purpose wording `अपने ही नुकसान के लिए भटकूँगा` and expresses the consequence: `भटकने से बस मेरा ही नुकसान होगा`.

Important mapping corrections:

| Ref / Arabic owner | Before | Accepted meaning and selection |
|---|---|---|
| 34:1 w3 `ٱلَّذِى` | Shared all of `उसी का है` | Share only `उसी`; possession `का है` remains w4 `لَهُۥ`. |
| 34:7 w10 `مُزِّقْتُمْ` | Only `हो चुके होगे` | Also shares `टुकड़े-टुकड़े` with w12. The verb's disintegration meaning is no longer lost. |
| 34:7 w13 `إِنَّكُمْ` | Only `तुम`, and base omitted emphasis | `तुम / ज़रूर`; `ज़रूर` is shared with the emphatic lam in w14. |
| 34:9 w7 `وَمَا` | `और` only | `और / जो`, with the one Hindi relative `जो` shared with w4. |
| 34:9 w28 `عَبْدٍ` | Card says `बंदे के लिए` though the selection correctly excludes the case marker | Base `बंदा`, context `बंदे`; `के लिए` belongs to w27. |
| 34:10 w6–9 | Runtime separates `ऐ पहाड़ो!` into w6-only clause | Complete command is one kept-together w6–9 clause. Other clauses remain w1–5 and w10–12. |
| 34:16 w14 `مِّن` | Shares whole `बेरी के पेड़ थे` | Shares only partitive `कुछ`; tree name remains w15. |
| 34:18 w7 `فِيهَا` | `में` without visible pronoun relationship | `जिन / में`, with only `जिन` shared with w5. |
| 34:19 w10 `وَمَزَّقْنَاهُمْ` | `और उन्हें / कर दिया` | Also shares exact `हमने` with w8 and `तितर-बितर` with w12. All Arabic words retain singleton IDs. |
| 34:34 w11 `بِمَا` | Hindi `उसका` wrongly bundled into w14 `كَافِرُونَ` | `जिस पैग़ाम / उसका` belongs to w11; w14 selects only `इनकार करते हैं`. |
| 34:35 w4 `أَمْوَالًا` | Final common `में` available only to the children noun | `माल / में`; only common `में` shared, and Hindi reverse primary remains w5. |
| 34:37 w6 `تُقَرِّبُكُمْ` | `तुम्हें / दिलाए` omits closeness | Also shares `नज़दीकी` with w8 `زُلْفَىٰ`. |
| 34:39 w14 `مِّن` | Selects noun `चीज़` | Selects only emphatic `भी`; `चीज़` remains w15. |
| 34:43 w14 `عَمَّا` | Card says only `जिनकी` | Card explicitly covers `जिनकी / उनसे`, retaining both existing correct spans. |
| 34:44 w7 `أَرْسَلْنَا` | `भेजा` drops its subject from selection | Shares only `हमने` with the preceding verb; `उन्हें` remains separate. |
| 34:47 w4 `مِّنْ` | Selects noun `बदला` | Selects only emphatic `भी`; `बदला` remains w5. |

Other corrections distinguish literal and contextual card meanings for negation plus exception (34:3, 28, 34, 42, 43, 46, 47), explain that `चश्मा` means a flowing spring in 34:12, give ordinary Hindi summaries in 34:11 and 52, clean awkward or misleading card notes in 34:1 and 32, explain pronouns and supplied context in 34:22, 40, 44, 45 and 46, and preserve the figurative meanings of `قذف` in 34:48 and 53. In 34:35 the `हम` notes now identify the unbelieving speakers instead of introducing an irrelevant Allah-specific usage.

## Per-ayah reading ledger

Every row below covers the verse's complete Arabic tokens, Hindi sentence, summary, card meanings/notes, clauses and both selection directions.

| Ayah | Fresh reading outcome |
|---|---|
| 34:1 | Praise, ownership, heavens/earth and hereafter distinguished. Share only उसी with the relative, move additive भी from locative फ़ी w13 to conjunction/pronoun वलहू w11, and remove duplicated है in the note. |
| 34:2 | Incoming/outgoing earth and descending/ascending heaven verbs remain distinct, as do the four relative phrases and two divine attributes. Retain. |
| 34:3 | Oath, arrival, unseen knowledge and tiny/large register scope read. Keep main sentence and continuation into 34:4. Both coordinated negatives w23/w27 and exception w29 share the positive universal हर चीज़; only w27 owns या. Cards explain the conversion rather than teaching या as the literal negative. |
| 34:4 | Reward purpose correctly continues 34:3. Belief, works, pardon and noble provision have independent owners. Retain. |
| 34:5 | Defiance reading supported. Keep supplied हमें on its contextual verb w5 and correct the stale editorial claim of owner zero. Align w9 context with actual की. |
| 34:6 | Knowledge recipients, revelation recipient/source, truth, guidance and both divine attributes correctly traced. Shared `अल्लाह के` stays local. Retain. |
| 34:7 | Disintegration verb, emphatic noun and totality read separately. Restore shared disintegration meaning and combined emphatic `ज़रूर`; make fragmented w14 card readable. |
| 34:8 | Quote is an opponents' charge followed by correction. Madness, hereafter unbelief, punishment and distant error are distinct. Retain. |
| 34:9 | Restore the second relative जो; share only हम from नशा with the two first-person consequence verbs w14/w18, leaving चाहें on w13. Remove misplaced के लिए from servant card. |
| 34:10 | David's bounty, mountain/bird command and softening iron verified. Preserve vocative with its command in one runtime clause. |
| 34:11 | Armor, links, correct measure, righteous action and seeing mapped correctly. Replace ungrammatical summary `पूरी ढकने वाली ज़िरहें` with clear whole-body armor description. |
| 34:12 | Morning/evening month journey, liquid copper, jinn workers and punishment reviewed. Retain documented neutral elided subjection verb. Clarify spring meaning of `चश्मा`. |
| 34:13 | Buildings, images, huge bowls, fixed cauldrons, David-family command and rare gratitude checked. Vocative already stays with command because ownership order prevents a split. Retain. |
| 34:14 | Death, staff-eating creature, falling, jinn discovery and conditional unseen knowledge read. Correct creature card from generic contextual चलने वाला जीव to displayed कीड़े के, keeping literal base. Correct stale editorial owner-zero claim for contextual Sulaiman to actual falling verb w15. |
| 34:15 | Two gardens, right/left sides, provision, gratitude, land/city and forgiving Lord traced. Main and cards retain intended meanings. |
| 34:16 | Read flood/dam, exchanged gardens, plant names and qualifiers. Narrow partitive min to कुछ. बद्दलनाहुम w6 now shares the exact हमने and recipient-referent उनके; दो बाग़ stays w7 and sent-verb stays w2. |
| 34:17 | Recompense, causative `इसलिए कि`, ingratitude and exception remain clear. Retain. |
| 34:18 | Join जिनमें and retain फ़ीहा suffix via shared जिन. Share only the first हमने with the second first-person verb w10; बरकत दी का हमने remains w6. The production refiner correctly keeps w1–12 together, followed by w13–17. |
| 34:19 | Request to lengthen journeys, self-wronging, becoming stories, dispersal and patient/grateful qualities reviewed. Restore verb's shared `हमने` and actual dispersal meaning without reviving old remote `और` ownership. |
| 34:20 | Iblis's confirmed supposition, followers and believing exception correctly separated. Retain. |
| 34:21 | No coercive authority; test distinguishes belief from doubt. Existing note correctly avoids suggesting prior divine ignorance. Despite formal wording, full meaning is sound; retain. |
| 34:22 | Read alleged deities, atom weight, partnership and helper denial. Contextual min w5 is के within के सिवा, not generic से. Imperative उदऊ w2 owns only पुकारो; resumed उन्हें joins relative w3 alongside जिन्हें. Correct claim/deity and divine antecedent cards. |
| 34:23 | Permission-conditioned intercession, removed terror, question/answer and attributes read. लिमन w6 shares exact जिसे with resumed लहू w8 and also retains उसके. The short हक़ answer does not borrow the question verb. |
| 34:24 | Provider question and either-guidance-or-error challenge correctly owned. Retain. |
| 34:25 | Their and our accountability are separated; both `عما` have relative and case functions. Retain. |
| 34:26 | Gathering, subsequent true judgment and divine Judge/Knower read. Retain. |
| 34:27 | Showing alleged partners, rejection and divine attributes correctly linked. Retain. |
| 34:28 | Retain universal audience and purpose restriction. Clarify negative/exception cards without implying only this messenger was sent. Share exact बनाकर across herald w6 and warner w7, leaving each role noun separate. |
| 34:29 | Promise-time question and truthfulness condition correctly linked. Retain. |
| 34:30 | Fixed day is temporal. Replace retreat-like `हट` with `रह`; explain neither delaying nor advancing the day. |
| 34:31 | Earlier scriptures, standing before Lord, reciprocal replies and oppressed group accusation checked. Existing speech sequence and former-scripture idiom remain valid. |
| 34:32 | Read the exchange between arrogant and oppressed. Share only हमने between interrogative pronoun w6 and रोकने की क्रिया w7, preserving क्या separately. Clean passive note and time/arrival context cards. |
| 34:33 | Night/day conspiracy, orders, regret, shackles and recompense read. Explain बिल्लाह within अल्लाह का इनकार. Predicate यअमलून w34 shares exact वे with कानू w33; थे remains auxiliary-only. |
| 34:34 | Resumed उसका moves from unbelief predicate to बिमा w11. बihi w13 additionally shares exact जिस पैग़ाम because its suffix resumes the sent message; के साथ stays w13, later उसका stays w11. |
| 34:35 | Wealth/children boast and denial of punishment checked. Share common `में` across both nouns; disambiguate actual `हम` speakers in notes. |
| 34:36 | Expansion/restriction of provision and majority ignorance correctly distinct. Retain. |
| 34:37 | Wealth/children versus faith/works and multiplied safe reward read. Nearness verb w6 now shares नज़दीकी. इन्दना w7 keeps literal हमारे यहाँ but contextual हमारी and an idiom note. |
| 34:38 | Defiance/trying-to-frustrate reading and being brought to punishment remain supported. Retain. |
| 34:39 | Provision, spending compensation and best provider read. Existing lawful-spending note remains. Move universal min to `भी`, keeping object noun exclusive. |
| 34:40 | Gatherer and question to angels identified. Add explicit `वह` for natural Hindi and preserve its ownership in the gathering verb. |
| 34:41 | Angels’ disavowal, protector contrast and jinn worship read. Predicate यअबुदून w9 shares only वे with कानू w8; इबादत करते remains w9, थे remains w8. |
| 34:42 | Powerless benefit/harm and punishment speech read. वला w7 shares only नहीं with opening negative w2 and retains या. Predicate तुकज़्ज़िबून w18 shares तुम with कुन्तुम w16; थे remains w16. |
| 34:43 | Three hostile claims, forefather worship, truth's arrival and denial reviewed. Card for amma now includes `उनसे`; all three exception cards explain their shared `बस`. |
| 34:44 | No supplied scripture and no earlier warner to this audience checked. Preserve both parts of study-them verb and shared subject of both sending/giving verbs. |
| 34:45 | Ancient peoples versus current audience distinguished; one-tenth comparison and punishment correctly read. Add missing `उसके` to ma's contextual card. |
| 34:46 | Sincere paired/individual reflection, no madness and warning before punishment checked. Explain honorific `वे` and shared only/exception cards; retain existing idiom mapping. |
| 34:47 | No demanded reward and reward solely with Allah checked. Move indefinite min from payment noun to `भी`; explain combined restriction in cards. |
| 34:48 | Sending truth is attested, not a clear translation error. Retain paragraph; add literal casting meaning and both attested explanations in the verb card. |
| 34:49 | Beginning/repeating falsehood has more than one attested reading. Existing note already records the distinction; do not overwrite a valid interpretation. |
| 34:50 | Self-harm is the consequence of error, not its purpose. Final wording is भटकने से बस मेरा ही नुकसान होगा: w5 भटकने से, w4 तो/बस, w7 मेरा ही, w6 नुकसान होगा. All cards and the revelation note were reread. |
| 34:51 | Fear, inability to escape and nearby capture checked; forward connection to 52–54 remains explained. Retain. |
| 34:52 | Late faith and inability to reach it from afar reviewed. Main idiom and note retained; awkward summary `मौका दूर रह चुका` becomes `मौका बीत चुका`. |
| 34:53 | Previous denial and distant conjecture reviewed. Card now distinguishes literal casting from figurative allegations; paragraph retained. |
| 34:54 | Barrier between people/desire, earlier analogues and troubling doubt checked. Shared `बीच` is narrowly scoped and pronouns separate. Retain. |

## Validation and limitations

- In-memory `check_row` passes on source, enriched/refined clauses and expanded output for **54 ayahs / 883 Arabic words**.
- All original Arabic coordinate identities remain single-word IDs. The source file contains authored Hindi and coordinates, not rewritten Arabic scripture.
- The only generated data used for this review was in scratch; parent task must build the shared asset/export layers, update current review expectations, and run the native tests.
- Root independently reread all 54 Saba verses. Reviewer 35 independently reread the original 30 changed rows and all followup coordinates. Their accepted findings were applied and the changed rows reread. The final source has 34 changed rows: 1, 3, 5, 7, 9, 10, 11, 12, 14, 16, 18, 19, 22, 23, 28, 30, 32, 33, 34, 35, 37, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 50, 52, 53.

## Final independent review followups

The first pass’s table above is supplemented by these precise accepted corrections. No Arabic spelling or canonical coordinate changed.

| Coordinate | Before | Final ownership/card and reason |
|---|---|---|
| 34:1 w11/w13 | फ़ी w13 selected में भी | वलहू w11 selects भी / उसी के लिए है; फ़ी w13 selects में only. भी conveys the conjunction in वलहू. |
| 34:3 w23/w27/w29 | w27 only या; universal shared by w23/w29 | All three negative/exception components share हर चीज़; w27 retains या. Notes explain the positive universal rendering. |
| 34:9 w13/w14/w18 | First-person हम only on चाहें | Only हम shared with धँसा दें and गिरा दें; चाहें stays w13. |
| 34:14 w10 | Context चलने वाला जीव despite selected कीड़े के | Literal base remains चलने वाला जीव; contextual कीड़े के and note identify the staff-eating creature without adding a species claim. |
| 34:16 w6 | और / बदल दिए | हमने / और / उनके / बदल दिए. Recipient suffix -hum resumes the garden owners, while two gardens stays w7. |
| 34:18 w10 | और / तय किए | Adds shared first हमने. Keeps clauses 1–12 and 13–17, avoiding a foreign local owner. |
| 34:22 w2/w3 | Entire उन्हें पुकारो on imperative | w2 पुकारो; w3 जिन्हें / उन्हें. The imperative has no separate object suffix. |
| 34:22 w5 | Context से though selected के | Context के within the explained compound के सिवा; base से remains. |
| 34:23 w6 | उसके only | उसके / जिसे; exact relative is shared with w8’s resumed recipient pronoun. |
| 34:28 w6/w7 | बनाकर available only to warner | Exact बनाकर shared across both sent roles; role nouns remain separate. |
| 34:32 w7 | तुम्हें रोका था | हमने / तुम्हें रोका था; only हमने shared with w6, not interrogative क्या. |
| 34:33 w14 | Generic पर/से base for बिल्लाह | अल्लाह का within इनकार करना; the note explains the Hindi relation. |
| 34:33 w34 | काम / करते | काम / वे / करते; shared plural subject, exclusive past थे on w33. |
| 34:34 w13 | के साथ only | जिस पैग़ाम / के साथ; suffix resumes the message, without taking later उसका from w11. |
| 34:37 w7 | Context हमारे यहाँ | Context हमारी; base हमारे यहाँ retained, contextual nearness explained. |
| 34:41 w9 | इबादत करते | वे / इबादत करते; past auxiliary remains separate. |
| 34:42 w7/w18 | वला only या; predicate omits तुम | वला shares नहीं; predicate shares तुम. Neither absorbs the neighboring noun or past auxiliary. |
| 34:50 w5/w6/w7 | Purpose wording in baseline; an intermediate action wording during review | Final result wording भटकने से बस मेरा ही नुकसान होगा, reread against Arabic and accepted independently. |

Every final Saba source row and its in-memory enriched/refined/expanded form was validated after these corrections. All 54 rows and 883 Arabic word coordinates passed. Fresh handwritten native/data fixtures are in `docs/easy-hindi-reviews/juz-22-fresh-reread-2026-12-09`, authored from the Arabic/Hindi readings and only subsequently compared with source ownership; they are not generated from the links they test. Parent owns actual native runs and final generated output integration.
