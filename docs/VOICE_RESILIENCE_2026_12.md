# Voice and search resilience — 11 December 2026

This revision fixes failures reproduced in the actual Java app and installed source stores. It does not alter Quran, translation or Hadith source assets.

## Search keeps explicit Arabic negation

An exact fragment from Q4:29, `ولا تقتلوا أنفسكم`, could previously admit Q2:54 after dropping `ولا`, or admit Q4:66 after repairing it to `ولو`. The actual Bukhari search likewise accepted Bukhari 1 for `ولا الاعمال بالنيات`, although the unmatched negative was absent from that source.

`TextMatch` now recognizes one explicit `و` or `ف` conjunction attached to its existing closed Arabic negative-particle set. `SearchEngine` uses that same predicate before spelling repair. A bounded conjunction variant can match only the same negative particle, backed by an explicit source token. This is approximate evidence; it never becomes a literal or exact-phrase claim. The change does not introduce general root extraction or classify `ما` as a negative. Search trace version is `ranked-14-protected-negation`.

Actual-source regressions retain Q4:29, reject the contradicted examples and keep source ranges unchanged. The complete Hadith pair-paging check still retrieves all 51,262 literal co-occurrences for its broad pair fixture in the original order.

## A failed preferred speech service can recover

After three consecutive on-device service disconnects or readiness failures, the controller tries the phone speech provider only if the user already allowed it and the phone reports that a service is available. Switching resets provider capability discovery and releases the failed recognizer. It is one-way for that armed session; a recovered phone provider is reused.

Normal results, silence and no-match endings reset the service-failure streak. Audio contention, permission errors and ordinary quiet time do not trigger this fallback. Offline-only consent remains offline-only. Background suspension, Stop and stale-callback guards remain in force. The readiness watchdog is 12 seconds; it is not a timeout for a user who is quietly thinking after the recognizer became ready.

The API distinction follows Android's documented [service-disconnected error and provider-availability methods](https://developer.android.com/reference/android/speech/SpeechRecognizer). Android also documents that [partial and level callbacks are provider dependent](https://developer.android.com/reference/android/speech/RecognitionListener); lack of those optional callbacks alone is not evidence that quiet speech has ended.

## The latest visible query survives interruption

The displayed transcript can be newer than the last dispatched search. Previously a rotation saved the older dispatched query, and backgrounding cancelled the pending dispatch without ensuring its already-visible text was searched on return.

Saved search state now takes the visible field text. Foreground return retrieves a still-pending visible query once, without reviving its cancelled speech ticket. A settled query does not rerun on every resume. The original completed-result provenance and export guards remain intact. Native UI tests also confirm that a Hadith PDF selection stays with its original query, while a newly heard query restored after rotation clears the old selection.

## Reader continuity survives rotation without overriding manual navigation

At 24sp in Focus reading, the actual Q55:13 card centers at the 42% reading anchor while Q55:12 remains the top-visible source. Saving only the visual bookmark made a subsequent Q55:14 recognition look like an unconfirmed distant jump.

The live nonconfiguration intent now carries an accepted, visibly present Quran source ID separately from the visual `ReadingPosition`. It is captured before foreground suspension disables the glide, then revalidated against the restored surah/page after the new session initializes. No microphone consent or live source intent is stored in the saved Bundle.

Retention is declined while the user is touching/yielding, while a voice target is pending, while another dialog or mode owns the screen, or after the old matched word has left the readable viewport. The actual visual bookmark is still restored independently. Native tests cover the real Q55:13→Q55:14 transition, a recent manual gesture, a delayed recreation after the yield interval, and the long Q2:282 source layout.

## Validation on this revision

| Gate | Result |
|---|---|
| Standard repository verification | Passed; 3,311 core assertions, 26/26 retrieval cases and 20 unsupported-query abstentions |
| Source integrity | 6,236 coordinates, 77,881 word ranges and 31,180 translation identities checked |
| Actual Hadith and federated store checks | Passed; exhaustive 51,262-pair pagination and 50 federated runtime checks |
| Native API 35 combined suite | 31 methods passed: 15 recovery, 9 dispatch, 4 lifecycle, 3 reader-follow |
| Native source compilation | Passed against the actual current app/core sources |
| Android resources and API 35 Java gate | Passed; these checks do not produce an installable APK |

The native combined suite used an immutable source generation and completed in 62.106 seconds. Initial local test attempts encountered exhausted temporary storage and an undersized emulator heap; those environment failures were not counted as application regression evidence. The final run used a dedicated temporary directory and a 1536 MiB host JVM heap. Tests supply recognizer text callbacks through Robolectric's official shadow; they do not measure microphone hardware, faint/noisy audio transcription accuracy or physical-phone frame rate. The corpus benchmark's 192.9 ms JVM p95 is a host measurement, not an Android-device latency guarantee.

The implementation adds no external speech API, audio upload path or bundled speech model. Provider recognition quality still needs recordings on representative phones; the verified changes concern recovery, source retrieval, state ownership and native reader behavior.

