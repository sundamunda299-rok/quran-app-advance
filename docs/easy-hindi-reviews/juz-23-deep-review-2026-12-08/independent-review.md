# Para 23 independent second review

## Scope and actual method

I independently read every ayah in 36:28–83, 37:1–182, 38:1–88, and 39:1–31: **357 ayahs and 2,628 Arabic written word positions**. The first reading used compact displays of each Arabic word, its Hindi context meaning, the full Hindi sentence, and every primary Hindi span. A second data-shape inspection revealed the compact display had omitted `sharedLinkIds`; I then explicitly read all **41 existing shared spans** and corrected the preliminary messages. Those restriction particles and resumptive pronouns are not falsely counted as missing.

I separately read every differing base meaning and non-template word note, deduplicating only identical explanatory text after reading its associated references, as well as all glossary/editorial notes and summaries. Formatting scripts only displayed existing content and counted coverage; they did not determine semantic correctness. The source scripts were authored only after this full reading. This is an independent AI review, not a human scholarly certification. Native simulation, reader tests, lint, builds and merge are the lead agent's responsibility; this report makes no claim that I ran those gates.

The unchanged source files at the start were byte-identical between the older checkout and the new checkout based on main `452e5d3`. Baseline source has 31 multi-position groups across the full para. The owned implementation changes only surah-036 scope 36:28–83 and surah-037; parent owns surah-038/039 and build/test integration.

## Main decisions

- Preserve natural Hindi and singleton Arabic identities. A genuinely inseparable Hindi grammatical fragment may have documented narrow sharing; this does not justify selecting neighboring Arabic words together.
- Existing shared negation-plus-exception forms (e.g. 36:29, 37:15, 38:70), 37:51 मेरा, 38:41 मुझे, and 39:3 co-reference must not be mislabeled as unlinked.
- Add missing repeated subject ownership only to the precise Hindi pronoun. Full local verb cards retain attached हम/हमने/मैं/तुम while Hindi says it once naturally.
- Keep a proper name one name, even where canonical written tokens are two. Do not invent separate lexical meanings.
- Preserve accepted exegetical alternatives and explicitly mark supplied elliptical predicates; do not change translations merely to force one-to-one grammar.
- Explain cross-ayah continuations and keep vocatives/oaths with their associated complete statement.

## Independently checked references

- https://quran.ksu.edu.sa/tafseer/katheer/sura38-aya19.html — directly supports obedience and accompanying David in praise; no correction needed to that interpretation.
- https://quran.ksu.edu.sa/tafseer/katheer/sura37-aya141.html — drawing lots and losing the draw supports the plain Hindi clarification; the note does not claim a particular material for ancient lots.
- https://quran.ksu.edu.sa/tafseer/tabary/sura38-aya70.html — retrieved via search after direct opening failed; discusses both revelation/warner grammatical analyses.
- https://corpus.quran.com/translation.jsp?chapter=38&verse=70 — established warning/revelation translations match the current chosen meaning.
- https://quran.ksu.edu.sa/tafseer/katheer/sura39-aya7.html and https://corpus.quran.com/translation.jsp?chapter=39&verse=7 — thanklessness/disbelief are established renderings; no unsupported main-text replacement recommended.

## Authored changes and independent regression expectations

Authored 87 rows in owned files, mostly continuation explanations and precise pronoun cards. All 14 multi-position groups in these owned ranges are removed. Important main-text changes are 36:31 (explicit partitive), 36:34 (springs/source relation), 37:6/8 (nearest/highest), 37:60/106 (separate demonstrative/emphasis), 37:78/108/119/129/136 (first-plural subject), 37:141 (plain drawing-lots wording), and 37:147 (hundred/thousand). Existing full spelling of 37:130 stays unchanged.

