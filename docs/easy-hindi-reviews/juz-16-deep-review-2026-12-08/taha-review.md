# Surah Taha 20:1–135: complete Arabic–Hindi review

Reviewed on 2026-12-08 against repository base `df9bf2f7464056d071d3d8cd7e30392a1a50b47b`.

## Coverage and reading method

I personally read all **135 ayahs and all 1,335 canonical Arabic words** in Surah Taha. For every row I read the complete Arabic sequence, the full easy Hindi paragraph, each displayed word's base and contextual meanings and teacher note, the Hindi segment owners and shared owners, the source clause boundaries and notes, and the teacher summary. The reading also followed sentences across ayah boundaries. Scripts formatted these records for reading and performed structural comparisons; they did not decide whether meanings were correct.

The complete first reading proceeded through 20:1–20, 21–40, 41–60, 61–75, 76–87, 88–100, 101–115, 116–125 and 126–135. Clipped previews at 20:51, 70, 95 and 131 were separately reopened and read. After editing, I reread all changed rows in three final groups, 1–45, 46–89 and 90–135. Later corrections to 20:103 and the independent cross-review corrections at 20:10, 23, 47, 48 and 134 were individually reread from the actual final file.

The companion `taha-cases.json` records a canonical SHA-256 for **every final source row, including unchanged rows**, under `reading.rowSha256`. Hashes identify what was read; they do not substitute for the reading. Canonical row bytes are UTF-8 JSON with sorted keys, no ASCII escaping and compact comma/colon separators.

Final Taha source SHA-256:

`1b534b4774387b08f0e490a4ac28e63aa4f169ae72e17b1aa1b16d53afb1daf0`

The original source backup was checked byte for byte against `git show df9bf2f:source-vault/easy-hindi/surah-020.json` before reporting the change counts.

## Source comparisons

The reading used the repository's pinned Tanzil Arabic and the existing translation sources. All 135 verses were compared with `english_saheeh.json`. Hindi Omari was consulted for individual language or interpretation questions. The final ambiguity checks included direct Hindi Omari and Urdu Jalandhari readings of 20:15, 38, 69, 93, 96, 103, 104 and 126. This was not a new complete Urdu translation review.

| Pinned source | SHA-256 |
| --- | --- |
| `source-vault/tanzil/quran-uthmani.txt` | `4b91f9e6e8ac645d039e4ed85b3be492e795232a31cd22d668ac58238722e26f` |
| `source-vault/translations/english_saheeh.json` | `c12b5bed64837cb744e075fdd3b79f885aee1522d92468f36c38ff565bfdc439` |
| `source-vault/translations/hindi_omari.json` | `ce5463c940e83f6a8e3cefa4d49fac2e30f8aecc1e9805ab7d8daebfe25a0a1a` |
| `source-vault/translations/urdu_jalandhari.json` | `48ba38d004f990c27cb15743b87ebdaa775ebd2f1bf5d70ada89d825b4b739e9` |

Two specific external checks were also read:

