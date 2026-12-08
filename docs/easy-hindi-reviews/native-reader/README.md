# Native reader verification

This harness exercises the production Android reader classes and the repository's
actual packaged Hindi assets. It uses Robolectric's native text/graphics engine,
API 35, real `MotionEvent` taps and the bundled `AmiriQuran.ttf` font. The complete
traversals cover the ranges below. Some ayahs appear in two traversals.

| Juz | Ayahs | Ayah count | Body words | Opening words | Reader width |
| --- | --- | ---: | ---: | ---: | --- |
| 1 (focused audit) | 1:1–2:141 | 148 | 2,522 | 4 | 360 and 510 px |
| 2 (final audit) | 2:142–2:252 | 111 | 2,579 | 0 | 360 and 510 px |
| 3 (final audit) | 2:253–3:92 | 126 | 2,622 | 4 | 360 and 510 px |
| 4 (final audit) | 3:93–4:23 | 131 | 2,506 | 4 | 360 and 510 px |
| 5 (focused audit) | 4:24–4:147 | 124 | 2,579 | 0 | 360 and 510 px |
| 6 (focused audit) | 4:148–5:81 | 110 | 2,503 | 4 | 360 and 510 px |
| 7 (focused audit) | 5:82–6:110 | 149 | 2,774 | 4 | 360 and 510 px |
| 8 (focused audit) | 6:111–7:87 | 142 | 2,566 | 4 | 360 and 510 px |
| 9 (focused audit) | 7:88–8:40 | 159 | 2,487 | 4 | 360 and 510 px |
| 10 (focused audit) | 8:41–9:92 | 127 | 2,389 | 0 | 360 and 510 px |
| 11 (complete word review) | 9:93–11:5 | 151 | 2,657 | 8 | 360 and 510 px |
| 12 (complete word review) | 11:6–12:52 | 170 | 2,693 | 4 | 360 and 510 px |
| 17 (focused audit) | 21:1–22:78 | 190 | 2,443 | 8 | 360 and 510 px |
| 18 (focused audit) | 23:1–25:20 | 202 | 2,641 | 12 | 360 and 510 px |
| 19 (focused audit) | 25:21–27:55 | 339 | 2,611 | 8 | 360 and 510 px |
| 20 (focused audit) | 27:56–29:45 | 171 | 2,554 | 8 | 360 and 510 px |
| 21 (preserved upstream audit) | 29:46–33:30 | 178 | 2,582 | 16 | 360 and 510 px |
| 22 (preserved upstream audit) | 33:31–36:27 | 169 | 2,638 | 12 | 360 and 510 px |
| 23 (preserved upstream audit) | 36:28–39:31 | 357 | 2,628 | 12 | 360 and 510 px |
| 24 (preserved upstream audit) | 39:32–41:46 | 175 | 2,520 | 8 | 360 and 510 px |
| 25 (focused audit) | 41:47–45:37 | 246 | 2,668 | 16 | 360 and 510 px |
| 26 (focused audit) | 46:1–51:30 | 195 | 2,612 | 24 | 360 and 510 px |
| 27 (continued focused audit) | 51:31–57:29 | 399 | 2,528 | 24 | 360 and 510 px |
| 28 (continued focused audit) | 58:1–66:12 | 137 | 2,618 | 36 | 360 and 510 px |
| 1–10 | 1:1–9:92 | 1,327 | 25,527 | 28 | 510 px |
| 10–20 | 8:41–29:45 | 2,185 | 28,532 | 80 | 510 px |
| 20–30 | 27:56–114:6 | 3,022 | 28,317 | 348 | 360 and 510 px |

## Complete Para 12 word review (edition 1.3.49)

The [Para 12 review](../juz-12-deep-review-2026-12-08/README.md) extends the
existing Para 12 methods and keeps all **161 native methods**. The complete
traversal covers 170 ayahs, 2,693 body words, four opening words and **5,925
Hindi lexical targets per width/layout** at 360 and 510 px. Arabic taps start
from both clear and different-selected states; Hindi taps cover collapsed and
expanded layouts. The 231 complete-selection, 187 reverse-owner and 169 visible
card/note cases come from two actual complete independent readings.

