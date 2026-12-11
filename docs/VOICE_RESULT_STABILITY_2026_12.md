# Voice result stability follow-up

Implementation and review: 11 December 2026, after merging the preceding voice reliability work.

## Reproduced correction failure

A completed spoken search for `2:255` displayed the correct ayah. A new utterance after a pause
briefly produced `2:256`, then corrected to `2:255` before the partial-transcript settle timer.
The dispatch queue correctly avoided repeating the completed lookup. However, displaying the
temporary words had already emptied the result lists, so the visible ayah could no longer be
shared.

The added actual-Activity regression reproduced this before the fix: **19 native test methods
ran, with exactly one failure**. The corrected query retained zero actionable Quran results
instead of the one displayed result. The regression uses the real app, source stores and search
workers; it supplies recognized-text callbacks rather than microphone audio.

## Bounded result ownership

The app continues to show heard words immediately. A provisional phrase now preserves the one
already-rendered result set. Its query, selected corpus scope and search generation identify
which input those records belong to. A compact status summary marks the visible cards as
updating while their query differs from the heard words.

If the recognizer corrects back to the completed query before another lookup starts, the
completed status and Share action become usable immediately. No second result set or redundant
corpus lookup is needed. Starting a genuinely different retrieval still invalidates export of
the previous records until its own results are rendered. Manual navigation and scope changes
retain the existing cancellation and generation guards.

Provisional status updates only replace the completed result summary or their own updating
summary. A pagination loading message or actionable retry/error message retains ownership of
the status until that operation completes.

The actual Share control rejects a provisional query mismatch. An opened PDF sheet also keeps
the query and result total captured with its records, including through asynchronous restoration
of selected Hadith records. Later voice updates cannot relabel those records with a different
search query at the final Share tap.

## Reproducible regression

```sh
python3 tools/live_preview.py --check-voice-recovery --check-lifecycle
```

`VoiceDispatchTest.correctedPartialRestoresCompletedResultsAndShareWithoutAnotherLookup`
checks the provisional status, taps the real Share control while the query differs, delivers the
correction, and verifies that the original ayah and completed status remain available without
another search generation. It then taps Share again and verifies that the one-record PDF sheet
opens. It also exercises the actual same-generation Retry UI, verifies that another correction
does not erase its error text, and taps Retry to start and complete source lookup. It does not
generate or transmit a PDF.

## Confirmed Quran continuation

The rolling transcript for completed ayah 92:15 followed by 92:16 includes the preceding ayah's
negative particle. Applying that entire rolling query to the next ayah could reject the correct
next source because the previous negative is absent there.

The local reader can now use a strict completed-source proof. The predecessor must have matched
its entire original ayah exactly. The current utterance must match the entire canonical-next
Quran ayah exactly, and its rolling hypothesis must reproduce the confirmed committed prefix
plus that same alternative. Consecutive utterance IDs and increasing revisions fence stale or
skipped boundaries. This also permits a same-text final to remain deduplicated after an accepted
partial when the next incoming utterance proves that the earlier text was committed unchanged.
If rolling word or character limits hide any part of the complete predecessor utterance, this
exception declines the match instead of treating a truncated prefix as proof.

The exception is limited to nearby Quran candidates. Global discovery and Hadith recall keep
their existing matcher. Lone or trailing unconsumed negation, mismatched alternatives, fuzzy or
partial next-ayah speech and uncertain earlier context retain conservative matching. A reset
discards the bounded proof. This does not infer arbitrary speech-provider chunk boundaries.

`VoiceDispatchTest.completedNegativeAyahAdvancesToItsConfirmedNextSource` uses both untouched
bundled ayahs in the actual Activity. It checks the canonical next anchor and silent checkpoint,
verbatim displayed source, the final source word's highlight and removal of the preceding
ayah's active highlight.

## Observed verification

| Check | Result |
| --- | --- |
| Original Activity with the new correction regression | 19 methods ran; the correction regression failed because the displayed one-result snapshot had zero actionable results |
| Corrected result ownership and Share/Retry behavior | 19 native methods passed in 26.185 seconds |
| Final combined result ownership, canonical-next follow, recovery and lifecycle | 20 native methods passed in 23.959 seconds against the final bounded-prefix helper |
| Final focused follow/core checks, including preserved and truncated predecessor boundaries | 62 assertions passed; all core main/test sources compiled with Java 17 |
| Full `tools/check.py` core gate | 3,238 assertions passed |
| Retrieval and literal coverage | 26/26 retrieval fixtures, 20 unsupported-query abstentions and 64 literal co-occurrences passed |
| Source integrity | 6,236 ayah coordinates, 6,122 transitions, 77,881 source word ranges and 31,180 translation identities passed |
| Preview watcher checks | 7 tests passed |
| Android build checks | Resources/manifest linking and strict Java 17 compilation against API 35 passed |

The native builder compiled actual app/core sources before each run. Existing resource-ID and
SQLite CloseGuard diagnostics remained in the host logs; the passing JUnit runs had no failing
methods.

These checks cover result ownership and UI dispatch. They do not measure recognition accuracy,
faint speech, noise suppression, physical microphone hardware or provider capture gaps.
