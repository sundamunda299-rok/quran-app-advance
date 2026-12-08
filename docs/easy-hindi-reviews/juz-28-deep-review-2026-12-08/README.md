# Para 28: independent Arabic–Hindi word review

> Edition 1.3.66 historical review. The fresh 1.3.67 rereading and explicitly recorded live-fixture migrations are documented in the [Para 28 follow-up](../juz-28-followup-2026-12-08/README.md).

Edition **1.3.66**, reviewed on **2026-12-08**, starting from accepted main
`34142914ab2f95f38af8b7becf1dd761d3ae3e87` and integrated with the accepted Para 27
review at `b15599933db3cbecf4119ad4fbb7fb2b535c7391`.

This is a fresh review of **58:1–66:12: all 137 ayahs, 2,618 Arabic body words
and 36 opening-word positions**. The earlier Para 27–28 review in PR #115 was
already merged; its inherited fixtures remain part of this release gate.

## What was actually read

Two primary reviewers divided the complete scope into Surahs 58–61 and 62–66.
Each read every Arabic word, effective base/context meaning, complete Hindi
translation, teacher/clause/editorial note, and primary/shared Hindi owner in
the assigned scope. Archived comparison translations and targeted primary
grammar/tafsir references informed the readings.

The integrating reviewer independently read all 137 ayahs and every Arabic
word with its effective meanings, full Hindi, ordered Hindi owners and clause
ranges, then reread every changed source row and changed note. Primary readers
read all unchanged notes too; the integrating reviewer does not claim a second
complete reading of all unchanged notes. Scripts formatted the material and
checked publication consistency; running a script is not the semantic reading.

The per-ayah records are `reviewer-58-61-reading.json`, `review-62-66.json` and
`root-independent-reading.json`. Before/after evidence is retained in the
primary reviewers' records. These are AI review records, not a separate human
scholar's approval. Android testing uses Robolectric API 35 with native graphics
and real MotionEvent dispatch, not a physical-device run.

## Changes

**97 authored ayah rows changed, including 14 complete Hindi paragraphs and
169 effective word cards.** These counts include clearer notes, contextual
glosses, shared grammar and clause corrections; they do not mean 97 mistranslated
ayahs or 169 independent mistranslations. Canonical Arabic and archived
translations remain unchanged. No production Java reader behavior was changed.

| Area | Examples and intended behavior |
| --- | --- |
| Contextual meanings | Distinguish relative/negative मा, statement/prohibition ला, conjunction prefixes and context-specific prepositions. Preserve separate literal and contextual meanings. |
| Natural Hindi | 59:1 and 66:2 use बड़ी समझ वाला; 60:1 fixes subject order; 60:2 uses हाथों; 61:13 uses जल्द आने वाली जीत; 63:3/64:6 restore a natural copula; 64:13/64:18/66:12 complete clearer sentences. |
| Final wording check | 58:2 names the wives in the negative statement. 59:8 distinguishes being expelled from having to leave possessions behind. 65:11 says अच्छी रोज़ी दी है. 66:5 names the Prophet as the subject of the conditional verb. |
| Shared postpositions | 61:9 के साथ; 61:11 पर and से; 64:8 पर across all three coordinated objects; 65:2 पर; 66:12 को. Forward highlights include genuine shared grammar, with one precise reverse primary. |
| Reciprocal expression | 65:6 आपस में belongs to both the consultation verb and बैनकुम; neighboring भले तरीके से stays separate. |
| Clause scope | Vocatives remain attached to their instructions; prayers and quotations remain coherent; 60:12 keeps the pledge condition with its response; 65:12 keeps the purpose clause with its governing statement; 66:10 keeps betrayal with its consequence. |
| Cross-ayah explanations | Clarify 58:5–6, 59:7–10, 60:4–5, 61:10–13, 65:2–3 and 65:10–11 without inventing local Arabic word owners. |

### Final wording follow-up

After commit `211b5b75e109f7df9156d589eeb15bb6b98ef496`, the 58–61 reviewer
reread all **41 Arabic words in 58:2 and 59:8**, their revised Hindi, word cards
and ownership spans. The ledger records this follow-up and retains the original
reading notes and hashes in each affected row’s history. At **66:5**, the word-card
base keeps the literal third-person verb meaning, while the context and note
explain that **नबी** identifies its understood subject; it is not a separately
written Arabic noun in that word. The additional word-note case checks this
literal/context distinction.

### Four exact previous-ayah word targets

| Current ayah and Hindi | Target | Reason |
| --- | --- | --- |
| 62:3 — उसे भेजा है | `Q:62:2:W:3` | The additional-recipients noun does not contain the sending verb. |
| 64:18 — वह | `Q:64:17:W:10` | The divine attributes continue the previously named subject. |
| 66:12 — मिसाल | `Q:66:11:W:3` | The example construction continues from the preceding ayah. |
| 66:12 — दी | `Q:66:11:W:1` | The supplied example-giving verb has its own exact earlier target. |

**66:4 — तो बेहतर है** explains an omitted conditional consequence. There is
no written Arabic word corresponding to this supplied phrase. It is the sole
reviewed neutral lexical fragment in Para 28, with a visible explanatory note.
Tapping or holding any of its three words must preserve the previous selection
and pin state, open no word details and trigger no continuation callback.