Exactly six supplied **हमने / भेजा** fragments in 11:50, 11:61 and 11:84 remain
explicitly neutral because their Arabic sending verb is elided. Every other
Hindi lexical fragment requires a link. The neutral gesture checks preserve
the selected word, Hindi paint, Arabic underline and pin state, and reject
callbacks of either origin. Current data checks also protect 37 clause cases,
29 quotation cases, all 2,693 runtime/expanded card triplets and both reading
receipts for every ayah. See the linked report for exact execution evidence and
the explicit retained-oracle reconciliations.

## Complete Para 11 word review (edition 1.3.47)

The [Para 11 review](../juz-11-word-review-2026-12-07/README.md) adds four
methods to the upstream harness, preserving all 157 methods and the published
Para 13/14 corrections. All **161 methods** run through the complete bounded runner. Para 11 has 225
independent full-selection cases, 201 primary reverse-owner cases, 181 visible
base/context/note cases and explicit checks for the Surah 10 and 11 openings.

The full 151-ayah traversal taps all 2,657 Arabic body words, eight opening words
and **5,889 Hindi lexical targets per width and layout** at 360 and 510 px.
It checks every Hindi lexical fragment in collapsed/expanded layouts, every
Arabic word from clear and already selected states, and individual cards for
genuine phrase members. The audit gate additionally requires all 2,657 compact
runtime cards to match their reviewed expanded values. See the linked report for
reading provenance, the baseline failures, accepted fixes and exact-commit CI
execution evidence. API 35 uses Robolectric native graphics and production
Android classes; it is not a physical-device or Android Emulator run.

## Complete Para 2 word review (edition 1.3.45)

The [Para 2 word review](../juz-02-word-review-2026-12-07/README.md)
retains all 145 baseline methods, the two concurrently merged Para 12 methods
and five incoming Para 3 methods, then adds three independent fixture methods,
bringing the final combined harness to **155 methods**. The new fixtures cover 110
exact full Hindi selections, 95 primary reverse targets and 40 individual
base/context/note cases. Expected values were written during semantic review,
separately from the runtime links.

The complete 2:142–252 traversal covers all 111 ayahs, 2,579 Arabic words and
**5,557 linked Hindi lexical targets per width and layout** at 360 and 510 px.
Every Arabic word is tapped both from a cleared selection and from a different
word whose clause is already expanded. Hindi targets run in the continuous
paragraph and expanded clauses. Independent reverse cases include tap and hold,
with fresh callback, exact primary owner and visible selection assertions.
Every Arabic word must expose an individual meaning and note; every Hindi
lexical fragment in this para must be linked. Genuine shared grammar keeps its
explicit primary and additional owners.

Retained literal oracles now reflect the reviewed 2:213 disagreement phrase,
2:234 noun/pronoun separation and 2:237 noncontiguous half-dower predicate.
The reviewed 2:222 split has its own assertion and leaves 143 current Para 1–2
groups; the old 144-group receipt is preserved as historical evidence. No prior method was
removed. Results are recorded in the linked review and the exact-commit CI artifact; API 35 here means production
Android classes under Robolectric native graphics, not an AVD or physical device.

## Complete Para 6 review (edition 1.3.39)

The [complete Para 6 audit](../juz-06-complete-audit-2026-12-07/README.md)
adds four independent fixture methods: 100 literal selections, 75 reverse-owner
cases, 42 base/context cases and 12 note cases. The current complete harness
contains **142 test methods** after preserving the five new Para 5 methods
and one new Para 11 method from concurrent upstream reviews. The original
Para 6 run contained 136; the first combined Para 5/6 CI passed all 141.
All 110 Para 6 ayahs, 2,503 body words, four
opening words and **5,455 Hindi lexical targets per width/layout** are checked
at 360 and 510 px. Its Hindi traversal requires a link for every lexical target;
Arabic taps also run from both clear and already expanded states.

Use `run_all.py` for the complete suite. It discovers every test method and runs
bounded groups in fresh JVMs to release accumulated native graphics state. An
unrestricted single-JVM local run ended with exit 137; it is not counted as a
passing result. The bounded runner rejects missing, extra, duplicate, skipped,
failed or recovered flaky methods, and checks that every recorded input remains
unchanged. Batch logs/XML, exact method coverage and input hashes are retained in
the selected results directory. CI also retains the aggregate results, input hashes
and batch receipts as a `native-reader-verification` artifact for 14 days.
Completed execution receipts belong to the
linked Para 6 audit; older edition results below remain historical snapshots.

