# Para 25: two complete readings and exact word selections

The root reviewer and one independent reviewer each read **all 246 ayahs,
2,668 body Arabic words and 16 opening words**, from **41:47 through 45:37**.
The first reading used accepted main `f13af502fe8d548843f4d1f4b8dbe600d68237b4`.
The publication integrates accepted Para 29 main
`6a36f6e8c7b39085a868179df40db60900ca5509`; its Para 25 content is identical to
that reading baseline. This is AI editorial review; no human scholar review
or physical-device test is claimed.

## Reading and language decisions

Both readers checked the canonical Arabic, the complete Hindi sentence,
individual base/context meanings, meaningful word notes, primary/shared Hindi
owners and the clause/idiom explanations. Truncated reading views were reopened.
The independent reviewer then reread every changed row and card. Validators
check the resulting evidence; they do not create a semantic reading receipt.

| Scope | Ayahs | Body Arabic words |
| --- | ---: | ---: |
| 41:47–54 | 8 | 144 |
| 42:1–53 | 53 | 860 |
| 43:1–89 | 89 | 830 |
| 44:1–59 | 59 | 346 |
| 45:1–37 | 37 | 488 |
| Total | 246 | 2,668 |

The final edit changes **165 source rows, 294 effective word cards, 48 ayahs'
clause notes and two Hindi paragraphs**. The paragraph at 43:18 now retains
the Arabic question's ellipsis, explained by 43:16–17, rather than assigning
an entire supplied predicate to one Arabic token. At 44:29, “उन्हें मोहलत
मिली थी” separates the people/past auxiliary from the respite word.

All **32 remaining two-word Arabic groups** become individual Arabic identities.
Genuine combined grammar keeps only a narrowly shared Hindi fragment: for
example, a compound place-name, a repeated subject, or the relation in a
forgiving idiom. Each Arabic tap underlines one word, and Hindi taps retain a
deterministic, independently reviewed primary owner.

Specific corrections include:

- **42:53:** “की ओर” continues the actual preposition at **42:52 word 25**.
- **43:7:** final “थे” belongs to **कानू**, separately from mocking.
- **43:57:** “मिसाल” belongs to **मसलन**, while **ज़ुरिबा** supplies “दी गई”.
- **44:5:** **इंदना** owns “हमारी ओर”; **मिन** owns “से”.
- **44:20:** final “की” carries the preposition in **बिरब्बी** and is shared
  only across the coordinated possessors.
- **45:5:** all three “में” continue **45:4 word 1, वफ़ी**; they do not belong
  to the local nouns. “उस” belongs with the relative, and “रोज़ी” with **रिज़्क़**.
- **45:14:** “कामों” comes from the earning/doing verb, not the relative **मा**.
- **45:23:** only “उसके” is shared across the two possessive nouns; the nouns
  “कान” and “दिल” remain separate.
- **45:36:** the final repeated “के लिए” refers to the initial **फ़लिल्लाह**.

Local cards choose the actual sense of ambiguous generic entries such as
“नहीं या मत”, “जो, क्या या नहीं” and “बेशक या कि”. Literal idiom meanings
remain distinct from their contextual Hindi. Defensible existing interpretive
alternatives are retained and explained. The final second reading corrected
12 relative-**मन** notes so they no longer misdescribe an object as an actor.

Clause notes explain conditions, alternatives, quotations, descriptions and
continuations across 42:33–39, 42:52–53, 43:9–14, 43:26–27, 43:33–35,
43:41–42, 43:63–70, 43:85/88–89, 44:3–7, 44:10–12, 44:22–27,
44:30–31, 44:40–57 and 45:3–5/28–35. The accepted Para 18/29 reader fixes
already make distinct clause and word notes visible together. This review
preserves that implementation and tests its actual visible TextView.

