# Para 8–10: Hindi meanings, clause continuity and exact reader selections

Easy Hindi edition: **1.3.30**.

Follow-up: the [edition 1.3.32 five-pass review](../juz-08-10-five-pass-audit-2026-12-07/README.md)
records the later complete read/fix loops. The fixture files in this directory
are cumulative and now include that review's hand-authored regressions; the
counts and outcomes below describe the original 1.3.30 audit.

Review baseline: `b32defa5e9f883dab517f523b39d9c6d66cee6dc`.

| Para | Canonical range | Ayahs | Arabic body words | Opening words |
| --- | --- | ---: | ---: | ---: |
| 8 | 6:111–7:87 | 142 | 2,566 | 4 |
| 9 | 7:88–8:40 | 159 | 2,487 | 4 |
| 10 | 8:41–9:92 | 127 | 2,389 | 0 |
| Total | 6:111–9:92 | 428 | 7,442 | 8 |

The review reads the canonical Arabic, each word's base and contextual meaning,
the complete Hindi paragraph, authored Hindi spans, clause divisions, teaching
notes and summaries. Three reviewers cover nonoverlapping complete para ranges;
the integrating reviewer checks substantive corrections before publication.
Reading records distinguish this source comparison from automated validation.
AI review is not a claim of scholarly certification.

## Completed content review

All 428 ayahs and 7,442 Arabic body words were read. Every corrected ayah
was reread by its author. The integrating reviewer independently inspected
Para 9 and 10 corrections; a separate reviewer inspected all 112 changed
Para 8 rows, including every final correction. The per-para ledgers and
before/after records preserve those decisions.

| Para | Changed ayahs | Changed full Hindi paragraphs | Changed summaries | Changed word-card triplets | Hindi tap targets | Runtime clauses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 112 | 12 | 0 | 266 | 5,619 | 413 |
| 9 | 68 | 10 | 3 | 117 | 5,491 | 412 |
| 10 | 44 | 5 | 0 | 61 | 5,351 | 365 |
| Total | 224 | 27 | 3 | 444 | 16,461 | 1,190 |

A word-card triplet comprises the displayed base meaning, contextual meaning
and teaching note. Hindi target counts include the two opening Bismillah
translations. `scope-verification.json` independently checks all 357 baseline
content hashes: only the 14 intended source/runtime/export/manifest files
change; all 343 other protected files and every out-of-scope row are identical.

Corrections include the positive meanings inside negated constructions at
6:141 and 7:42; the separate verb and adjective at 7:45; a natural reading of
7:29; individual relative words and case markers at 6:118–121; shared pronoun
and case ownership; and continuations at 7:44–45, 7:50–51 and 9:86. Complete
word and clause changes are available in each para's `changes.json`.

## Sources and editorial decisions

The unchanged Tanzil Uthmani source in `source-vault/tanzil/quran-uthmani.txt`
provides the Arabic text and word coordinates. The stored Jalandhari Urdu
edition is the main comparison, with the stored Omari Hindi, Saheeh English
and Rowwad English editions used for additional meaning checks. Original
source translations are preserved with their attribution.

Targeted linguistic comparisons include the Quranic Arabic Corpus for
[6:141](https://corpus.quran.com/wordbyword.jsp?chapter=6&verse=141),
[7:163](https://corpus.quran.com/wordbyword.jsp?chapter=7&verse=163), and
[8:11](https://corpus.quran.com/wordbyword.jsp?chapter=8&verse=11).
Independent source snapshots and any additional references are identified in
the per-para review records.

A negative phrase is not the base meaning of every word inside it. Retained
phrase groups therefore have explicit individual base meanings, contextual
meanings and notes. Independently expressible Hindi fragments use separate
Arabic links. A genuinely shared Hindi case marker has an explicit primary
owner and additional owners; reverse tapping remains deterministic.

Hindi sometimes supplies a subject, a connective, or a repeated verb that is
elliptical in the Arabic passage. Such wording must not acquire a false
single-word Arabic identity. The final `neutral-cases.json` records every
remaining meaningful supplied fragment and its reason. Native tests require
these fragments and punctuation to preserve the current selection without
selecting a neighboring word.

## Regression coverage

The original six focused native methods pass on the baseline. The strengthened
phrase-member assertions fail on that same baseline at `6:122:w12` and
`7:96:w1`, demonstrating the missing individual word cards independently of
the final corrected content.

The final native gates use the production reader, real MotionEvent gestures,
the bundled Arabic font and Robolectric native text/graphics at Android API 35:

- Complete Arabic-to-Hindi and Hindi-to-Arabic traversal at 360 and 510 px.
- Every Arabic word from both a clear reader and a different selected word
  with the reading clauses already expanded.
- Every Hindi target in collapsed paragraphs and expanded reading clauses.
- 198 independently authored literal selections, 181 primary reverse targets,
  and 173 visible word-meaning/note cases.
- Both taps and long presses for independently specified reverse targets.
- Opening Bismillah identities for Surahs 7 and 8, and no opening before 9:1.
- Supplied-context and punctuation taps/holds that must not select neighbors.

The Python Hindi gate compares every reviewed word and clause across authored
source, shipped runtime and expanded export. It also checks exact fixture
characters, shared owners, all retained phrase members and the reviewed list
of supplied contextual wording. The standard GitHub workflow runs the complete
reader suite, offline content checks, Android lint and APK/AAB packaging.

These are API 35 native Android simulations, not physical-device tests.
`verification.json` records the completed local pre-PR checkpoint: the focused
six-method native traversal, all 89 Hindi tests, validation, retained Para 1–2
audit and core/content checks pass. It also records the commands and required
full-suite/Android CI gates. `input-hashes.json` binds the complete native run
to 725 recorded inputs. The pull request checks provide the final full-suite,
lint, APK and AAB outcome for the exact head that is merged.
