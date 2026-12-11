# Native live review and search corrections

Review date: 11 December 2026. The work follows the initial unified search/voice
upgrade and uses the real Android/Java application in its Codespace.

## Working live development loop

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
| `rahman rahim` ranked prefixed basmalah passages before the direct short passage; reversing the words promoted 12:64 | Verify consonant-key candidates against vowel-preserving pronunciation forms; preserve one-to-one token matching; use source specificity and numeric Quran coordinates only after stronger evidence ties |
| Lossy pronunciation equality was described as exact tokens/an exact phrase | Explicit pronunciation provenance, zero literal-token credit and no exact-phrase claim; the UI and exported retrieval trace preserve this distinction |
| Rotating a foreground Activity silently disabled an enabled microphone | Retain only a small immutable nonconfiguration intent, close the old controller, and resume after current foreground/permission/preferences checks |
| Entering Follow after navigating in Search mode could retain the old passage | Cancel stale work and reset source alignment to the visible passage while leaving the enabled recognizer session running |
| The host preview turned `:` into `;`, lost Ctrl+A, and could not correctly deliver Unicode typing | A preview-only AWT/Android input adapter preserves typed text, IME input, modifiers and explicit clipboard editing through the normal Android editor |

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
Al-Baqara 2:255.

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
| Combined native suite | 7 passed, zero failures/errors |
| Watcher failure, recovery and ownership behavior | 3 tests passed |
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
python3 tools/live_preview.py --check-layout --check-input --check-lifecycle
```

The native preview and deterministic clock checks do not establish real-device
transcription accuracy or uninterrupted capture across a provider restart.
The installed Hadith pack remains Arabic-only; recognizing a collection name in
Hindi/English does not add a translated Hadith corpus. Source Arabic, attributed
translations and source identities remain authoritative and are not rewritten by
search repairs.

The broader design and original verification are recorded in
[Search, persistent voice and reader following](VOICE_SEARCH_UPGRADE_2026_12.md).