## Historical Para 5–10 rereview (edition 1.3.33)

The [continued manual rereview](../juz-05-10-rereview-2026-12-07/README.md)
adds four independent fixture methods: 145 exact literal selections, 218
Hindi-to-Arabic primary-owner cases, 45 meaning-card cases and 12 supplied
Hindi fragments that must remain neutral. Reverse and neutral checks exercise
tap and hold at 360 and 510 px, in collapsed paragraphs and expanded Hindi
clauses. The complete harness contains **131 test methods**.

The retained complete traversals cover 811 ayahs, 15,298 Arabic body words
and 16 opening words. Their required linked Hindi target counts per width are:

| Para | Linked Hindi targets |
| --- | ---: |
| 5 | 5,430 |
| 6 | 5,434 |
| 7 | 6,044 |
| 8 | 5,624 |
| 9 | 5,480 |
| 10 | 5,348 |

The counts reflect the reviewed pronoun/preposition splits and neutral
connectors while preserving the full Hindi paragraphs. The continued audit
separates local content checks from the complete native and Android GitHub
merge gates. Earlier results below retain their original edition and scope.

## Historical Para 8–10 coverage (edition 1.3.32)

The three complete traversals cover 428 ayahs, 7,442 Arabic body words and
eight opening words. Their linked Hindi target counts at each width are:

| Para | Linked Hindi targets |
| --- | ---: |
| 8 | 5,622 |
| 9 | 5,479 |
| 10 | 5,348 |

At both 360 and 510 px, every Hindi target is exercised in collapsed paragraph
and expanded clause layouts. Every Arabic word is exercised from both a clear
reader and a different selected word with its clause already expanded. The
checks require the exact Arabic identity, exact Hindi fragments and visible
individual meaning and note; every retained phrase member keeps its own card.
The four opening words before each of 7:1 and 8:1 have their own identities.
No opening Bismillah is added before 9:1.

The [five-pass Para 8–10 audit](../juz-08-10-five-pass-audit-2026-12-07/README.md)
extends the existing fixtures to 325 independent literal-selection cases,
275 reverse-owner cases and 315 base-meaning cases, with contextual meanings and note excerpts where
authored. Reverse cases require fresh tap and hold callbacks at both widths
and in both Hindi layouts. Separate checks cover the 41 documented supplied
context spans and punctuation, which must not select neighboring words.
The complete harness is configured for **127 test methods**. The final focused
ten-method run passes with zero failures, errors or skips; it includes all
three complete traversals and two new regressions for 29 primary-owner targets
and 22 newly neutral fragments. Execution details and input hashes are recorded
in the linked audit. A complete 127-method local run is not claimed.

Earlier regressions remain covered: the previous route selected a neighboring
Arabic word for **कि** in 8:41 and **के** in 7:88 at 360 px. Separate phrase
expectations include **हर मौके पर** (8:56), **पहली बार** (9:83), the two verbs
in 8:35, and **मुमकिन** and **हमारे लिए** in 7:89. To run these checks together
with the retained reader regressions, use the prepared harness with this Maven
test selection.

```text
-Dtest=ReaderHitTest
```

## What was checked

### Final paras 3–4

The [final Para 3–4 review](../juz-03-04-final-audit-2026-12-06/README.md)
records five complete content-reading passes for each para, followed by an
independent AI review of the substantive changes. These reading records are
separate from the automated checks. The 20-method focused run and complete
109-method retained suite both pass with zero failures, errors or skips and no
drift in the same 182 recorded source, asset, fixture, and harness files. The
focused methods are part of the complete suite, not an additional 20 distinct
tests.

Both complete traversals cover 5,128 Arabic body words, eight opening words,
and 5,715 / 5,552 linked Hindi targets for Paras 3 / 4 respectively at both
widths and in collapsed and expanded Hindi layouts. New independent fixtures
cover 24 literal selections, 22 individual base meanings and 18 contextual
notes. Five baseline negative controls reproduce the reported primary/shared
owner defects and the additional 3:118 root-waw defect before the fixes.
The final fixtures pass, including 952 neutral-text tap/hold actions and
selection clearing and reselection for 3:13, 3:101, 3:143 and 4:23.

The [verification record](../juz-03-04-final-audit-2026-12-06/native-verification.json)
preserves exact commands, method results and input hashes. These are native
Android text/graphics tests under Robolectric, not physical-device tests.