I reread all changed 36/37 rows, their edited Hindi spans and custom notes after applying edits. Authoring integrity checks confirmed no changes in 36:1–27, complete singleton coverage, no cross-clause shared IDs, no whitespace-only touch targets and equality between stored Hindi paragraphs and concatenated spans. Independent handwritten expected cases are in `/tmp/para23-review/peer-cases36-37.json` (42 literal span cases, 17 reverse ownership cases, 18 card cases, and 3 clause-boundary cases). They were not generated from compiled output. Lead should cross-review and run all app/data gates.

## Per-ayah reading ledger

Every row below was read as described above. “Read; retained” means no additional defect was recorded after checking the complete sentence, every Arabic context/base meaning and all relevant notes; it does not mean a script certified semantics.

| Ayah | Arabic positions | Observation |
|---|---:|---|
| 36:28 | 13 | Split min/badihi; retain only narrow shared temporal बाद. |
| 36:29 | 8 | Read; retained. |
| 36:30 | 11 | Read; retained. |
| 36:31 | 11 | Partitive min is separately expressed as में से; पीढ़ियों owns noun only. |
| 36:32 | 6 | Read; retained. |
| 36:33 | 10 | Read; continuation or exact subject/card refinement authored. |
| 36:34 | 10 | Separate spring noun and source preposition; supplied पानी explained. |
| 36:35 | 8 | Read; retained. |
| 36:36 | 13 | Separate conjunctive/partitive morpheme from self pronoun, including Hindi उनमें. |
| 36:37 | 9 | Read; retained. |
| 36:38 | 8 | Read; retained. |
| 36:39 | 7 | Read; retained. |
| 36:40 | 15 | Read; retained. |
| 36:41 | 8 | Read; continuation or exact subject/card refinement authored. |
| 36:42 | 6 | Singleton Arabic IDs; only जैसी legitimately shared for partitive comparison. |
| 36:43 | 9 | Read; continuation or exact subject/card refinement authored. |
| 36:44 | 6 | Read; continuation or exact subject/card refinement authored. |
| 36:45 | 11 | Separate तुम्हारे/आगे; explain omitted response and next verse. |
| 36:46 | 11 | Read; retained. |
| 36:47 | 24 | Read; retained. |
| 36:48 | 7 | Read; retained. |
| 36:49 | 8 | Read; retained. |
| 36:50 | 7 | Read; retained. |
| 36:51 | 10 | Read; retained. |
| 36:52 | 12 | Read; retained. |
| 36:53 | 10 | Read; retained. |
| 36:54 | 11 | Read; continuation or exact subject/card refinement authored. |
| 36:55 | 7 | Read; retained. |
| 36:56 | 7 | Read; retained. |
| 36:57 | 6 | Read; retained. |
| 36:58 | 5 | Read; retained. |
| 36:59 | 4 | Read; retained. |
| 36:60 | 13 | Read; retained. |
| 36:61 | 5 | Read; retained. |
| 36:62 | 8 | Read; continuation or exact subject/card refinement authored. |
| 36:63 | 5 | Read; retained. |
| 36:64 | 5 | Read; retained. |
| 36:65 | 11 | Read; continuation or exact subject/card refinement authored. |
| 36:66 | 9 | Singleton Arabic IDs; preposition absorbed only in मिटा; subject preserved. |
| 36:67 | 10 | Read; continuation or exact subject/card refinement authored. |
| 36:68 | 7 | Read; continuation or exact subject/card refinement authored. |
| 36:69 | 12 | Read; retained. |
| 36:70 | 8 | Read; continuation or exact subject/card refinement authored. |
| 36:71 | 12 | Read; continuation or exact subject/card refinement authored. |
| 36:72 | 6 | Read; retained. |
| 36:73 | 6 | Read; retained. |
| 36:74 | 7 | Separate के/सिवा in compound prepositional construction. |
| 36:75 | 7 | Read; retained. |
| 36:76 | 9 | Read; retained. |
| 36:77 | 11 | Read; continuation or exact subject/card refinement authored. |
| 36:78 | 11 | Read; retained. |
| 36:79 | 10 | Read; retained. |
| 36:80 | 11 | Read; continuation or exact subject/card refinement authored. |
| 36:81 | 14 | Infinitive marker owns करने, narrowly shared with lexical verb. |
| 36:82 | 10 | Read; retained. |
| 36:83 | 8 | Read; retained. |
| 37:1 | 2 | Read; retained. |
| 37:2 | 2 | Read; continuation or exact subject/card refinement authored. |
| 37:3 | 2 | Read; continuation or exact subject/card refinement authored. |
| 37:4 | 3 | Read; retained. |
| 37:5 | 7 | Read; continuation or exact subject/card refinement authored. |
| 37:6 | 6 | Nearest sky: सबसे क़रीब; first-person subject preserved in verb card. |
| 37:7 | 5 | Read; continuation or exact subject/card refinement authored. |
| 37:8 | 9 | Highest assembly: सबसे ऊँची; contextual explanation retained. |
| 37:9 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:10 | 7 | Read; continuation or exact subject/card refinement authored. |
| 37:11 | 12 | Read; continuation or exact subject/card refinement authored. |
| 37:12 | 3 | Read; retained. |
| 37:13 | 4 | Read; retained. |
| 37:14 | 4 | Read; retained. |
| 37:15 | 6 | Read; retained. |
| 37:16 | 7 | Read; continuation or exact subject/card refinement authored. |
| 37:17 | 2 | Read; continuation or exact subject/card refinement authored. |
| 37:18 | 4 | Read; retained. |
| 37:19 | 7 | Read; retained. |
| 37:20 | 5 | Read; retained. |
| 37:21 | 7 | Read; retained. |
| 37:22 | 7 | Read; retained. |
| 37:23 | 7 | Separate min/dun; first clause continues worship from preceding verse. |
| 37:24 | 3 | Read; retained. |
| 37:25 | 4 | Read; retained. |
| 37:26 | 4 | Read; retained. |
| 37:27 | 5 | Read; retained. |
| 37:28 | 6 | Read; continuation or exact subject/card refinement authored. |
| 37:29 | 5 | Read; retained. |
| 37:30 | 10 | Read; retained. |
| 37:31 | 6 | Read; retained. |
| 37:32 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:33 | 5 | Read; retained. |
| 37:34 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:35 | 10 | Read; retained. |
| 37:36 | 6 | Read; retained. |
| 37:37 | 5 | Read; retained. |
| 37:38 | 4 | Read; retained. |
| 37:39 | 6 | Read; continuation or exact subject/card refinement authored. |
| 37:40 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:41 | 4 | Read; retained. |
| 37:42 | 3 | Read; continuation or exact subject/card refinement authored. |
| 37:43 | 3 | Read; continuation or exact subject/card refinement authored. |
| 37:44 | 3 | Read; continuation or exact subject/card refinement authored. |
| 37:45 | 5 | Read; retained. |
| 37:46 | 3 | Read; continuation or exact subject/card refinement authored. |
| 37:47 | 7 | Read; retained. |
| 37:48 | 4 | Read; retained. |
| 37:49 | 3 | Read; retained. |
| 37:50 | 5 | Read; retained. |
| 37:51 | 7 | Existing narrow मेरा sharing between inni/li is semantically sound; retained. |
| 37:52 | 4 | Read; retained. |
| 37:53 | 7 | Read; continuation or exact subject/card refinement authored. |
| 37:54 | 4 | Read; retained. |
| 37:55 | 5 | Read; retained. |
| 37:56 | 5 | Oath and ensuing assertion kept in one clause. |
| 37:57 | 6 | Read; retained. |
| 37:58 | 3 | Replace irrelevant generic Allah pronoun note with human speaker in Paradise. |
| 37:59 | 6 | Same human speaker correction; exception continues preceding verse. |
| 37:60 | 5 | यह and ही receive separate singleton owners. |
| 37:61 | 4 | Read; retained. |
| 37:62 | 6 | Read; retained. |
| 37:63 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:64 | 6 | Read; retained. |
| 37:65 | 4 | Read; retained. |
| 37:66 | 6 | Read; retained. |
| 37:67 | 7 | Read; retained. |
| 37:68 | 5 | Read; retained. |
| 37:69 | 4 | Read; retained. |
| 37:70 | 4 | Read; retained. |
| 37:71 | 5 | Read; retained. |
| 37:72 | 4 | Read; retained. |
| 37:73 | 5 | Read; retained. |
| 37:74 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:75 | 5 | Read; retained. |
| 37:76 | 5 | Read; retained. |
| 37:77 | 4 | Read; retained. |
| 37:78 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:79 | 5 | Read; retained. |
| 37:80 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:81 | 4 | Read; retained. |
| 37:82 | 3 | Read; retained. |
| 37:83 | 4 | Read; retained. |
| 37:84 | 5 | Read; continuation or exact subject/card refinement authored. |
| 37:85 | 6 | Read; continuation or exact subject/card refinement authored. |
| 37:86 | 5 | Read; retained. |
| 37:87 | 4 | Read; retained. |
| 37:88 | 4 | Read; retained. |
| 37:89 | 3 | Read; retained. |
| 37:90 | 3 | Read; retained. |
| 37:91 | 6 | Read; retained. |
| 37:92 | 4 | Read; retained. |
| 37:93 | 4 | Read; retained. |
| 37:94 | 3 | Read; retained. |
| 37:95 | 4 | Read; retained. |
| 37:96 | 4 | Read; retained. |
| 37:97 | 7 | Read; retained. |
| 37:98 | 5 | Read; retained. |
| 37:99 | 6 | Read; retained. |
| 37:100 | 5 | Vocative and following prayer kept in one complete clause. |
| 37:101 | 3 | Read; retained. |
| 37:102 | 26 | Four complete dialogue clauses; both first-person verbs retain narrow मैं sharing. |
| 37:103 | 4 | Continuation into divine call; stale glossary lookup corrected. |
| 37:104 | 3 | Read; continuation or exact subject/card refinement authored. |
| 37:105 | 7 | Read; continuation or exact subject/card refinement authored. |
| 37:106 | 5 | यह and ही/थी separately owned. |
| 37:107 | 3 | Read; retained. |
| 37:108 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:109 | 3 | Read; retained. |
| 37:110 | 3 | Read; retained. |
| 37:111 | 4 | Read; retained. |
| 37:112 | 5 | Read; retained. |
| 37:113 | 10 | Read; retained. |
| 37:114 | 5 | Read; retained. |
| 37:115 | 5 | Read; retained. |
| 37:116 | 4 | Read; retained. |
| 37:117 | 3 | Read; retained. |
| 37:118 | 3 | Read; retained. |
| 37:119 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:120 | 4 | Read; retained. |
| 37:121 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:122 | 4 | Read; retained. |
| 37:123 | 4 | Read; retained. |
| 37:124 | 5 | Read; retained. |
| 37:125 | 5 | Read; retained. |
| 37:126 | 5 | Read; continuation or exact subject/card refinement authored. |
| 37:127 | 3 | Read; retained. |
| 37:128 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:129 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:130 | 4 | Two orthographic pieces retain one proper name; contiguous इल/यासीन Hindi. |
| 37:131 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:132 | 4 | Read; retained. |
| 37:133 | 4 | Read; retained. |
| 37:134 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:135 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:136 | 3 | Restore explicit first-plural हमने in main and word card. |
| 37:137 | 4 | Read; retained. |
| 37:138 | 3 | Read; continuation or exact subject/card refinement authored. |
| 37:139 | 4 | Read; retained. |
| 37:140 | 5 | Read; continuation or exact subject/card refinement authored. |
| 37:141 | 4 | Plain explanation of drawing lots using पर्चियाँ/नाम चुनना; primary tafsir checked. |
| 37:142 | 4 | Read; retained. |
| 37:143 | 5 | Read; continuation or exact subject/card refinement authored. |
| 37:144 | 6 | Read; continuation or exact subject/card refinement authored. |
| 37:145 | 4 | Read; retained. |
| 37:146 | 5 | Read; retained. |
| 37:147 | 6 | Hundred and thousand separately owned; सौ हज़ार = one lakh explained. |
| 37:148 | 4 | Read; retained. |
| 37:149 | 5 | Read; retained. |
| 37:150 | 6 | Read; retained. |
| 37:151 | 5 | Read; retained. |
| 37:152 | 4 | Read; retained. |
| 37:153 | 4 | Read; retained. |
| 37:154 | 4 | Read; retained. |
| 37:155 | 2 | Read; retained. |
| 37:156 | 4 | Read; retained. |
| 37:157 | 5 | Read; retained. |
| 37:158 | 10 | Read; retained. |
| 37:159 | 4 | Read; retained. |
| 37:160 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:161 | 3 | Read; continuation or exact subject/card refinement authored. |
| 37:162 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:163 | 5 | Read; continuation or exact subject/card refinement authored. |
| 37:164 | 6 | Read; retained. |
| 37:165 | 3 | Angel speaker identified in pronoun cards. |
| 37:166 | 3 | Angel speaker identified in pronoun cards. |
| 37:167 | 3 | Read; continuation or exact subject/card refinement authored. |
| 37:168 | 6 | Singleton law/anna; natural अगर retained as narrowly shared conditional. |
| 37:169 | 4 | Read; continuation or exact subject/card refinement authored. |
| 37:170 | 4 | Read; retained. |
| 37:171 | 5 | Read; retained. |
| 37:172 | 3 | Read; continuation or exact subject/card refinement authored. |
| 37:173 | 4 | Read; retained. |
| 37:174 | 4 | Read; retained. |
| 37:175 | 3 | Read; retained. |
| 37:176 | 2 | Read; retained. |
| 37:177 | 6 | Read; retained. |
| 37:178 | 4 | Read; retained. |
| 37:179 | 3 | Read; retained. |
| 37:180 | 6 | Read; retained. |
| 37:181 | 3 | Read; retained. |
| 37:182 | 4 | Read; retained. |
| 38:1 | 4 | Read; retained. |
| 38:2 | 6 | Read; retained. |
| 38:3 | 10 | Two compound groups need singleton identities; parent implements. |
| 38:4 | 10 | Read; retained. |
| 38:5 | 8 | Read; retained. |
| 38:6 | 12 | Read; retained. |
| 38:7 | 10 | Read; retained. |
| 38:8 | 15 | Read; retained. |
| 38:9 | 7 | Read; retained. |
| 38:10 | 10 | Read; retained. |
| 38:11 | 6 | Read; retained. |
| 38:12 | 8 | Read; retained. |
| 38:13 | 7 | Read; retained. |
| 38:14 | 7 | Three-word negation/exception group needs singleton identities and honest shared scope. |
| 38:15 | 10 | Read; retained. |
| 38:16 | 8 | Read; retained. |
| 38:17 | 11 | Read; retained. |
| 38:18 | 7 | Read; retained. |
| 38:19 | 5 | Obedience interpretation directly verified in Ibn Kathir; retain meaning. |
| 38:20 | 6 | Split clear-decision/speech group; parent implements. |
| 38:21 | 7 | Read; retained. |
| 38:22 | 23 | Read; retained. |
| 38:23 | 15 | 99 is genuine combined numeral, not two independent number meanings; retain natural Hindi or explain addition. |
| 38:24 | 32 | Read; retained. |
| 38:25 | 9 | Read; retained. |
| 38:26 | 30 | Read; retained. |
| 38:27 | 16 | Read; retained. |
| 38:28 | 13 | Read; retained. |
| 38:29 | 9 | Read; retained. |
| 38:30 | 7 | Read; retained. |
| 38:31 | 6 | Read; retained. |
| 38:32 | 11 | Sun referent is supplied from context and acknowledged in note; retained interpretation. |
| 38:33 | 6 | Stroke interpretation and alternate striking reading are acknowledged; no ungrounded replacement. |
| 38:34 | 9 | Read; retained. |
| 38:35 | 15 | Compound min/badi requires singleton IDs and narrow temporal sharing. |
| 38:36 | 8 | Read; retained. |
| 38:37 | 4 | Read; retained. |
| 38:38 | 4 | Read; retained. |
| 38:39 | 7 | Read; retained. |
| 38:40 | 6 | Read; retained. |
| 38:41 | 11 | Existing narrow मुझे shared by anni/massani correct; retain. |
| 38:42 | 6 | Read; retained. |
| 38:43 | 10 | Read; retained. |
| 38:44 | 14 | Read; retained. |
| 38:45 | 8 | Read; retained. |
| 38:46 | 5 | Read; retained. |
| 38:47 | 5 | Read; retained. |
| 38:48 | 8 | Proper name dhul-kifl should use separate written-position identities without inventing new meaning. |
| 38:49 | 6 | Read; retained. |
| 38:50 | 5 | Read; retained. |
| 38:51 | 7 | Read; retained. |
| 38:52 | 4 | Read; retained. |
| 38:53 | 5 | Read; retained. |
| 38:54 | 7 | Read; retained. |
| 38:55 | 5 | Supplied predicate expands demonstrative; retain natural Hindi but honest full context card and visible ellipsis note. |
| 38:56 | 4 | Read; retained. |
| 38:57 | 4 | Read; retained. |
| 38:58 | 4 | Separate min/type phrase; parent implements. |
| 38:59 | 10 | Read; retained. |
| 38:60 | 11 | Read; retained. |
| 38:61 | 11 | Read; retained. |
| 38:62 | 10 | Read; retained. |
| 38:63 | 6 | Read; retained. |
| 38:64 | 6 | Read; retained. |
| 38:65 | 11 | Read; retained. |
| 38:66 | 7 | Read; retained. |
| 38:67 | 4 | Read; retained. |
| 38:68 | 3 | Read; retained. |
| 38:69 | 9 | Read; retained. |
| 38:70 | 8 | Existing warning/revelation reading supported by primary Tabari alternatives and Corpus translations; no semantic reversal needed. |
| 38:71 | 9 | Read; retained. |
| 38:72 | 9 | Keep created/honored spirit note; singleton word identities must preserve theology and natural grammar. |
| 38:73 | 4 | Read; retained. |
| 38:74 | 6 | Read; retained. |
| 38:75 | 14 | Nominalizing an + sajda verb should retain exact singleton identities. |
| 38:76 | 10 | Read; retained. |
| 38:77 | 5 | Read; retained. |
| 38:78 | 6 | Read; retained. |
| 38:79 | 6 | Read; retained. |
| 38:80 | 4 | Read; retained. |
| 38:81 | 4 | Read; retained. |
| 38:82 | 4 | Read; retained. |
| 38:83 | 4 | Read; retained. |
| 38:84 | 4 | Read; retained. |
| 38:85 | 7 | Read; retained. |
| 38:86 | 10 | Read; retained. |
| 38:87 | 5 | Read; retained. |
| 38:88 | 4 | Read; retained. |
| 39:1 | 6 | Read; retained. |
| 39:2 | 10 | Read; retained. |
| 39:3 | 33 | Existing shared particles are not missing. Split relative जिन versus postposition पर; document huwa co-reference; separate min/dun. |
| 39:4 | 16 | Read; retained. |
| 39:5 | 23 | Read; retained. |
| 39:6 | 36 | Eight animal individuals/four male-female pairs is correct; separate min/bad temporal group. |
| 39:7 | 31 | Thanklessness and disbelief are both established renderings; do not force unsupported correction. |
| 39:8 | 34 | Both remembered affliction and remembered Lord readings acknowledged in note; separate min/qabl. |
| 39:9 | 24 | Elliptical comparison supplied in Hindi; explicit omission note and honest card needed, not deletion. |
| 39:10 | 21 | Read; retained. |
| 39:11 | 9 | Read; retained. |
| 39:12 | 5 | Read; retained. |
| 39:13 | 9 | Read; retained. |
| 39:14 | 6 | Read; retained. |
| 39:15 | 19 | Threat, not worship permission, already explained; separate min/dun. |
| 39:16 | 16 | Read; retained. |
| 39:17 | 12 | An is already narrowly shared on इबादत, not missing. Review attribution to nominalized verbal phrase. |
| 39:18 | 13 | Read; retained. |
| 39:19 | 10 | Elliptical rhetorical question supplied from following rescue question; preserve clear note. |
| 39:20 | 20 | Separate upper-direction min/fawq while retaining natural Hindi. |
| 39:21 | 31 | Read; retained. |
| 39:22 | 20 | Elliptical comparison and hard-heart idiom require clear visible note. |
| 39:23 | 34 | Read; retained. |
| 39:24 | 13 | Face as shield is an attempted defense, not successful escape; supplied comparison must remain explicitly contextual. |
| 39:25 | 10 | Separate min/qabl temporal group. |
| 39:26 | 12 | Read; retained. |
| 39:27 | 11 | Read; retained. |
| 39:28 | 7 | Separate negation and possessor-word in compound description. |
| 39:29 | 19 | Shared versus sole ownership parable correct; Hindi can be made more natural without adding doctrine. |
| 39:30 | 4 | Read; retained. |
| 39:31 | 7 | Read; retained. |

