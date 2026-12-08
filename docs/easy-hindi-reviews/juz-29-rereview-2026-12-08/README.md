# Para 29: fresh complete Arabic–Hindi rereview

Review date: 8 December 2026. Accepted predecessor:
`a7ec4bc443e1df9240c4fb827bf58cdd1d5bbc7e` (the accepted Para 28 main revision).
Publication edition: **1.3.67**.

The review covers **67:1–77:50: all 431 ayahs, 2,661 canonical body words and
the 44 opening-word occurrences across eleven surahs**. It establishes five
references with reader-visible clarity improvements. Sixteen other source rows
only correct outdated internal editorial descriptions. These are not 21 new
translation or tap defects.

## What changed and why

| Reference | Accepted correction | Selection consequence |
| --- | --- | --- |
| 69:42, word 3, كَاهِنٍ | Replace unexplained **काहिन** in the main Hindi and card with **भविष्य या छिपी बातें बताने का दावा करने वाले किसी व्यक्ति की**; explain the term in the note. | The complete longer definition remains word 3. **और न** remains word 1; **बात है** remains word 2. |
| 70:40, word 4, ٱلْمَشَٰرِقِ | Context card now says **पूरबों के**, and its note explains the shared final **के**. | The existing highlight already selected **पूरबों** and shared **के**; the card now agrees with it. |
| 76:16, word 2, مِن | Clarify that the vessels are silver and glasslike in transparency; remove an ambiguous old note referring to **चाँदी के शीशे**. | **के**, **चाँदी** and the vessel description keep their separate existing owners. |
| 76:28, word 7, بَدَّلْنَآ | Change the verb card from **हम उनकी जगह ले आएँगे** to **हम ... जगह ले आएँगे**. Explain that **उनकी** comes from following word 8, أَمْثَٰلَهُمْ. | The existing highlight was correct. The card no longer includes its neighbor's explicit pronoun. |
| 77:39 | Summary and clause explanation now say **वह चाल चलकर दिखाओ** so that **चलकर** cannot be read as literal walking. | The main Hindi and both distinct **चाल** targets stay unchanged. |

Only **69:42** changes its main Hindi paragraph:

> और न भविष्य या छिपी बातें बताने का दावा करने वाले किसी व्यक्ति की बात है। तुम कितनी कम नसीहत लेते हो!