Primary references used for difficult constructions include the
[Quranic Arabic Corpus at 45:4–5](https://corpus.quran.com/wordbyword.jsp?chapter=45&verse=5),
[Ibn Kathir at 43:18](https://quran.ksu.edu.sa/tafseer/katheer/sura43-aya18.html),
and [Al-Tabari at 43:88](https://quran.com/ar/43%3A88/tafsirs/ar-tafsir-al-tabari).
The repository's unchanged Tanzil Arabic and archived translations provided
the full passage context. No Arabic text was modified.

## Independent expectations and reader coverage

| Evidence | Cases or targets |
| --- | ---: |
| Independently authored complete Arabic-to-Hindi selections | 93 |
| Independently authored local Hindi-to-Arabic targets | 90 |
| Exact previous-ayah continuation cases | 4 |
| Independently chosen base meanings | 290 |
| Exact base/context/note cases | 17 |
| All local body Hindi lexical targets | 5,684 |
| Opening Hindi targets | 48 |
| Total local Hindi targets at each width/layout | 5,732 |
| Continued Hindi targets at each width/layout | 5 |
| Meaningful Hindi targets without a source | 0 |

The native suite runs production MotionEvent paths in **Robolectric Android
API 35 with native graphics**, at **360 and 510 px**, in collapsed and expanded
Hindi layouts. All 2,684 Arabic body/opening targets are checked from clear and
different-word selections. The four continued fragments also receive taps and
holds in each layout. These are simulation tests, not an Android hardware or
emulator-session claim.

All **185 inherited native methods** remain enabled, with exactly **four new
Para 25 methods**. No predecessor fixture is dropped: the 70 revised historical
JSON expectations are explicit, reasoned transitions (22 literal selections,
21 literal cases' base metadata, 25 base cases and two note cases).
All Para 26 expectations remain unchanged. The original fixture bytes
are retained in `accepted-fixtures.json.gz` and each delta in
`fixture-lineage.json`.

The first full native run also exposed one stale inline expectation in the
inherited Para 20–30 test: it still assigned “मिसाल दी गई” to 43:57 word 2.
That assertion now requires exactly “दी गई”, and a separate assertion requires
“मिसाल” for word 5. `inline-fixture-lineage.json` preserves the old statement,
the exact replacement and its grammatical reason. The gate compares the whole
inherited method against its accepted predecessor and permits only that
reviewed replacement. An independent audit of all remaining Para 25 fixture
inputs also updated two inline note substrings to the final wording at 42:7
and 45:5, preserving their Mecca and rain explanations. These three exact
inline transitions affect two inherited methods; the other 183 method bodies
are unchanged. The gate now checks all 659 retained Para 25 JSON expectations,
including their base metadata and embedded reverse targets. All 18 Para 25
negative/coverage controls include rejection of stale inline expectations and
stale base metadata, dropped/changed inherited command arguments, reordered
setup steps and inconsistent generated SQLite metadata. The final
full 189-method native run must pass on the combined Para 25/29 app.

## Publication integrity and verification

Easy Hindi **1.3.61** preserves all canonical/attributed archives, every
accepted Para 18/22/29/30 content layer, and every source row outside Para 25.
The accepted main identity authenticates **2,326 files against its exact Git
tree**. Only explicit predecessor-to-successor hashes may advance; unknown
predecessors are rejected. New oracles, reading receipts and verifier inputs
are pinned in `scope.json`.

`prior_review.py` reconstructs accepted `6a36f6e` byte for byte and runs all
25 inherited review commands in their original order, including Para 29 gates
and the Para 18 command that replays its unchanged Para 16/22 checks. Script
paths and complete arguments are checked against that accepted workflow;
report outputs go to a temporary build directory. Hindi rebuilding and SQLite
rebuilding retain their exact positions in the accepted workflow. The rebuilt
SQLite hash must match its generated manifest, and every other manifest field
must match accepted input. Both generated output hashes must remain unchanged
through all gates. After those gates finish, only the accepted manifest input
is restored, and every accepted snapshot file is checked again. The live
combined checkout is authenticated before and after. No inherited validator or publication helper
is rewritten for Para 25.

All 189 Android methods, the complete Hindi data suite, core checks,
corpus/Hadith checks, Lint and app packaging use the current combined app.
Every content file outside Para 25 and the production reader implementation
remain byte-identical to accepted main. Both Para 25 and Para 29 retain their
single-word traversal checks, opening counts and clear/expanded selection
states in the shared native harness.

The workflow requires the full native suite and the complete offline/content
job, followed by Debug APK, Release APK, core/app Lint and Release AAB. Current
execution results are attached to the pull request's exact commit checks and
uploaded native artifacts; earlier results are not substituted for those runs.

The two full reading records are `reading-ledger.json` and
`independent-reading.json`. The latter binds all 246 final source, expanded
and runtime rows and reports zero remaining semantic findings at those hashes.
