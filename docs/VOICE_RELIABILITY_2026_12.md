# Persistent voice reliability follow-up

Implementation and review: 11 December 2026. Native Android/Java app; same foreground
microphone and attributed offline Quran/Hadith source stores.

## Problems addressed

The previous controller recreated the recognizer after every normal phrase. Optional level
callbacks could cancel the startup deadline, and an absence-only idle timer could interrupt
legitimate quiet listening. Repeated end callbacks could keep extending a result deadline.
Meanwhile, repeated partial transcripts could cancel source lookup before it finished.

| Situation | Implemented behavior |
| --- | --- |
| Normal result, silence or no-match endpoint | Reuse the healthy service sequentially with a fresh request listener; the existing 300 ms rearm gap remains |
| Service never becomes ready | Level animation does not count as readiness; 12-second startup recovery remains bounded |
| Ready microphone stays quiet | No timer restarts it merely because optional callbacks are absent |
| Five-minute speech without partial/level callbacks | Remains active; no 45- or 90-second absence cutoff |
| End of speech followed by missing final | First endpoint starts a fixed 15-second deadline; duplicates do not move it |
| Ten minutes after actual speech with no changed text | Ask for the captured final once; allow 15 seconds before replacing an unresponsive instance |
| Valid continuing recognition segment | Clear the preceding endpoint deadline, unless the app has already requested a stop |
| Rapid partial revisions | Show heard words immediately; retain one active lookup and one newest pending query |
| Same words in a final callback | Preserve finality without launching the same successful retrieval again |
| Lookup times out and the user repeats it | Same words can retry; failure is not permanently deduplicated |
| Back, Stop, background or mode change | Discard pending work; an obsolete completion cannot restart it |
| Empty callback after a long pause | It fences stale callbacks but does not capture old context for the next meaningful phrase |
| Independently repeated words | Keep them; the app does not guess an overlap and delete a religious word |

The ten-minute speech-progress cap is a deliberate recovery policy, not an acoustic failure
detector. Quiet readiness has no such cap. Provider endpoints, restart delays and Android
lifecycle behavior still prevent any universal promise of gapless capture.

## Context and faint speech

The app now supplies optional API 33 vocabulary hints from source-backed collection names and
the explicitly open Arabic passage. Each request receives an immutable snapshot. Updates wait
for the next normal request rather than interrupting current speech. The bounded hint budget is
24 entries, 80 Unicode code points per entry and 2,048 UTF-8 bytes overall.

Hint construction retains adjacent Arabic, Hindi, Urdu and English negative particles. It does
not truncate a long qualified phrase into a positive one. It does not use a previously retrieved
top result to predict what the user must have said. Returned speech text, source Arabic and
ranking evidence remain separate.

These hints can assist domain terminology when the provider supports them. They cannot recover
words absent from the recording. The current `SpeechRecognizer` owns its capture stream:
changing the RMS animation does not amplify that audio. This patch therefore does not claim
to have added automatic gain control, denoising, a new speech model, a cloud transcription API,
or provider-verified segmented audio capture. No recording is saved by the app.

Direct audio enhancement would require an owned `AudioRecord` stream and verification that the
selected provider actually accepts its audio-source descriptor. An unsupported provider can
open its own microphone instead; adding that path without a device test can introduce competing
captures and silence. Physical faint/noisy speech accuracy remains a separate measured gate.

## Focused reproducible checks

```sh
python3 tools/live_preview.py --check-voice-recovery --check-lifecycle
```

The controller tests use the real controller, main-loop timers, framework recognizer calls and
Robolectric's speech-provider shadow. They cover startup, long silence/speech, duplicate endpoints,
segment deadlines, warm reuse, stale callbacks, permission/consent, lifecycle release and hint
snapshots. They supply callbacks, not recorded microphone audio.

The Activity dispatch tests use the real app, content stores and search workers. Blocked-worker
fixtures verify that burst revisions preserve the running lookup and immediately show latest
heard text. Other cases exercise same-ticket search opening, Stop, Back and repeating an actual
timed-out search. No substitute search engine is used for those checks.

Core checks additionally cover 101 partial revisions, one newest pending final, failure-aware
deduplication, long-pause context, independent repetitions, source-negative boundaries and bounded
multilingual hints. These assertion counts include loop checks and are not recognition-accuracy
measurements.

### Observed verification

| Check | Result |
| --- | --- |
| Controller recovery + actual Activity dispatch + existing lifecycle | 18 methods passed in 18.337 seconds |
| Related native layout, input and Hadith snippet checks | 6 methods passed in 14.552 seconds |
| Integrated core regressions | 3,215 assertions passed, including 133 queue assertions |
| Quran fixture | 26/26 retrieval cases and 20 unsupported-query abstentions passed |
| Source integrity | 6,236 ayah coordinates, 77,881 word ranges and 31,180 translation identities passed |
| Android API 35 compile | Resources/manifest linking and strict Java 17 compilation passed |

The native test environment emitted its existing resource-ID/SQLite CloseGuard diagnostics;
JUnit reported zero failing methods in the passing runs. These are host checks, not an installed
APK, a real microphone recording, noise benchmarks or a measured mobile frame rate.

## Primary API contracts

- [SpeechRecognizer lifecycle, main-thread and terminal requirements](https://developer.android.com/reference/android/speech/SpeechRecognizer)
- [Optional recognition callbacks](https://developer.android.com/reference/android/speech/RecognitionListener)
- [RecognizerIntent hints, segmented sessions and audio-source behavior](https://developer.android.com/reference/android/speech/RecognizerIntent)
- [AutomaticGainControl requires an AudioRecord session](https://developer.android.com/reference/android/media/audiofx/AutomaticGainControl)
- [NoiseSuppressor availability and session ownership](https://developer.android.com/reference/android/media/audiofx/NoiseSuppressor)
- [Android audio-input sharing](https://developer.android.com/media/platform/sharing-audio-input)