### Word and Hindi coverage

The live body data contains **2,618 singleton Arabic links** and **5,736 Hindi
lexical targets**: **5,727 local**, **six in the four exact continuation
fragments**, and **three in the explained neutral phrase**. There are **200
shared Hindi spans**. Punctuation is not counted as a lexical target.

Nine Bismillah openings add **36 Arabic positions and 108 local Hindi targets**.
The complete native Para 28 traversal therefore visits **2,654 Arabic positions
and 5,835 local Hindi targets at each width**. Continuations and the neutral
phrase have separate independent gesture tests.

## Independent expectations and retained coverage

| Fixture | Cases |
| --- | ---: |
| `literal-cases.json` | 54 |
| `reverse-cases.json` | 55 |
| `note-cases.json` | 46 |
| `clause-cases.json` | 49 |
| `continuation-cases.json` | 4 |
| `neutral-cases.json` | 1 |
| `full-text-cases.json` | 10 |
| `native-clause-cases.json` | 46 complete ayah inventories, with 35 visible-note expectations |

The inherited Para 27–28 fixtures retain **all 1,784 literal, 1,421 reverse and
941 note cases**. Their Para 28 subset contains 934 literal, 835 reverse and 530
note cases. `fixture-adjustments.json` records all **46** independently reviewed
replacements: 23 literal, 13 reverse and 10 note cases, with old/new values
and reasons. Expected values were not blindly regenerated from current output.

There is one necessary reverse identity migration at **64:13**, case index
1214: the former pronoun target w5 becomes primary w1 on the single Hindi name
अल्लाह. The named subject and referring pronoun now share that one natural Hindi
expression. The w5 forward highlight and word-card expectations remain explicit.
The preservation gate permits only this exact path/index/old/new replacement;
every other inherited reference/word identity and every case position remains.

## Native API 35 tests

The complete harness contains **204 methods** in **53 bounded batches**. The
198 accepted `@Test` method bodies include four Para 27 methods added by the
concurrent Para 27 review. All 198 bodies are preserved, and this review adds
six Para 28 methods. The complete Para 27–28 traversal now checks both sets of
precise selections through its shared helpers:

- Every Para 28 Arabic word at 360/510 px, from clear and different-word
  selections, with singleton Arabic underlines and exact Hindi contributions.
- Every local Hindi lexical target with fresh taps and holds in collapsed and
  expanded layouts at both widths, including particles and postpositions.
- Exact independently authored forward/reverse expectations and displayed
  base/context/teacher-note content.
- Complete clause inventories, both ends of every reviewed clause and the
  displayed note, while preserving full Hindi paragraph order.
- Four precise previous-ayah callbacks and the single neutral exception.

The recorded local focused runs passed **all six new methods and the complete
Para 27–28 traversal**, with zero failures, errors or skips and unchanged captured
inputs. Those receipts precede the four final wording edits and record 5,832
local Hindi targets per width for Para 28.
They exercised **1,040 clause
boundary taps, 280 visible-note checks, 48 continuation gestures and 36 neutral
gestures**, as well as the independent literal, reverse and word-card cases at
both widths. An initial 64:8 w3 base-gloss mismatch was corrected before the
fresh passing run; that initial attempt is not presented as a pass.

The full 200-method run is a separate mandatory CI gate. Its runner rejects
missing, duplicated, skipped, failed or rerun methods and changed captured inputs.
Its uploaded receipts and Surefire XML are the authoritative complete-run
evidence for the PR's tested revision.

## Live and historical gates

The live verifier compares every source/runtime/export row with canonical Arabic,
checks all 2,618 individual word cards across publication forms, and enforces
independent fixture expectations, exact continuations and the neutral exception.
Focused negative controls include a coherent custom-context divergence that the
old generic compiler-consistency checks could miss. Current content had no such
divergence; the stronger comparison closes that future regression gap.

The Para 24 and 27 semantic regressions run on the current checkout. CI also
replays the earlier publication checks on the accepted Para 27 Git tree
`79ab0aea5a385ac7df37f42150f282e5b95e488c`. Its historical workflow validates
the earlier Para 24 snapshot.

The Para 28 scope check (`preserve_main.py --check-only`) authenticated all
**2,560 accepted files** against the original Para 28 candidate. The integration
keeps the reviewed Para 27 and 28 data and fixtures while preserving both audit
records. The live Para 28 regressions validate the current data and its
publication record.

## Validation and merge gate

Completed local checks include the focused native methods, live Para 24 and
Para 28 regressions, complete Hindi structural validation, **110 Hindi unit
tests**, **163 core checks**, and **seven Quran gloss tests**. The local core run
used ordinary JDK mode; it is not an Android packaging result.

Before merge, the exact PR revision must pass both GitHub Actions jobs:

1. All 204 API 35 native reader methods at their required widths/layouts.
2. Live/historical review gates, all Hindi/core/Hadith checks, offline content
   verification, Debug APK, Release APK, Release AAB, and core/debug/release Lint.

Lint warnings and physical-device testing are reported separately from errors
and successful simulation. Passing review and test gates is the release evidence;
it is not a claim that translation interpretation can be mathematically proven.