### Final paras 1–2

The [final Para 1–2 review](../juz-01-02-final-audit-2026-12-06/README.md)
records the recovered findings, complete semantic rereads and exact native inputs.
The focused ten-method run covers both complete paras, all 144 group selections,
all 5,101 authored individual meanings and all 28 Hindi source phrase spans.
Independent expectations exercise the twelve corrected Hindi owners through
96 tap/hold actions at both widths and layouts. Group detail callbacks retain
every member; source phrase glosses cannot become individual Recall answers.
The database-backed checks require `tools/build_content.py`, including in the
independent CI reader job.
The [complete retained 98-method run](../juz-01-02-final-audit-2026-12-06/native-full-suite-verification.json) also passes with zero failures, errors or skipped tests, preserving all 172 recorded executed inputs.

### Continued paras 27–28

The [continued review](../juz-27-28-focused-audit-2026-12-06/README.md) preserves
the prior 536 per-ayah readings and verifies unchanged review hashes before
independently reading all 42 later deltas. The full 87-method suite keeps all
81 earlier methods and adds complete traversals, 1,784 independent literal
selections, 1,421 reverse cases, 941 visible base/context/note cases, explicit
route boundaries and all fifteen Surah 52–66 openings. Every meaningful Hindi
target is exercised in collapsed and expanded layouts at both widths. Each
reverse tap or hold must produce a fresh correct callback and visible Arabic
and Hindi selection. The production route is continuous through 66:12;
67:1 remains on its prior route. The Python gate compares all 5,146 reviewed
body words across source, runtime and export.

### Focused paras 25–26

The [para 25–26 review](../juz-25-26-review/README.md) records the per-ayah
Arabic/Hindi review and the independent literal, reverse-owner and popup fixtures.
Both full traversals derive their boundaries from Tanzil and exercise every
Arabic body/opening word and Hindi word or subword in collapsed and expanded
layouts. The 41:47 short **से** regression requires a fresh selection callback
on every tap and hold. Separate tests protect both scope boundaries and all
ten opening Bismillahs. Runtime/export parity is checked for every reviewed
word's base meaning, contextual meaning and note.

### Focused paras 17–20

The [para 17–20 review](../juz-17-20-focused-audit.md) records the verse-by-verse
language review separately from runtime testing. Each of the four native
traversals derives its boundaries from the app's Tanzil para table and streams
only that para's canonical rows. It checks every Arabic body word, each opening
Bismillah word, all Hindi word/subword targets in collapsed and expanded
layouts, and every retained phrase member's individual meaning and note.
Substantive Hindi fragments with owner zero fail the test. The Bismillah inside
27:30 remains numbered-ayah content; it is not an opening prefix.

[`juz-17-20-literal-cases.json`](../juz-17-20-literal-cases.json) contains
independently authored expected Hindi selections, literal bases and required
note excerpts. Optional `reverse` entries also specify the expected Arabic
position independently of the production link arrays:

```json
{
  "ref": "22:26",
  "word": 13,
  "hindi": "तवाफ़ करने वालों के लिए",
  "reverse": [
    {"anchor": "सजदा करने वालों के लिए मेरा घर", "text": "के लिए", "word": 13}
  ]
}
```

Each anchor must occur once in the rendered ayah, and `text` must occur once
inside its anchor. Every token or subtoken in `text` receives both a tap and a
long press at both widths and in both layouts. The expected reverse target
comes only from the fixture's `word`, so an incorrect primary owner cannot
validate itself. Every Hindi gesture must emit exactly one fresh selection
callback with the expected word and tap/hold identity. Preselecting a word to
open the expanded layout cannot satisfy that assertion. Long presses must pin
that same word. The scope regression preserves the upstream para 21–22 route,
including both sides of 29:45/29:46 and the 36:27/36:28 boundary.

Run the full `ReaderHitTest` suite for the earlier para regressions as well as
these four traversals. The [review ledger](../juz-17-20-review-ledger.json)
records every reviewed ayah, changes against the baseline and final source
hashes. [Verification evidence](../juz-17-20-verification.json) records the
native inputs, counts and executed test methods.