## Final cross-review of the lead agent's source changes

I independently read all **70 changed rows in surah 38 and 39** after implementation, including every Arabic position, final Hindi sentence, primary and shared spans, local card overrides, clause notes, glossaries and editorial notes. This complements the lead agent's independent cross-reading of all 87 changed rows in my owned surahs 36 and 37.

The cross-review found and resolved these additional concrete defects:

- **38:3:** the draft feminine पीढ़ियों was followed by masculine कितनों. The final sentence uses **पीढ़ियों में से कितनी ही हमने मिटा दीं**, with matching cards.
- **38:62 word 8:** the base sense of the imperfect नअुद्दुहुम is now **हम उन्हें गिनते हैं**; its contextual past remains **हम जिन्हें गिनते थे**, because कुन्ना supplies the past setting.
- **39:22:** the corrected main meaning **अल्लाह की याद के प्रति सख़्त** now also appears in the summary and clause note. The attached pronoun in सद्रहु has precise ownership: **जिस** remains with the relative question and **का** plus **सीना** with word 4. The card explicitly retains **उसका सीना**.
- **39:28:** the drafted oblique टेढ़ेपन was corrected to the subject form **टेढ़ापन**, giving **जिसमें कोई टेढ़ापन नहीं है**.
- **36:36 word 10:** the cross-reviewed standalone card is simplified to **खुद वे / वे स्वयं**, while the natural main sentence remains unchanged.