- [Quranic Arabic Corpus morphology, 20:69:8](https://corpus.quran.com/wordmorphology.jsp?location=(20:69:8)): the morphology separates the emphatic particle and relative **mā** inside **إِنَّمَا**. This supports assigning **जो** to word 8, while **उन्होंने … बनाया है** belongs to word 9.
- [Quranic Arabic Corpus parallel translations, 20:38](https://corpus.quran.com/translation.jsp?chapter=20&verse=38): comparison of the repeated active/passive revelation wording supported restoring a distinct Hindi realization of **يُوحَى** instead of reducing it to an indistinct demonstrative.

The Tanzil Arabic was not changed. At interpretive alternatives, the existing Hindi edition's source choice was preserved when defensible. For example, 20:15 retains the Jalandhari-style contextual reading **मैं … चाहता हूँ**, while its word card now distinguishes the literal near-action sense of **أَكَادُ**. At 20:96, the contextual **फ़रिश्ते के** is explicitly identified as the Jalandhari reading; the base meaning remains **भेजा हुआ दूत**. The note does not add an unmentioned horse or other narrative detail.

## Changes and exact scope

**92 of 135 source rows changed.** There are 43 changed full paragraphs, of which 31 are quotation-only changes and 12 contain a wording change beyond quotation marks. Separately, 97 custom word-meaning records changed across 61 rows. These are change counts, not additional verses read.

The 12 paragraphs with wording changes beyond quotation punctuation are 20:7, 10, 12, 30, 38, 39, 45, 47, 65, 93, 94 and 100. The wording changes restore emphasis, make the passive message in 20:38 visible, clarify the following-clause question in 20:93, remove the unnecessary **यानी** before Harun in 20:30 and give the two alternatives in 20:65 natural Hindi. The much larger changed-row count also includes ownership, card, note and quotation-scope corrections.

### Every remaining multiword Arabic group was separated

All seven pre-existing Taha groups are now singleton Arabic links. No Arabic word tap depends on selecting its neighbor.

| Ayah and old group | Reviewed division |
| --- | --- |
| 20:22, words 7–8, **مِنْ غَيْرِ** | **के** belongs to **مِنْ**; **बिना** belongs to **غَيْرِ**. **किसी बीमारी** remains the separate illness word. |
| 20:40, words 14–15, **تَقَرَّ عَيْنُهَا** | **चैन मिले** belongs to the verb and **उसे** to **उसकी आँख** in the eye-cooling idiom. Both cards explain the idiom. |
| 20:71, words 16–17, **مِنْ خِلَافٍ** | The two occurrences of **के** belong to the relation; **एक तरफ़ … दूसरी तरफ़** belongs to the opposite-sides word. |
| 20:84, words 4–5, **عَلَىٰ أَثَرِي** | **मेरे** is exclusive to the footprints word; **हैं** is with the relational rendering; only **पीछे** is genuinely shared. |
| 20:85, words 6–7, **مِنْ بَعْدِكَ** | Only **बाद** is shared. **तुम्हारे जाने के** remains exclusive to **बَعْدِكَ**. |
| 20:104, words 7–8, **أَمْثَلُهُمْ طَرِيقَةً** | **उनमें सबसे** belongs to the comparative word; **समझदार** belongs to the description of judgment or way. |
| 20:110, words 3–4, **بَيْنَ أَيْدِيهِمْ** | **सामने है** belongs to the relation and **उनके** to the attached pronoun in the hands idiom; base meanings retain **बीच** and **उनके हाथ**. |

### Fine ownership and contextual meanings

The ownership reading included individual Hindi case markers and fragments inside joined Hindi words. Notable corrections include:

- **20:8 and 20:98:** the case marker **के** in **उसके/जिसके सिवा** belongs to the exception relation; it no longer stays attached to the neighboring pronoun's selected region.
- **20:10, 12, 14, 48 and 68:** genuinely repeated first-person or second-person expressions share only their Hindi pronoun. **ही** stays with the separate emphatic pronoun. In 20:47, **दोनों** specifically belongs to the dual **رَسُولَا**, while **إِنَّا** selects **यक़ीनन हम**.
- **20:38–39:** **हमने … दिल में … डाली**, **वह बात … जो** and **उसे बताई गई** have distinct owners. The next ayah begins with the content marker **कि**, and its nested quotation is kept within the continuing divine address.
- **20:58:** **किसी** belongs to **एक जगह**, while **समतल** belongs to its descriptor. The two Arabic **between** relations share only the single Hindi **बीच**.
- **20:65:** each **أَنْ** shares its governed Hindi verb (**डालो** or **हों**); neither is attached to **या तो/या फिर**. The people, order, act and agent ending remain separate.
- **20:69:** **जो … वह बस** selects **إِنَّمَا**. The neighboring verb selects **उन्होंने … बनाया है**.
- **20:73:** **हमारे** expresses both the people receiving forgiveness and the attached possessor of their sins. The explanatory **مِنَ** shares **जादू**; **भी** belongs with the conjunction/relative expression and is no longer assigned to that preposition.
- **20:81:** the returning pronoun in **عَلَيْهِ** is explained and shares **जिस** with its antecedent; **पर** remains a separate relation. **هَوَىٰ** now distinguishes literal falling from the contextual disastrous end.
- **20:93:** the question is read together with **रोका** in 20:92. **मेरे पीछे आने से?** avoids reversing the question by treating the construction as a free-standing negative command.
- **20:97:** **जिस**, **की**, **पूजा**, **में** and **लगे** are individually owned. The base card for **عَلَيْهِ** retains **उस पर** and explains its contextual case markers.
- **20:103–104:** **إِنْ** is negative here, not conditional. With **إِلَّا**, it shares only **बस**. The base for **عَشْرًا** is **दस**; **दस दिन** is contextual, and its note explains the understood time noun and the explicit **एक दिन** in 20:104.
- **20:128:** the joined Hindi word **इसमें** is divided exactly into **इस** and **में**, matching its two Arabic words.
- **20:134:** **أَنْ** shares **होने** with the two coordinated conditions, without acquiring **बेइज़्ज़त** itself. The discontinuous card for **قَبْلِهِ** now reads **इस … पहले**, while the intervening **से** remains with **مِنْ**.

Other card notes distinguish literal and contextual meanings for the staff-support idiom (20:18), a decoration/festival day (20:59), Pharaoh's collected plot and resources (20:60), passive prostration (20:70), the consequence of the burden in 20:100–101, the self-sustaining and sustaining sense of **क़य्यूम** (20:111), an increase in knowledge (20:114), Satan's claim about eternal life (20:120), the contextual fruit of the tree (20:121), and being left disregarded rather than a loss of divine knowledge (20:126). The speakers' accusations in 20:63 and 20:88 are identified as their speech.

The two actual runtime/export context disagreements identified by the coordinator are corrected in authored singleton links: **20:96:11 → फ़रिश्ते के** and **20:126:8 → तुम्हें अनदेखा छोड़ दिया जाएगा**. This was resolved in the source data without changing global compiler behavior.

## Clause and speech continuity

Clause notes now identify dependencies at 20:3 ← 2, 23 ← 21–22, 28 ← 27, 30 ← 29, 33–34 ← 29–32, 38–39 ← 37, 53 ← 52, 76 ← 75, 93 ← 92, 101 ← 100, 106–107 ← 105, 119 ← 118 and 124 ← 123.

The instruction to speak gently and the hoped-for response at 20:44 are explicitly kept together as words 1–8. The source uses `keepTogether: true`, so sentence-ending punctuation does not cause the clause refiner to separate this dependent thought. Other intentional independent sentences remain split; the 25 clause fixtures record expected final ranges, with 17 targeted note checks.

Quotation marks now follow the continuous addresses in 20:11–17, 21–24, 25–35, 36–44, 46–48, 57–58, 63–64, 68–69, 72–73, 97–98, 105–107, 117–119 and 123–124. The mother-message and sister's question inside 20:39–40 use nested quotation marks. The instructed message in 20:47–48 is nested within the divine instruction. These are changes to Hindi punctuation and speech scope; the Arabic and ayah boundaries are unchanged.

## Independent cases and structural verification

`taha-cases.json` contains **86 literal highlight cases, 78 Hindi reverse-target cases, 70 base/context/note cases and 25 clause cases**. Their Hindi strings and expectations were manually authored from the review, rather than extracted from generated target lists. They cover all seven separated groups, important discontinuous selections, attached case markers, shared pronouns, both kinds of negation/exception constructions and the independent cross-review corrections.

A read-only local check confirmed the complete expected character sets for the literal cases, the primary reverse owner of each expected Hindi fragment, the exact base/context pairs and note substrings, and the expected refined clause ranges and notes. This is a structural fixture check; actual Android hit testing is performed by the coordinating task.

The following final-source checks passed locally:

- All 135 authored rows and all 135 refined/expanded rows passed `check_row`.
- All **1,335** compiled runtime/export `(contextMeaning, teacherNote, baseMeaning)` triples agree.
- All Arabic links are singletons; zero Taha multiword groups remain.
- No unlinked Hindi span contains letters, marks or digits. Neutral spans contain only punctuation or spacing.
- The final source has 166 authored clauses and 245 refined clauses. Its 38 shared Hindi spans retain explicit ownership.

The expanded export schema does not have a clause-level `note` field. Clause ranges can be checked in both export and runtime; clause-note expectations are checked against the refined source and the compact runtime `note`. This report does not claim that a nonexistent export field was tested.

## Independent Taha cross-review

The Maryam reviewer independently read all **92 changed Taha rows**, including the Arabic, full Hindi, changed ownership and compiled cards. That review led to the final five refinements at 20:10, 23, 47, 48 and 134. I accepted and applied them, reread the actual final rows, and the independent reviewer reread all five again. Their exact final-row hashes and findings are recorded in `maryam-review.md`.

The coordinator also independently read 14 particularly sensitive verses, including 20:15, 22, 38, 40, 69, 71, 84, 85, 96, 103, 104, 110, 126 and 128. The additional literal-number correction at 20:103 came from that cross-check.

This coverage should not be described as two independent complete readings of all 135 Taha rows. It is one complete reading of every row, final changed-row rereads, an independent reading of every changed row and the coordinator's targeted independent checks.

## Read-only independent cross-review of Kahf

At the coordinator's request, I also independently read the following 20 changed Kahf rows: **18:76, 77, 79, 80, 81, 82, 84, 86, 87, 91, 94, 97, 98, 99, 101, 102, 103, 107, 108 and 109**. For these rows I read all Arabic words, the full Hindi paragraph, every Hindi owner and shared owner, all compiled word-card base/context/note fields, clause boundaries and notes, summaries and the pinned Saheeh translation.

One definite omission was reported to the owning reviewer: the base card for **18:82:34 عَلَيْهِ** said only **पर**, omitting the attached pronoun. The owner corrected the base to **उस पर** and added an antecedent note. The contextual **पर** and existing relative-word ownership were retained. I then reread the complete final 18:82 row and accepted it. No other definite meaning or ownership defect was found in these 20 rows.

Final Kahf source SHA-256 at this acceptance:

`f6bd6ecc22667fe65935cc1ad751384b92c7292b298df5c8994e26d5b3f6967f`

The exact final row hashes for this separate read-only cross-review follow below.

## Limits and remaining integration evidence

This is an AI-authored and independently cross-reviewed source audit. It does not claim human scholar approval or physical-device testing. The coordinating task owns generated-asset rebuilds, exhaustive API 35 reader simulation at 360 px and 510 px, all reader/Hindi data tests, lint, app build, CI verification and GitHub integration. Their final outcomes belong in the central Para 16 report and test artifacts. This review did not create a commit or merge independently.

### Final Kahf cross-review row receipts

| Ref | Canonical final row SHA-256 |
| --- | --- |
| 18:76 | `69cf1772ed3fcaca71fd730215b2172321f707695c38b0ae717573003df5fd93` |
| 18:77 | `03236fa5611347a6455486da0fdb2b96eca3ef424c621db75db299187a79878c` |
| 18:79 | `21ceaacf9b7a0d5412ad7abc131cdd17705a8db90fe9353260f04d531c44f893` |
| 18:80 | `8c847cca309e6374213d4166d7ad6b325de04b5aa06039806815a6c7cf651d9a` |
| 18:81 | `a5e1940ee8f80c2533b7b40b14833935be4874e9e5127a250032c99ef12b26ab` |
| 18:82 | `c028a025d243555f905753954b1f18cadb5b44765ce3dbc2e1a5992201bf3a12` |
| 18:84 | `5e40891d400e4baaa19afc47ba58a9c84939b67b8f1d601cb1829a5337283480` |
| 18:86 | `e74a646ee3d7d89e9bb7172a2d4ba98597b7cca2201fc6d8470c9a3902ac5cd7` |
| 18:87 | `d05e62f3229d5eaa9e606992bb9e67f03a8eb38570e444c52ba745aea7002ce9` |
| 18:91 | `67d5dceef113136aae017a955a7efc9680842b2f1defda0b994c4997b8a4c1ed` |
| 18:94 | `131cc5cba4a906d252f7027843d1d2db5f24509c938e842b8aec0cdbfc81d3c1` |
| 18:97 | `de15e4c2885fbab1565d3dcc485a2c4bd40d12603c4f3f468e116782e1863838` |
| 18:98 | `09805ef6758a7072a0ada62abf34cafe984b9fb9a281fec7554ccd38f0eb253a` |
| 18:99 | `a64aa5c031afe2e95a7a758c4f5755d3a4fb27f3157c780a81c8381c98832643` |
| 18:101 | `46b8d0a2f95d1daab622f7a527d8a8020307ee05ad344aeac5e6c8ab896172f9` |
| 18:102 | `1765e4d2a13a152302c6327c7badabc07b2289be8080308b938d23a06ede92d8` |
| 18:103 | `885fe7185f994c218c836fbd84bc3c61b39e859702d3217102ec95530086aafd` |
| 18:107 | `97bf7fa7e4d48960457add3bbfe090aa2efe61f87c63fdbe700a69671a495a94` |
| 18:108 | `2a505cd88d1fc511acb4dd41e9dbf043f85e3d482649ea385b2a44bbf6c0ed24` |
| 18:109 | `a7d46b7a32ec90c4b41f16b15071b6f4c5c0feac5cb26c6775cb2feaa29c24b6` |