The new description is an explanatory Hindi paraphrase. The [Quranic Arabic
Corpus](https://corpus.quran.com/wordbyword.jsp?chapter=69&verse=42) identifies
word 3 as a soothsayer; [Al-Baghawi on the same noun in
52:29](https://quran.ksu.edu.sa/tafseer/baghawy/sura52-aya29.html) explains the
claim to future information without revelation. The note distinguishes that
claim from an ordinary prediction based on observation. For 76:16, the silver
material and glasslike transparency were checked against [Ibn
Kathir](https://quran.com/al-insan/16/tafsirs/en-tafisr-ibn-kathir).

The sixteen editorial-only corrections are **67:11, 68:44, 69:17, 69:27,
69:45, 72:6, 72:17, 73:20, 74:31, 74:56, 75:16, 75:18, 75:38, 77:1, 77:3,
77:4**. Their old comments described neutral or grouped targets that no longer
matched the accepted individual-word data. The actual targets were retained.

Every primary/shared ownership identity remains unchanged. The generated
runtime and expanded export change only surahs **69, 70, 76 and 77**, plus the
publication manifests. Canonical Arabic, comparison translations, Fatiha and
all content outside Para 29 are preserved. Production reader Java is unchanged.

## Actual reading coverage

This is a new displayed reading of the current code/data, not a reuse of old
reading receipts. The two primary readers divided the range without gaps:

| Reading | Ayahs | Body words | Material actually read |
| --- | ---: | ---: | --- |
| Reviewer A, 67:1–71:28 | 206 | 1,334 | Every Arabic word, full Hindi, effective base/context/teaching note, refined clause note and primary/shared ownership. |
| Reviewer B, 72:1–77:50 | 225 | 1,327 | The same complete word, note, clause and ownership coverage. |
| Lead, 67:1–77:50 | 431 | 2,661 | Independent complete Arabic/Hindi reading, every effective base/context card, ownership and refined clause boundary; all changed notes cross-read. |

The primary readers read all unchanged notes. The lead does **not** claim a
second reading of every unchanged note. Each reader reasoned through the
displayed targets in both directions. Truncated output was redisplayed, and
the changed rows were reread after edits. The shared four-word Bismillah layer,
all eleven canonical prefixes and separate `:B:`/`:W:` routing were also read.

The per-ayah findings and final source hashes are in
`reviewer-a-reading-record.json`, `reviewer-b-reading-record.json` and
`lead-reading-record.json`. The hashes identify the accepted text; they cannot
prove that reading occurred or certify a translation. Scripts formatted the
data and checked structure. They did not decide meaning.

## Tap and highlight behavior retained

Each of the 2,661 body words has an individual Arabic link. Arabic selection
highlights all Hindi pieces genuinely supplied by that word, including shared
grammar. A Hindi tap selects that segment's primary Arabic owner. Shared Hindi
does not require selecting an unrelated neighboring Arabic word.

Three nonlocal/supplied cases need their actual behavior stated precisely:

| Hindi fragment | Exact behavior |
| --- | --- |
| **था** in 69:34 | Opens the earlier **69:33 word 2, كَانَ**, using `Q:69:33:W:2`; it is not assigned to a current-ayah word. |
| **में** in 77:42 | Opens the earlier **77:41 word 3, فِي**, using `Q:77:41:W:3`; it is not assigned to the fruit noun. |
| **मेरे ज़िम्मे है** in 72:23 | Remains an explained supplied Hindi predicate with no local Arabic target. Its visible note explains the omission in Arabic. |

The first two open the identified word's detail sheet; they do not underline a
word absent from the current ayah. The third must not invent an Arabic owner.
The separate, faint clause background is distinct from the active word
underline. See `engineering-review.md` for the inspected production paths.

## Verification and independent expectations

`verify_review.py` passes on the current generated publication. It checks all
431 rows and **2,661 actual base/context/note triplets** across source, runtime
and expanded export. It accounts for **5,765 Hindi lexical targets**: 5,760
local, two continued and three lexical words in the one supplied predicate.
There are **220 shared Hindi spans**. Counts describe structural coverage, not
an automated semantic judgment.

The new independently written cases cover **16 complete forward highlights,
20 reverse targets, six visible card/note expectations and two full-text
expectations**. The long 69:42 descriptor is explicitly tested in full, and
76:28 checks the neighboring pronoun separately. Eleven focused mutation
controls pass, including deliberate wrong-owner and wrong-card regressions.

Local results:

- `tools/build_easy_hindi.py`: passed; complete authored publication generated.
- `tools/validate_easy_hindi.py`: passed for all 6,229 authored ayahs, with no
  missing ayahs or pending clauses. The existing seven Fatiha ayahs are separate.
- `tools/test_easy_hindi_validation.py`: **110 tests passed**.
- The current Para 24, Para 27 and Para 28 publication gates: passed.
- New Para 29 current-publication gate and **11 focused controls**: passed.

The local native baseline attempt stopped before compilation because Maven
Central could not resolve. It executed **zero tests**; the exact failed attempt
is recorded separately and is not counted as passing evidence. Native Android
execution is provided by this change's GitHub Actions **Verify offline
content / reader-taps** check. Consult the PR's check result and retained native
artifact for the final run status.

The native suite retains all **204** incoming methods and adds one method for
these new cases, for **205 total**. It uses Android API 35/Robolectric native
graphics at **360 and 510 pixels**, with collapsed and expanded Hindi. The
retained Para 29 traversal covers all Arabic words and Hindi lexical targets;
independent cases additionally exercise taps and long presses. This is not a
claim that every Hindi token received a long press, or that a physical phone
was tested.

## Preservation of earlier accepted work

The frozen baseline protects **308 out-of-scope JSON files** and **15 canonical,
reference and historical-reading files**. Ten inherited aggregate fixture
files keep every case, case order and word identity. Only five specific
expectations require migration for the accepted wording/card edits, recorded
with their exact before/after values in `fixture-adjustments.json`. Reversing
only those edits must recreate the predecessor hashes. Original compact file
formatting is retained.

Removing the one new native method must reconstruct the entire predecessor
Java test file byte for byte. All earlier per-para metadata is retained, with
the former latest audit preserved as `priorJuzTwentyEightWordReviewAudit`.
The existing live checks and authenticated historical snapshot checks remain
in CI. No old assertion or publication pin was weakened to make this change pass.

These records describe an AI-assisted textual and engineering review. They do
not claim human scholarly certification. No further definite meaning or
ownership correction was established in this complete rereading.
