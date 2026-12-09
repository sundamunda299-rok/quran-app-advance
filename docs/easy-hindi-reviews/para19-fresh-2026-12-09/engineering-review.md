# Para 19 reader engineering review

## Scope and implementation

The reviewed range is 25:21–77, 26:1–227 and 27:1–55: 339 ayahs,
2,611 canonical Arabic body words and the eight opening Bismillah words before
Surahs 26 and 27. The accepted starting commit is
`23dc4622397386c1f2b3b559bd116190f7648ad6`, tree
`ea05a41690cf500a7b866c89b3c25eba6eb60b8c`.

`ReadingAlignment` loads the packaged Hindi asset only after verifying its
manifest hash. It requires contiguous Arabic word ranges, a linked Hindi
realization for every source link, exact reconstruction of the main Hindi
paragraph, and valid within-clause shared owners. A Hindi fragment has one
deterministic primary owner and may have explicitly authored additional owners.

`LinkedAyahTranslation` uses those ownership lists directly. An Arabic tap
selects its exact word and highlights every Hindi fragment owned by that word.
A Hindi tap or hold selects the fragment's primary Arabic owner. Clauses expand
without changing the selected ownership. The rendered span coordinates, rather
than Hindi/Arabic word-order assumptions, drive the selection. Word cards retain
the selected word's individual base meaning, context and visible teaching note.

`QuranText` already enables the precise Hindi touch handler for every surah.
The handler checks the Android-shaped text's glyph bounds at both gesture-down
and gesture-up. `RoundedTextHighlight` clips selections to each wrapped line.
The retained tests check the exact selected Hindi letters, Arabic identity,
visible card and fresh selection callback. No production Java change was
needed for the Para 19 data corrections.

Five existing repeated Hindi fragments correctly navigate to the word in a
previous ayah rather than borrowing an unrelated nearby Arabic word:

| Current ayah | Continued Hindi | Exact source |
| --- | --- | --- |
| 26:30 | मुझे क़ैद करोगे | 26:29, word 6 |
| 26:58 | से | 26:57, word 2 |
| 26:134 | से | 26:133, word 2 |
| 26:148 | में | 26:147, word 1 |
| 26:219 | देखता है | 26:218, word 2 |

The current verifier requires all other Hindi lexical characters to have local
Arabic owners. Punctuation and spacing do not acquire invented meaning owners.

## Executed baseline

The unchanged accepted worktree was tested before these corrections with
Robolectric 4.16.1, native Android text/graphics at API 35, Java 21.0.13.1 and
Maven 3.9.11. The pinned AndroidX archives and instrumented API 35 runtime were
checksum verified. The environment's configured network proxy was used for
dependency acquisition; no certificate or network checks were disabled.

Both selected baseline methods passed with zero failures, errors or skips:

- `productionTapsForEveryJuzNineteenWord` exercised every Para 19 Arabic body
  word and both openings at 360 and 510 px. At each width it exercised 5,680
  Hindi lexical targets in the continuous and expanded layouts. Arabic taps
  started from a clear state and, where another word exists, a different
  selected state. The method also checked the five continuations above.
- `juzSeventeenToTwentyIndependentMeaningsAndHindiHolds` passed all 1,527
  inherited literal expectations across Paras 17–20, including exact
  independently specified reverse owners, visible meanings and notes, and
  tap/hold gestures in both layouts at both widths.

`baseline-native.json` records the actual baseline inputs, outcomes and scope;
`baseline-native.log` contains the execution output. Baseline success does not
certify the newly corrected assets. The final run below used the rebuilt,
corrected runtime and export files and has a separate input-hash receipt.
These are production Android classes under Robolectric, not a physical-device
or Android Emulator session.

## Executed final corrected assets

The final five-method native run passed with zero failures, errors or skips on
9 December 2026. All captured source, prepared production Java, canonical data,
runtime assets, fonts and fixture inputs had identical SHA-256 hashes before
and after execution. The run used the same pinned native dependencies as the
baseline, with Maven in offline mode and no test retries. Total wall time was
53.602 seconds; the five reported test durations total 48.285 seconds.