The [focused Para 6 audit](../juz-06-focused-audit-2026-12-05/README.md)
checks every Arabic word and 5,435 linked Hindi tokens at both widths. Its
four-method run includes 118 independent literal selections, six exact base/note
examples, and the 4:148 short **को** touch/hold regression with painted Arabic
underlines, neighboring whitespace and collapsed/expanded layouts. The original
route selects **बात** instead; the original content independently fails the new
4:157 shared-subject expectation. Final method results and input hashes are in
the focused report's `verification.json`. After integrating the Para 4 changes,
the final five-method run also repeats its Hindi boundary tap/hold regression.

The [focused Para 5 audit](../juz-05-focused-audit-2026-12-05/README.md)
checks every Arabic word and 5,393 linked Hindi tokens at both widths. Its
five-method run adds 113 independent literal selections, 71 visible meaning/note
cases, neighboring-range routing controls, and the adjacent **जिससे** tap/hold
regression in collapsed and expanded layouts. The original route fails at
4:24; original semantic assets fail at 4:29. Final inputs pass both expectations.

The [focused Para 4 audit](../juz-04-focused-audit-2026-12-05/README.md)
checks every Arabic word and 5,530 linked Hindi targets at both widths, 85
independent literal selections, 11 word-base/context examples, and the 3:101
boundary tap/hold regression. It covers collapsed/expanded layouts, whitespace,
and the separate member meanings inside the 4:23 auxiliary/verb phrase group.
Original routing selects word 11 instead of 13; original data fails the new
3:97 pilgrimage/house expectation. Final verification records exact inputs.

After Para 4 was merged into `main` during the Para 5 review, a fresh integration
run checked both complete scopes at both widths. All **10 methods** passed,
including 198 independent literal selections, 82 word/base/context examples,
both focused tap/hold regressions, the combined routing boundaries, and the
retained 3:13 adjacent-part regression. The merged route preserves Para 4 and
extends through 4:147 in that historical run; the subsequent Para 6 integration
extends this routing through 5:81. The
[Para 5 verification record](../juz-05-focused-audit-2026-12-05/verification.json)
keeps the original audit evidence and records the integration inputs separately.

The [focused Para 3 audit](../juz-03-focused-audit-2026-12-05/README.md)
checks every Arabic word and 5,719 linked Hindi tokens at both widths. Its
four-method run adds 66 independent literal selections, five word-base examples,
and the adjacent Hindi `इसमें` touch/hold regression in collapsed and expanded
layouts. The original route and original semantic data each fail their relevant
negative control; final inputs pass.

The full traversal taps each rendered Arabic word, verifies its exact word ID,
compares the actual painted Hindi selection with the decoded owners, checks the
inline phrase meaning, and verifies that the correct contextual note remains
visible. It also checks individual member meanings inside phrase groups. This
traversal establishes runtime/data consistency; the separate audit reports
record their semantic reviews and the sources used for each pass.

The 160 literal phrase cases (86 retained earlier cases and 74 added for Juz 10–20) provide an independent check for reviewed repairs.
Their expected Hindi strings were written after reading Arabic and Jalandhry,
not generated from link arrays or glosses. They compare exact letter/mark/digit
positions in the rendered Hindi text, using unique anchors for repeated words.
Whitespace and punctuation are excluded from this character comparison. Cases
include multiword verbs, shared prepositions and pronouns, negative exceptions,
nominalized clauses, and the preserved original Hindi sentences.

The Juz 20–30 traversal uses the packaged Android assets at two widths. It
checks all 51 restored notes for individual Arabic words within shared phrases.
Another 35 literal cases check the Hindi selection against the reviewed text,
including complete predicates, shared Hindi words such as जिसके and corrections
to the passage at 98:1.

The focused Juz 1 run adds a complete 148-ayah traversal at both 360 and 510
pixels and 89 literal examples. These expectations come from reading the Arabic
and existing Aaris Hindi, including contextual notes, and cover every changed
selection in that pass. The new literal method fails on the pre-fix assets at
2:13 word 11 and passes on the corrected assets. Its eight-method run and
reproduction command are recorded in the
[focused Juz 1 report](../juz-01-focused-audit-2026-12-05/README.md).

Six focused test methods cover:

- The final glyph of an RTL word and adjacent unowned whitespace.
- Separate identities for opening Bismillah and numbered ayah words.
- Shared Hindi fragments with the tapped Arabic member's note and deterministic
  primary ownership for reverse Hindi selection.
- Rejection of malformed shared-owner arrays by the production Java parser.
- Individual member notes alongside valid group notes, exact-note deduplication,
  and switching from Hindi selection back to the same Arabic member.