I re-inspected the exact final source entries after the lead agent applied these corrections. The parenthetical/elliptical comparisons in 38:55 and 39:9/22/24 remain clearly documented contextual completions; the spelling pieces in the single proper names, inseparable numeral, and narrow grammatical sharing are retained with their explanations.

## Exact retained-oracle migration

The existing Para 23–24 fixtures require **12 literal and 8 card/note replacements**, all inside Para 23; neither existing reverse case changes. The replacements preserve each old case's ayah and Arabic word, explicitly explain each correction, and leave every Para 24 case untouched. The proposal is in `/tmp/para23-review/old-fixture-replacements.json`. My separately authored 42 literal, 17 reverse, 18 card and 3 clause cases are in `/tmp/para23-review/peer-cases36-37.json`; their anchor contexts were manually chosen, and duplicate-pronoun occurrences such as the two मैं in 37:102 are distinguished explicitly.

## Final cross-review of the other editor

Independently reread all 70 changed rows in38/39 against their Arabic tokens, Hindi segments, cards and clause notes. Caught and corrected feminine agreement in38:3, standalone imperfect base in38:62w8, the summary and possessive suffix in39:22, and the direct noun form in39:28. The root editor also independently reread all87 changed36/37 rows. The root subsequently simplified36:36w10 and replaced a heavy conjunction in its note; these are editorial refinements, not additional semantic reading credit.