| Native check | Observed final result |
| --- | --- |
| Exhaustive Para 19 reader | All 339 ayahs, 2,611 Arabic body words and 8 opening words at both 360 and 510 px |
| Hindi gestures | 5,684 locally owned lexical targets per width, each in continuous and expanded layouts; the five cross-ayah continuations also passed |
| Independent opening checks | Both openings, both widths and layouts: 32 Arabic taps, 136 fresh Hindi tap/hold checks and 32 shared जो/है checks |
| New exact Arabic selections | 60 complete literal expectations at each width |
| New exact Hindi selections | 77 independently specified reverse expectations, producing 444 fresh tap/hold checks at each width across both layouts |
| New visible word cards | 45 exact base/context/note expectations at both widths |
| Retained Paras 17–20 fixtures | 1,527 Arabic selection expectations, 13,916 Hindi tap/hold checks and 3,208 independently specified reverse tap/hold checks at each width |

The final Hindi target count is four higher than the baseline because the
reviewed wording changes alter the number of lexical runs. Five intentional
continuation fragments contain eight additional lexical runs and have their
own exact preceding-ayah identity checks. No meaning-bearing Hindi run is left
without either a local owner or one of those five reviewed continuations.

The execution evidence is in `final-native.json`, `final-native.log` and the
unaltered `final-native-surefire.xml`. This is the final corrected-data run,
distinct from the accepted-main baseline run. The full repository native suite
and Android packaging remain the pull-request CI gates; this focused local run
does not claim a physical-phone test or a local run of every unrelated native
test.

## Current correction gates

`verify.py` independently recompiles every Para 19 source row in memory and
compares it with the shipped runtime and expanded exports. It also uses the
normal full-pack validator. Source, runtime and export rows outside Para 19 are
compared with accepted main; unaffected tracked files remain protected. The
two manifests may change only the three affected surahs' content hashes.
The canonical SQLite hash may vary only with a locally rebuilt, authenticated
pack, matching the existing build contract.

The new literal fixtures specify complete selected Hindi character sets. The
reverse fixtures specify the primary Arabic owner independently. Card fixtures
specify the exact base and contextual meanings and an expected visible note.
Nine separately authored exact paragraph expectations cover all nine changed
main translations in source, runtime and expanded exports, including the
closing quotation mark in 26:110. These exact strings complement the lexical
tap expectations, which intentionally ignore punctuation when comparing meaning
selections.

The final data gate passed for all 339 ayahs and all 35 corrected source rows.
Its result, including 390 authored clauses, 467 effective clauses and 3,234
Hindi spans, is in `final-data-verification.json`. All eight adversarial test
methods passed, as recorded in `adversarial-tests.log`. Their deliberate
mutations remove a shared owner, add a neighboring word, change the reverse
primary while retaining forward membership, remove a visible note, alter an
out-of-scope ayah or omit the final ayah. They also remove the closing quote
consistently from all three 26:110 representations, restore the incorrect
26:137 note, confuse the passive victim with the active perpetrator in 26:227,
and alter the two owners or primary owner of its Hindi fragment होने. Each
defect was rejected by its independent expectation.

The native harness gains three fixture methods for the new independent
expectations. Every pre-existing native method stays byte-for-byte unchanged.
The exact inherited Para 19 fixture migrations, where required by a reviewed
correction, are recorded with their old and new values and semantic reasons in
`legacy-fixture-transitions.json`. Fourteen existing entries changed; all 1,527
entries were retained in order, and all 412 Para 19 inherited entries passed
the current data gate as well as the native run.

The preceding Para 25 publication gate freezes a complete repository tree.
CI therefore runs it unchanged in the authenticated accepted worktree and runs
the new Para 19 gate against current code. All older historical gates remain
in the workflow. This preserves their original assertions without mislabeling
them as tests of newly edited bytes. The preceding Para 25 integration checker
also passed locally against that unchanged accepted tree; its separately
identified result is `retained-para25-baseline-check.json`.

## Reproduction

After rebuilding with `python3 tools/build_easy_hindi.py`, run:

```sh
python3 docs/easy-hindi-reviews/para19-fresh-2026-12-09/verify.py
python3 docs/easy-hindi-reviews/para19-fresh-2026-12-09/test_review.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
```

Prepare the existing native harness with `native-reader/prepare.py`, then use
the following Maven method selector with the checkout's actual assets:

```text
ReaderHitTest#productionTapsForEveryJuzNineteenWord+juzSeventeenToTwentyIndependentMeaningsAndHindiHolds+juzNineteenFreshLiteralTargetsAtBothWidths+juzNineteenFreshReverseTargetsAtBothWidthsAndLayouts+juzNineteenFreshWordCardsAtBothWidths
```

The normal pull-request workflow retains the complete bounded native suite and
Android packaging gates. A data validator or input hash match alone is not a
linguistic reading; the separate reviewer ledgers document those readings.
