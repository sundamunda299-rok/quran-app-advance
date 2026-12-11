# Native live review and search corrections

Review date: 11 December 2026. The work follows the initial unified search/voice
upgrade and uses the real Android/Java application in its Codespace.

## Working live development loop

The later [voice reliability follow-up](VOICE_RELIABILITY_2026_12.md) adds warm recognizer reuse,
fixed recovery deadlines, source vocabulary hints and bounded source-worker dispatch. Its
18 voice/lifecycle and six related native methods, plus 3,215 core assertions, are recorded
separately below that implementation report; the original UI measurements in this file remain
historical observations of the earlier preview review.

The Codespace has the actual app in a private noVNC preview beside its Java editor.
The preview runs `QuranApp`, `MainActivity`, production search/store code, compiled
Android resources and installed source assets under Robolectric API 35 native
graphics. It is not a substitute web implementation.

Saving a Java change was observed to compile a new isolated generation, restart the
app, and expose the changed UI without manually restarting the preview runner.
The previous app remains available while compilation runs. The preview restarts
the native process after a successful build, so transient navigation resets.

Use the VS Code **Native app: live preview** task, or:

```sh
python3 tools/live_preview.py --watch --display :99 --port 6080
```

Keep the forwarded viewer port private. See the
[complete setup guide](../tools/live-preview/README.md) for dependencies and checks.

## Issues found and corrected

| Observed issue | Correction |
| --- | --- |
| The cold reader displayed an empty operation strip and the microphone could overlap bottom navigation | Initialize the strip before attachment; schedule microphone positioning after layout and navigation changes |
| Search explanations occupied several lines before the reading actions | Keep the source text visible and open the complete explanation through **Why this match?** |
| A long ayah placed its Open button far below the first screen | The Quran result card itself opens the passage, consistent with the Hadith card |
| A Hadith result showed the narrator chain while the matched matn stayed below a second five-line clip | Select a compact original-text excerpt around literal query evidence, retain adjacent negation at the boundary, and display the complete bounded excerpt; tapping still opens the unchanged full source |
| `rahman rahim` ranked prefixed basmalah passages before the direct short passage; reversing the words promoted 12:64 | Verify consonant-key candidates against vowel-preserving pronunciation forms; preserve one-to-one token matching; use source specificity and numeric Quran coordinates only after stronger evidence ties |
| Lossy pronunciation equality was described as exact tokens/an exact phrase | Explicit pronunciation provenance, zero literal-token credit and no exact-phrase claim; the UI and exported retrieval trace preserve this distinction |
| Rotating a foreground Activity silently disabled an enabled microphone | Retain only a small immutable nonconfiguration intent, close the old controller, and resume after current foreground/permission/preferences checks |
| Entering Follow after navigating in Search mode could retain the old passage | Cancel stale work and reset source alignment to the visible passage while leaving the enabled recognizer session running |
| The host preview turned `:` into `;`, lost Ctrl+A, and could not correctly deliver Unicode typing | A preview-only AWT/Android input adapter preserves typed text, IME input, modifiers and explicit clipboard editing through the normal Android editor |
| After Hindi then Arabic typing, the remote desktop ran out of empty keycode rows and dropped newly encountered letters | On a newly created, ownership-verified Xvfb only, free media-only key rows for Unicode while preserving text, navigation and modifier mappings; existing displays remain untouched |

Pronunciation normalization also preserves lexical `wa` prefixes and explicit
Roman negative particles. A remembered negative phrase needs a corresponding
source witness; a missing negative word cannot disappear into a shorter positive
pronunciation match. This is an evidence constraint, not a general semantic-scope
or theological interpretation engine.

## Checks and observed boundaries

The browser review exercised the real query field, source filters, Quran and Hadith
result opening, long Hadith scrolling, the microphone options, and the matching
details dialog. Unsupported text (`zzqxvv plmkz`) returned zero results rather than
an invented source match. `bukhari 1` opened Sahih al-Bukhari 1; `2 255` resolved to
Al-Baqara 2:255. On the rebuilt preview, typing the literal `2:255` also resolved
the reference, and tapping the long result card opened that passage directly.

The rebuilt app was then exercised through the browser's actual remote keyboard,
not by assigning its search query in code. `rahman rahim`, the reversed
`rahim rahman`, `rahmaan raheem`, and Hindi `रहमान रहीम` all placed 1:3 first,
with the counts below. Ctrl+A replaced the existing query; the **Why this match?**
dialog identified pronunciation evidence without claiming an exact phrase.
Arabic `الأعمال بالنيات` and reversed `بالنيات الأعمال` each returned five
Hadith matches and zero Quran matches; both placed Sunan Abi Dawud 1882 first.
This live check also exposed a presentation defect: the five-line Hadith card
could show only the opening narrator chain even when the matched matn was later
in the record. The excerpt follow-up is recorded with its focused tests below.

