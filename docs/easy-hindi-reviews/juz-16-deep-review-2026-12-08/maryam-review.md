# Maryam 19:1–98: Arabic/Hindi word review

## Scope and reading record

The assigned reviewer read **all 98 ayahs and all 961 canonical Arabic body-word positions** in Surah Maryam against the existing expanded Hindi data, full Hindi paragraphs, source alignment spans and individual base/context meanings. Canonical positions are the repository's Tanzil tokenization. The opening Bismillah is separate from these body-word counts and is covered by the parent Para 16 verification.

This is a new review of the current main baseline `df9bf2f7464056d071d3d8cd7e30392a1a50b47b`. It is not a relabeling of the older combined Para 15–16 review.

The complete first reading proceeded through 19:1–15, 16–30, 31–45, 46–60, 61–78, 79–90 and 91–98. A truncated display at 19:69–70 was reopened before continuing. Formatting scripts displayed the already-authored records; no script made the semantic judgments. Repeated mechanical notes of the form “यहाँ इस शब्द का मतलब है…” were assessed with the meaning they repeat; distinct grammatical, idiomatic and contextual notes were displayed and read.

After editing, all **58 changed source rows** were reread from their actual final full Hindi, Arabic token order, owner spans and changed cards. The 19:17–18 preview was reopened when a result was truncated. A final correction narrowed the 19:31 `मَا` card from the whole expression “जहाँ भी” to its own broadening sense “कहीं भी”. A second reviewer identified an inconsistent inherited 19:71 note; that note was aligned with the accepted neutral “जहन्नम तक पहुँचना” wording and the explicit antecedent “पिछली आयतों की जहन्नम”. These last corrections were read again. A further independent peer check identified three residual card issues: 19:7 `لَهُ` needed the literal pronoun **उसके लिए** and a referent note; 19:24 `قَدْ` needed completed-action **हो चुका है**, without the contradictory temporal **पहले ही**; and 19:59 `فَسَوْفَ` needed its future force in the base meaning and note. Those cards were corrected, their complete final rows and spans were reread, and three authored note cases were added. These corrections did not change any displayed Hindi paragraph or ownership span. The inherited 19:24 editorial metadata was also aligned with the neutral **किसी ने** actually used in the translation; it no longer claims that this rendering explicitly names an angel.

This is **one complete semantic reading plus a complete changed-row reread**, with a separate parent cross-check of selected difficult changes. It is not two independent full readings. The 40 unchanged rows retain their completed first reading.

`maryam-cases.json` records the final canonical-JSON SHA-256 for every one of the 98 source rows. The final authored file SHA-256 is `41638520a3d77982052633be344f74fac709bbcd1c7604684b76081ab4eda10a`.

## Changes

| Measure | Result |
| --- | ---: |
| Source ayahs changed | 58 |
| Complete Hindi paragraphs changed | 15 |
| Explicit word-meaning positions changed | 116 |
| Old multiword Arabic groups split | 7 groups / 14 words |
| Remaining multiword Arabic groups | 0 |
| Unlinked lexical Hindi without a continuation target | 0 |
| Explicit prior-ayah continuation segments | 6 |

The seven former groups were 19:5 words 4–5; 19:17 words 2–3; 19:26 words 3–4; 19:38 words 1–2; 19:59 words 2–3; 19:64 words 8–9; and 19:70 words 4–5. A word now selects only its own Arabic position. A few Hindi fragments still have more than one justified forward owner where Hindi expresses two Arabic grammatical contributions together; reverse ownership remains deterministic. For example, only **बाद**, not **अपने बाद**, is shared with `مِن` at 19:5. The corresponding `वَرَائِي` retains **अपने बाद**. At 19:70 only **जो** is shared with the explicit subject `هُمْ`, rather than the former entire **उन लोगों को जो** group.

### Main findings