Six independent contextual examples also check master/burden/there meanings and
original notes after group splits.

The complete traversals use the widths listed above and 48sp Arabic text;
the isolated glyph/opening identity tests also use 1100 pixels. These
results do not claim every device/font/size combination or every user gesture.

## Reproduce

Use a Linux environment with Python 3, JDK 17 or later and Maven. The original
recorded run used Temurin 17.0.17+10 and Maven 3.9.12. The focused para 17–20
report records its own local runtime; GitHub Actions uses Temurin 17. `pom.xml` pins JUnit 4.13.2,
Robolectric 4.16.1, Android-all `15-robolectric-12650502`, AndroidX Test Monitor
1.8.0, Espresso Idling Resource 3.7.0 and Surefire 3.5.4. The two AndroidX AAR
archive hashes are checked by `prepare.py`; their `classes.jar` files are used
as local system dependencies. Dependency binaries are not stored in this folder.

From the repository root, after generating the current runtime assets:

```bash
python3 tools/build_content.py
export AARIS_REPO="$(pwd)"
export AARIS_NATIVE_WORK="$(mktemp -d)"
python3 docs/easy-hindi-reviews/native-reader/prepare.py \
  --repo "$AARIS_REPO" --workdir "$AARIS_NATIVE_WORK"
python3 docs/easy-hindi-reviews/native-reader/run_all.py \
  --repo "$AARIS_REPO" --workdir "$AARIS_NATIVE_WORK" \
  --results-dir "$AARIS_NATIVE_WORK/results"
```

Set `JAVA_HOME` to your JDK 17 installation if needed. The explicit `aaris.repo`
property is required; the Java test has no machine-specific default path. The
setup copies the current production Java into the temporary test directory and
records its hashes. Run preparation again after changing production Java.
Runtime Hindi assets, Arabic text and the font are read from `aaris.repo`.

For an existing trusted cache, pass `--monitor-aar /path/monitor.aar` and
`--idling-aar /path/idling.aar` to `prepare.py`; their hashes are still checked.
Otherwise the helper downloads the pinned archives from Google's Android Maven
repository. Maven resolves its other dependencies from Maven Central.

The audited environment used its standard HTTPS proxy and trusted Java CA store.
If your environment requires a proxy, configure Maven's proxy settings and the
JVM `http.proxyHost` / `http.proxyPort` / `https.proxyHost` /
`https.proxyPort` properties for Robolectric's dependency loader. Keep TLS
certificate verification enabled. No particular proxy address or host-specific
certificate path is required by this harness.

The full-suite runner preserves each fresh Surefire XML and Maven log under
`results/batch-NNN/`, with aggregate `results.json` and frozen `inputs.json`.
It requires an absent or empty results directory so earlier evidence cannot be
overwritten or mistaken for a new run. The Maven logs contain the independent
literal, note/base and reverse-selection counts and complete scope summaries.
Robolectric may mention that API 36 requires Java 21; this harness explicitly
selects API 35 and does not request API 36.

## Recorded run

`verification.json` preserves the earlier Juz 1–10 run and its original hashes.
The ten-method Juz 10–20 run is recorded separately in
[`../juz-10-20-tap-audit-2026-12-05/native-verification.json`](../juz-10-20-tap-audit-2026-12-05/native-verification.json).
It checks the production Java against preparation hashes, verifies the executed
test source copy, records the final runtime/source hashes, and states the exact
limits of the evidence. Runtime inputs were not edited during that final run.
The accompanying audit report and reading receipts record the source comparison.

The focused Juz 1 eight-method run is recorded in
[`../juz-01-focused-audit-2026-12-05/verification.json`](../juz-01-focused-audit-2026-12-05/verification.json),
including the 89 literal expectations, both full-scope widths, exact input
hashes, and the original-data negative control. Historical records above are
preserved rather than overwritten.

## Para 5/6 integration (edition 1.3.10)

Both original audit reports and their pinned verification receipts are retained as historical snapshots. The merged runtime enables the reviewed route across all of An-Nisa and through Al-Maida 5:81; the native test boundary at 5:82 still checks that the next para remains on its previous route. Para 5 and Para 6 traversal and contextual assertions are kept together. The original per-para verification scripts compare against their historical baselines and must be run at their recorded audit commits, not at this later combined edition. No new native test result is claimed by the integration itself.