After that follow-up, the ten-word reordered query
`الأعمال نوى إنما بالنيات لكل امرئ ما وإنما كانت فمن` was entered in the live
Android field. Sunan Abi Dawud 1882 appeared first with the matching matn visible
and highlighted; Sahih al-Bukhari 1 followed. Tapping the first card opened its
complete source at the highlighted passage. Broad long-query counts are candidate
counts, not an exhaustive claim that every returned record matches every word.

The production index was also built through `ContentStore.buildSearch`, including
its Easy Hindi/Hinglish shadows. This matters because a smaller base-corpus
fixture does not reproduce all candidates seen in the app.

| Production-index query | First Quran result | Candidates |
| --- | --- | ---: |
| `rahman rahim` | 1:3 | 140 |
| `rahim rahman` | 1:3 | 140; the same source IDs as the forward query |
| `rahmaan raheem` | 1:3 | 120 |
| `रहमान रहीम` | 1:3 | 119 |
| `sabr` | 103:3 | Topic ordering retained |
| `la taqrabu zina` | 17:32 | Explicit negative witness required |

Different spelling/script formulations can have different approximate candidate
sets; no universal equality or exhaustive fuzzy-recall claim is made.

| Automated check | Result |
| --- | --- |
| Native reader/dock layout | 2 test methods passed |
| Actual search-field keyboard/clipboard/IME adapter | 1 test method passed |
| Actual Activity voice lifecycle and mode changes | 4 test methods passed |
| Final combined native suite | 10 passed in 39.719 s, zero failures/errors |
| Actual Hadith snippet visibility, source preservation and full-record opening | 3 test methods passed, including 100%/200% font scales and adjacent negation |
| Expanded long Arabic/mixed Unicode input | Exact queued and paced text preserved through the actual Android search field |
| Watcher failure, recovery, ownership and keyboard-map preservation | 7 tests passed |
| Core regression assertions | 3,037 passed |
| Full Quran retrieval fixture | 26/26 cases and 20 unsupported-query abstentions passed |
| Full Quran identity/literal coverage | 6,236 coordinates, 6,122 transitions and all 64 known literal-pair occurrences passed |
| Actual production federated/store harness | 46 checks passed, including the full runtime index factory |
| Full integrated `tools/check.py` with API 35 and JDK 17 | Passed content/translation integrity, resources/manifest link and actual Android Java compilation |

The final integrated corpus fixture recorded MRR@10 0.974 and host-JVM p95
206.1 ms. These are measurements of this small regression fixture, not phone
latency, recognition accuracy or population-level quality claims. Compilation and
resource linking do not themselves produce an installed or signed APK.

The lifecycle tests use the official speech-recognizer shadow. They cover old
controller disposal, foreground/background transitions, explicit Stop, revoked
permission, missing provider settings, configuration restoration, screen
preservation and a fresh Follow target. Process-death Bundle restoration keeps the
microphone off. They do not supply physical microphone audio.

```sh
python3 tools/test_live_preview.py
python3 tools/live_preview.py --check-layout --check-input --check-lifecycle --check-snippets
```

The excerpt follow-up compiled the actual app/core sources with Java release 17
and passed its three focused API 35 native tests in 7.970 s. They use the archived
Sunan Abi Dawud 1882 record, check that the selected matn and literal highlights
are actually visible, and verify that opening the card preserves the complete
source text byte for byte. The long-input follow-up passed in 9.141 s; it verifies
the Android input path, independently of the browser-to-X11 transport.

The desktop keyboard map is finite. Its original and revised maps are saved by
the preview runner, and startup reports the available Unicode slots. The live
display increased from 19 to 114 free slots after applying the reserved map.
New owned Xvfb instances use `-noreset` so that this map survives between setup
clients; a persistence check rejects a discarded map instead of claiming success.
The server
advertised Extended Clipboard during this review, but direct remote clipboard
paste was not established by the browser check; a clipboard panel's contents do
not prove delivery to the Android field.

The native preview and deterministic clock checks do not establish real-device
transcription accuracy or uninterrupted capture across a provider restart.
The installed Hadith pack remains Arabic-only; recognizing a collection name in
Hindi/English does not add a translated Hadith corpus. Source Arabic, attributed
translations and source identities remain authoritative and are not rewritten by
search repairs.

The broader design and original verification are recorded in
[Search, persistent voice and reader following](VOICE_SEARCH_UPGRADE_2026_12.md).