- **19:13, 19:14 and 19:32 — cross-ayah predicates:** The old data taught inherited verbs as the meanings of “नरमदिली” or “भलाई करने वाला”. The full Hindi is retained, but the repeated subject/verb now leads to its real prior-ayah word. The local adjective/noun highlights exclude that verb. The Arabic grammar for [19:13](https://corpus.quran.com/grammar.jsp?chapter=19&verse=13) connects its “affection” to the preceding gift; the grammar for [19:32](https://corpus.quran.com/grammar.jsp?chapter=19&verse=32) explicitly coordinates its quality with the preceding “blessed”.
- **19:18 — a condition and an explanatory answer:** The old `تَقِيًّا` card included **तो मुझसे दूर रहो** as though the adjective itself said “stay away”. The revised full text keeps the appeal as **“यक़ीनन मैं तुमसे रहमान की पनाह माँगती हूँ, अगर तुम अल्लाह से डरते हो।”** The implied appeal is explained in the visible note. The [parallel translation source](https://corpus.quran.com/translation.jsp?chapter=19&verse=18) distinguishes direct wording from bracketed or explanatory additions.
- **19:26 and 19:64 — idioms:** “आँख ठंडी होना” and “हाथों के बीच” retain their literal base meanings and explanatory notes, while their Hindi contextual components have separate word targets: **और / चैन रखो**, **मन में**, and **हमारे / सामने है**. The base meaning does not pretend that `عَيْنًا` literally says “mind” or `أَيْدِينَا` literally says only “our”.
- **19:34 — attached postposition:** **जिसके** is now split at the actual ownership boundary: **जिस** selects `ٱلَّذِى`, and **के बारे में** selects `فِيهِ`. The displayed Hindi paragraph is unchanged.
- **19:38 and 19:43 — independent subject and completion:** The exclamatory construction now has an explicit Hindi **वे** for `بِهِمْ`. At 19:43, **मिल चुका है** separates **चुका** (`قَدْ`) from **मुझे / मिल / है** (`جَآءَنِى`).
- **19:50 and 19:53 — clearer complete sentences:** The reputation idiom is now **“लोगों में उनका अच्छा नाम ऊँचा किया”**, keeping separate meanings for tongue/reputation, truth/goodness and height/honor. 19:53 is **“हमने अपनी रहमत से उसे उसका भाई हारून नबी के रूप में दिया।”**, removing the duplicated Harun reference and the false claim that the noun “नबी” itself is a separate “made him” verb.
- **19:58 — inherited noun and shared case marker:** The repeated Hindi **औलाद** refers to the actual earlier `ذُرِّيَّةِ`, not the unrelated composite relative pronoun. The final **की** in **इब्राहीम और इसराईल की** is shared only by its two coordinated names.
- **19:64 and 19:82 — explanatory introductions:** The narrator's heading **फ़रिश्तों का कहना है** and the long explanation **अल्लाह के सिवा जिन्हें ये पूजते थे** are no longer glued to a single verb's highlight. Their relevant antecedents are kept in the notes and summaries. The ayah reads naturally through its own pronouns.
- **19:71, 19:87 and 19:93 — negative/exception logic:** Literal card meanings retain **नहीं** and **सिवा**. Notes explain how the combined construction becomes Hindi **हर एक को**, **सिर्फ़** or the double-negative **कोई ऐसा नहीं … न आए**. The reference to Jahannam is explicit without making one disputed manner of arriving the only meaning.
- **19:75 and 19:84 — cognate emphasis:** The extension/counting nouns no longer absorb unrelated lexical meanings. **ख़ूब** is the emphasis in 19:75; **मोहलत देता जाता है** is the verb. In 19:84, **एक-एक करके** expresses the counting emphasis, while the note explains the understood remaining time. The [19:75 morphology](https://corpus.quran.com/wordbyword.jsp?chapter=19&verse=75) and [19:84 morphology](https://corpus.quran.com/wordbyword.jsp?chapter=19&verse=84) were consulted for the verb/noun distinction.
- **19:90–91 — coordinated near-events and their cause:** `تَكَادُ` supplies **को हैं / को है** to all three coordinated near-events. Tearing, splitting and falling retain their own action highlights. The following ayah explains the cause; the note explicitly links it. This follows the distinction between the near-event verb and the action verbs in the [source morphology](https://corpus.quran.com/wordbyword.jsp?chapter=19&verse=90).

Other changes recover the pronouns or emphasis in `إِنِّي`, `إِنَّا` and `عَلَيَّ`; distinguish the idiomatic **खाली हाथ** from its literal “deprived/disappointed” sense; and replace malformed context cards such as **इस पहले** with the meaningful **पहले** while retaining distinct **इस / से / पहले** touch targets.

## Continuation targets

| Current ayah | Hindi segments | Actual preceding word |
| --- | --- | --- |
| 19:13 | **हमने उसे**, **दी** | `Q:19:12:W:5` — `وَءَاتَيْنَٰهُ` |
| 19:14 | **वह**, **था** | `Q:19:13:W:5` — `وَكَانَ` |
| 19:32 | **उसने मुझे**, **बनाया है** | `Q:19:31:W:1` — `وَجَعَلَنِى` |

These are explicit navigable dependencies, not silently unlinked lexical text. All nine lexical runs within the six segments have independently authored continuation expectations.

## Verification provided to the parent task

The assigned reviewer ran non-writing structural validation of all 98 source rows, their refined clauses and expanded representations against canonical Arabic. The file has no remaining Arabic group wider than one word and no unlinked lexical fragment without an authenticated previous-ayah target. Full Arabic text and references were not edited.

The independent fixture file contains **68 forward literal cases, 70 reverse-owner cases, 71 base/context/note cases, 16 clause cases and 9 continuation cases**. The expected strings were written manually. A mechanical check compared their character positions, primary/shared owners, word cards and clause ranges with a non-writing build preview. Four ambiguous substring anchors were narrowed (`का` inside `ज़कात`, and `न` inside `बनकर`) without changing any expected semantic owner. All final anchors are unique, and all recorded row hashes match the final source file.

Native Android simulation, full-suite integration, lint, package verification and GitHub publication belong to the parent task. This document does not claim those gates ran merely because the authored data checks passed. It also does not claim physical-device testing or a human scholar's certification.

## Independent secondary review of Taha changes

After completing Maryam, this reviewer independently cross-read **the initial 92 changed Taha source rows** against their canonical Arabic and the `df9bf2f` baseline. For each changed row, the display included every Arabic body-word position, the full current Hindi paragraph, every current contextual card meaning, the changed Hindi ownership spans, and each changed base/context/note card. This was a secondary review of the changed rows, not another complete semantic reading of all 135 Taha ayahs. It did not re-read every unchanged literal-base card or every unchanged clause note.

The reading proceeded in batches through 20:1–35, 36–44, 45–60, 63–73, 76–94, 96–111 and 114–134; the display skipped unchanged source rows. A truncated attempt at 36–60 was discarded and those rows were reopened in smaller complete batches. Five findings were sent to the Taha owner, who accepted and applied them:

- **20:10 `لَعَلِّي`** now retains its first-person **मैं** in the base/context card and shares only that pronoun with the following first-person verb.
- **20:23 `لِنُرِيَكَ`** has the literal purpose base **ताकि हम तुम्हें दिखाएँ**, while its full contextual phrase still explains the preceding signs.
- **20:47 `رَسُولَا`** owns **दोनों** and **रसूल हैं**. The preceding `إِنَّا` retains **यक़ीनन हम**, excluding the neighboring word's dual marker.
- **20:48 `إِنَّا`** shares the recast first-person **हमारे** with `إِلَيْنَا` in the passive Hindi sentence; it does not absorb **पास**.
- **20:134 `قَبْلِهِ`** replaces the malformed contextual **इस पहले** with the intelligible discontinuous **इस … पहले**, explaining that **से** comes from the separate `مِن`.

The five complete final rows, their Arabic, paragraphs, owner spans and changed cards were read again after the Taha owner applied these fixes. No further definite defect was found in this subset. After the PR 151 comparison, this reviewer also independently read the six final follow-up rows **20:10,71,72,87,90,115**, including the three newly changed rows 87,90,115. The accepted refinements preserve only the shared first-person **मैंने**, the coordinated **तुम्हारे**, and the first-person **हम** where appropriate; explain the preference idiom at 20:72; and repair the two discontinuous **इस … पहले** cards. No further defect was found in those six final rows. The aggregate secondary coverage is therefore **all 95 finally changed Taha rows**. The final Taha file byte SHA-256 at acceptance was `dcc0cac5cf1d95a2ef578fd014574ad1ea35ed0277f2f22a12d17294552ae642`. The accepted row hashes below use sorted-key, compact, UTF-8 JSON, independently of file formatting.

| Taha reference cross-read | Accepted canonical row SHA-256 |
| --- | --- |
| 20:1 | `f3b24599469b7309466dd1b9d652508f88195fe89857514396135448213bd6cf` |
| 20:3 | `f94ae1e3e7c264acad0ee70c68efae556e98be12cfb631ecc5544a2c89cee407` |
| 20:7 | `3881c34cf1d47e6f4c37a3e4914601f727b249b5716a5266a5c2f106cf3dd12d` |
| 20:8 | `28f1c86fa184b1c112568e31a37e8da96ea202b85e662b3a7102279188cb9441` |
| 20:10 | `0639988116e1136dd50cb4fabff6a878c8b56b74f008ec71a47f5b1c550fc771` |
| 20:11 | `479f8c1928a376cc1d7c058fbe91be9fa9d9f86bedc4f3720815600fb57ed63c` |
| 20:12 | `d658d70c192288394864860eb756370726642c9e56634c8cc24e6d482d2cbaef` |
| 20:13 | `5199dbe8e3fece59b3f8b77e4f6d27299df95f38e027ab0c75acb85f79788960` |
| 20:14 | `95648ce8edccdcb23830c316d05140f4179d774133bd4af620b6151838bf2960` |
| 20:15 | `c007920b040aa0b46c10cef7589d634e4e808a8e9699669108cee774b0087bd1` |
| 20:16 | `df070b3efb8b7b7918b1896bdd656d8ece9ce13320caa2ee8e47a3d154a23cbd` |
| 20:17 | `1b2e558dc9f6ea343072629802dfc71c3137d4573ba98021ce260de9af2875e3` |
| 20:18 | `d7384d64edbda84d5ca8139a26fb2c87a14e7e85076910484e7dd1ab243e429d` |
| 20:21 | `64aaf1ea31844078a30cf2e55db672698ff3081f9fe4409b3983faad14176e99` |
| 20:22 | `aa04a845adf9a3d95ac73d636539a404a85b398d2c5d18637d58dc748fec19f5` |
| 20:23 | `1b7d9fe77babcdb4d927716d9c4218ca9902db78dc580311eec26b5faa6ac380` |
| 20:24 | `fdfd86530a6e8590e31a4c42a1863a18f773fe525172616bc44839dd42184ae1` |
| 20:25 | `6ccb493ca5713f3318fe4cc20f529a71e3cc0be6019c868b910c68e427152738` |
| 20:26 | `72614c25f2f44c055b5ea0f7ff28c0e23bc8c3ecd1b73a38e5ec85f1376af6df` |
| 20:27 | `ea36e59e3f04260dda2522fe9b8d43d76cd79b199cdc4eef7df2217f28d45c30` |
| 20:28 | `d3aec3591cd041ecff2e768c4b24b639179cf97e0ea701022b50e75c99ceada2` |
| 20:29 | `17003e4c499f9f93d57d5b5f63af5a6893fe980e672019ceaa7971a58c818c1a` |
| 20:30 | `ba185b8901fbe2d5dfd3186f1fe8ef63910c9376ace83a8905c9f4f4e824c921` |
| 20:31 | `78e582beed0f4940406562fcbca28aa43cd836c08a5f67bc251adad1d49d0aac` |
| 20:32 | `48890ed6d8a8ac7b66e90364dff4bf0d53698483d5ec98a9e32f452aa9ce6cde` |
| 20:33 | `3278fcf7ebf8492b15e07e4239b304f946c681a428916e30dc400a869b1f196c` |
| 20:34 | `7a97c506838f6022f5f2cdb4ac7545071a91dbb558e14fc91fa7b5bac479e8ea` |
| 20:35 | `fab3c6377aa7eb8c97d05aecc7b630c7d3266106a54198051e696425a26af2cc` |
| 20:36 | `9b24ca0b49229349f81da66ac72e2a808f6770f279de4012be1ae0e244be3574` |
| 20:37 | `c974fed2115b04800033215b883d583d2858a6bfae1dd3490c5354694b7bc7c4` |
| 20:38 | `884612fdc7a2c96cbdf13a3bcc38447eba50a8c103addf8b40c82e6456b46aa5` |
| 20:39 | `617cc384ce7f9fc0d0452f2864ca341c98f55af987e5c96899265294ec5ab1f9` |
| 20:40 | `b96aeb34443876633a253c2211144d2c48e70c1fe68fffd611dc7402db374842` |
| 20:41 | `30cee77f513c3a1b2ae957787d1972c8db0ef909babb860dca1129005f408342` |
| 20:42 | `2ef48e1dca7c7b04830e1773cd445e71f6aa72b69eafac0e2dfa8dcc205f1937` |
| 20:43 | `235ef101d56908a128fc5f562fcfe0327249ac415f8670b300f0397a7764999c` |
| 20:44 | `647bba109d5773bd94827576cb6252675c238966e1eaa3ef980ad7acedaecb32` |
| 20:45 | `65bfc904639ebae8258ac9195b8856cbdb71f784a112fce6714eebafa6587149` |
| 20:46 | `9d1cca0ab9d4c2f2fb4cca1b3d5fcc4a6bf4c14705e0a17bd31cb23ac8b80996` |
| 20:47 | `40aa993d76bb6aa1dfb2819c3aedcc29ec2dba90fb24e357d936afeccdd23c8e` |
| 20:48 | `f796451d5fe932a30662c0fc862b891c7602c9434e5281df46245d4f6f88de40` |
| 20:50 | `47ea7f88a968c40b702a0e0d9a942f0fed618b5a4042173f78114e3feade90a0` |
| 20:53 | `833ab8c9e47c83c48c0c742c859d5266c6f5179d042e5368314342e54b7a8c20` |
| 20:55 | `af9db061a7e30b19e53cf2d5710d39250466d5e377bb14227052f2903126a830` |
| 20:56 | `3396ac2d2050b8128cbcf7bc65287990c922197a5f96e9c6a25284d6bfa11bb9` |
| 20:57 | `1b4eba1475fc8c8b93486d6c9cfbe445bc4f0804ce588a8e108b519ac1d8d638` |
| 20:58 | `e05dc59928a2a48f3744f9cf19d9799e3e136a4345c6874b656fe41ef52e24af` |
| 20:59 | `160746b833b6987b9ecdd1ef49303c96b66eabce148a54977bc261139811b35b` |
| 20:60 | `f7b630ac5f18f132e29dffcdf8b3667168a5901187ce16449276a12fe49f4af5` |
| 20:63 | `610aef63e985ba4d205e879fe0637ee159767656e7ff771c4ebc6d7c38f4f5ac` |
| 20:64 | `9ca9ab3fe0044b1e8db40e7aac8ae2a3d029bc86d4e3224545e61ef8beab31d6` |
| 20:65 | `fce05dfecffc3ad9b7cf36dcfac74b30300977486693757512b2eacbdad2ea95` |
| 20:68 | `2f44c48a89fc9d8a490800eec5d580d1bb77927a3fe6818bee3a16cd212985f9` |
| 20:69 | `a49e80f7ea777b5f67f79ced1e3dd4dbc26b85b693a36d98d058dfcae08a03ff` |
| 20:70 | `a312a2962d8865ba8970f15d493d46e348c845f7176eaa17aa48c415b1581f2b` |
| 20:71 | `41683b8f57bbec1917fab30dbaf795dfff2881ebc6184b40b806b45e7104fa1d` |
| 20:72 | `d4724510fb5794f439afcc77579687d6767d5e4ecdbe6f36d80f9e0887cc5c16` |
| 20:73 | `8abee4fd76e7a41e84de305822e9d55fba43fc10da5a7f44cb118189b48e9546` |
| 20:76 | `924c0a82f04bd3ef5064d3b9fa8acc3e09dff23b7c2326b7873f062c257c17f6` |
| 20:77 | `2042d97ccda969d15898fe6e4d29b700bf5b5b29197570f0c77892073bf8e5d1` |
| 20:81 | `ab09a7f98e6606319e6833fd6587724b5f802376afe5d66b476d9ac0ad95cdac` |
| 20:83 | `2dd8c698ebf5cbd549ad0ebc84e7386d9a6a43e34c3fadb40a11442649a6fab5` |
| 20:84 | `2b52ef2e8fcc84d8ff9e0ba7b6f7c9bb8b9d8a6c120df4491310032f06c6d75f` |
| 20:85 | `875e68eb44f4195ab481cd2ccd2bd7f676bd3f36374f62baf7337964eb71a696` |
| 20:86 | `40afddab302a4a1cff6e42d76fbe7fecd891a98cfb5ed22fc9e811ecd1de796a` |
| 20:87 | `0eaf362d52808bcb0904a99da0d5fbd8586aad60e005355081faa5dc2385c608` |
| 20:88 | `525027b5d96a4cd4da19886db28851881cf9018cc33db6d60d5a00f512e32d99` |
| 20:90 | `1d6b1e7aa074c68c5f9f9271a299815da93b2b1da0c8b7093e971e03b6bd8e37` |
| 20:93 | `6ca23db58c1a70de7cb781a85529d8c18a7b612e3b9653a0d486e3954db07ed1` |
| 20:94 | `d4b8ca2730054a90b7603fb005385954fde28ebe8a9e3cef290f992d2d0be376` |
| 20:96 | `45d5b80260013181ee85057531ff724037ca22be64bacc8cf242e878e5d3a5b4` |
| 20:97 | `b800a8c0dd53b683fd826cb3b4d709e4b9f8200401c1c12f67f03b8a0c288415` |
| 20:98 | `02474a9a8bec8785a720d50683cc3481e0df96d230b38805ed3016c8f8a382d5` |
| 20:100 | `52e31fac00873ea286258387f10cbdc3739df62561cace9c53971dfaa37877c6` |
| 20:101 | `b0a0af2bb07550a53132bd2296c1cec8775cd74962132cf9ed5e9069ad39fa97` |
| 20:103 | `dcc96e89f543554f273f2e414ed72ff26e23bee2d4b56f77e16f72b4b7de5a52` |
| 20:104 | `5a08273a48640d93b55c50aa22799adf41e0425e98dc8372003239adfc2ff4bf` |
| 20:105 | `2cefc0232ff81cd0cbc0420111fcb25e859c8e10ccf115f0a3f1dff903ba03ef` |
| 20:106 | `621739406daaf1dec4d65e81f51bb469803c6162a5149c2f51b07a1f042edacf` |
| 20:107 | `ba0c8aa3fd7682c1ec899d0710effcdba7e89b38fa3e2a70deb639d14a10f9bb` |
| 20:108 | `16829c5c0ed885fd5f932742548514f5a1c7913a85ca3fbac401fb4764f01bcf` |
| 20:110 | `2fe67b834e53b471ae21f2d0be4399e70972c4cc0c9d8f72d5d622374fb8a129` |
| 20:111 | `6e2ee06866d593437f107a412e40ac59bbcf659e125520e0a6e5f268efdd083b` |
| 20:114 | `effd33ffb06fba38d98781266c46fa75efbd1f7e520dc74fae28b5a485d3636b` |
| 20:115 | `668c1d240a0a67e636b32e3f7f3e61ec63f6e64dcd4aa3dcf5510f549d06f4ab` |
| 20:117 | `cc1377086261eb56a95579a6d6cc250a2da63b5977f6c894543bf5e53ff41143` |
| 20:118 | `a600d9ba59273fe6eb81e84078e15845c65fa1dc936199d9244a0d165be978e8` |
| 20:119 | `22a7e2e371be4daf2700340fe7b5f0c21b88d433336c10929816e8e83c2968a6` |
| 20:120 | `035cf432bebea747d3f9508f4bc4bc34ae5234825f149787aeba4903174fcec9` |
| 20:121 | `8b037f6dbb1620784a08fb2df9eb23e9e8f679dfdba7b1fc6d301b2ededca4f9` |
| 20:123 | `e27768ed9a7d85d4f926b6b38106c598819ae5c1180295c0477fe06e441cbcf5` |
| 20:124 | `e5c5e5b87b4ffbfd54480c82eba31dda9207c30b91a4c9bfd6bb64a429cb13d1` |
| 20:126 | `517f33b9131ea853d936f41cdcc02dd4ca6e35f6b92b59e2c04b224007eddc44` |
| 20:128 | `1836c52f359e2c39ef353562083fb6e1d8c10ffaada7a9878ccbd5e98d6f4ca1` |
| 20:134 | `bf541c0032d7eeedf021ba6467ff87bd21b0e1e4761087976545e3fb7d5add0b` |

## Comparison with the previously open Para 16 review

The later-discovered PR 151 was independently compared read-only against our committed Maryam revision. Its source was commit `f702631177611597ce07e7cbb35ab86387baa2f9`; our comparison source was commit `6763c2f1a45a624e42101b5e4173bf72e93674db`. All **64 differing source rows** were read with canonical Arabic, full Hindi, all differing base/context/note cards, changed spans, refined clause notes and editorial metadata. The other **34 rows** were established as equal by parsed JSON comparison; this is not a claim of another complete 98-ayah independent reading. The first note display did not include source clause notes, so those notes were explicitly reopened and read before accepting the comparison.

The exact differing references were 19:2,3,4,5,6,7,8,9,12,13,14,17,18,19,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,38,39,40,42,43,45,48,50,53,55,58,59,60,61,64,65,67,70,71,72,75,80,81,82,84,85,86,87,90,91,92,93,94,97.

The comparison recovered five useful literal-card refinements without changing any complete Hindi paragraph: **यह्या** as the name's base at 19:7; **हुक्म देता है** for the imperfect verb at 19:55, with its habitual-past construction explained; **उस तक पहुँचने वाला** at 19:71, keeping Jahannam as the explicit contextual referent; **उनके ख़िलाफ़** at 19:82; and **वे हक़ रखते हैं** at 19:87. Inherited editorial metadata at 19:13, 19:58, 19:64 and 19:71 was corrected to match the actual continuation target, repeated-noun owner, speaker note and neutral-reaching wording.

The complete follow-up rows **19:7,13,55,58,64,71,82,87** were reread after these changes. During that final reading, 19:55's coordinated **नमाज़ और ज़कात का** was given the same narrow shared case-marker treatment as 19:31: only **का** is shared with the prayer word; its primary reverse owner stays the zakat word. This additional span correction was approved by the parent, reread in the final expanded row, and covered by two forward cases, two reverse cases and an explanatory card case. Every other Hindi span and all full paragraphs remain identical to the pre-comparison accepted revision.

Our accepted changes were retained where the earlier PR still had broader grouped selections at 19:5,26,59,70, the attached **के** ownership at 19:34, missing narrowly shared case markers at 19:31/58, malformed cards at 19:7/9/67/94, or the singular **प्यासा** for plural people at 19:86. Other differences were acceptable contextual alternatives or additional explanation; they were not imported as stylistic rewrites. No refined clause-boundary change was needed from that comparison.

The parent and an independent peer then identified the omitted attached plural pronoun in 19:58 `عَلَيْهِم`. Its final literal base is **उन पर**, while contextual **पर** and the existing **जिन पर** spans stay unchanged. An explicit antecedent note and authored card case were added, and the complete final 19:58 row was read once more.

## Parent independent approval of the final follow-up

On 2026-12-08, the parent reviewer independently read the complete Arabic, Hindi paragraphs, cards, ownership spans and clauses of all eight follow-up rows below. After the final attached-pronoun correction, the parent reread and accepted 19:58 again. The parent explicitly approved all eight final rows at source file SHA-256 `41638520a3d77982052633be344f74fac709bbcd1c7604684b76081ab4eda10a`. This is a separate reported parent review, not a second full-surah reading by this assigned reviewer.

| Final approved row | Canonical JSON SHA-256 |
| --- | --- |
| 19:7 | `c48c1fea0048d51171aeab49a26d6345b9a75f866c036e576223bd29060bad5c` |
| 19:13 | `34e8821d6af80f96d681a39398de4b9a4abd48008d2d62ec40b1b963b40fd7b8` |
| 19:55 | `6459e4ee13b0cfc0fe4f83508167ac377b67c47628a52dfa389a5ff8fa7cfe2e` |
| 19:58 | `fdccf3b5a9a524af47571697cf09e2c93aee7dfcf556d85dd549c5e5a8542c5d` |
| 19:64 | `3d1c9145c38217fd6fce540910ba7031edc24a7c47f92ccd2b09fc77af6f0680` |
| 19:71 | `fd992135963e7c8441e5478af47cd5cd39413d49c941857a88be5285a92f66ab` |
| 19:82 | `e1ac329508f838adbfebf1e80c040966eb46eb0b2def2a84a47e71c41a2ece75` |
| 19:87 | `9e184c889d9709c747d5c05a20a597cac66ac085d61078107e92d4a0205f6b93` |
