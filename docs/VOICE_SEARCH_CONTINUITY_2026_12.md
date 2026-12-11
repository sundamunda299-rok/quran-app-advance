# Voice alternatives, manual scroll priority and bounded Hadith page loading

Validated on 2026-12-11, following the resilience changes in PR #212.

## Problems reproduced and changes made

### Preserve useful recognition alternatives across adjacent utterances

Previously, the next utterance inherited only the provider's previous primary
transcript. If the first result was wrong and the second result was useful,
speaking the rest of the phrase could make a correct search result disappear.

`VoiceTranscript` now keeps a bounded beam of provider-origin alternatives.
The primary display remains the provider's primary transcript. Search receives
at most five distinct recent combinations; rank-sum ordering gives both a
current alternative and a historical alternative access to the existing
three-query consumer budget. At most 25 pairs are considered per update.
Existing character/token bounds, pause expiry, reset and stale-utterance fences
remain in force. No source wording is inserted into the recognized transcript.

Reader alignment uses a separate immutable `primaryContextHypotheses` list.
It retains the previous primary context, so a historical alternative that
omitted a negative cannot become proof that the user read an affirmative line.
The dispatch queue keys the actual mode-specific evidence; it does not drop a
new search solely because its displayed primary wording stayed the same.

The native regression feeds `لا الأعمال` / `إنما الأعمال` as provider
alternatives, followed by `بالنيات`. The displayed field stays
`لا الأعمال بالنيات`; the stored Bukhari 1 result can still be found through
the alternate recognition and is labeled as such. Original source text is
unchanged. This is a callback/retrieval test, not an acoustic recognition test.

### Load only the selected page's complete Hadith bodies

The exhaustive two-word path previously sorted full Hadith records before
applying `LIMIT` and `OFFSET`. A late page of a common pair could cause SQLite
to spool a large amount of source text to temporary storage.

The same filters, count, proximity sort and deterministic tie order now select
identities first. Complete records are fetched only for the bounded page
(at most 200), and restored to the selected identity order. Cancellation is
passed through both queries and checked while materializing records. An offset
beyond the exact total returns an empty page without performing the sort.

This preserves exhaustive enumeration and ranking. It does not make a late
offset constant-time: SQLite still evaluates sort keys across candidates.

### Yield to accessibility and keyboard scrolling

Reader follow already yielded to touch. It now also yields after a handled
vertical accessibility-scroll or keyboard-scroll command. The four-second
yield extends through the resulting native scroll movement. Programmatic
follow scrolling does not create a manual yield, and an already-held finger
remains authoritative. Native tests cover accessibility scroll, PAGE_DOWN and
SPACE, then verify that following resumes after the yield.

## Verification

| Gate | Observed result |
| --- | --- |
| Complete `tools/check.py` source gate | 3,349 core assertions; 26/26 retrieval cases; 20 absent-query abstentions |
| Literal Quran pair coverage | All 64 source co-occurrences remain reachable |
| Source identity | 6,236 ayah coordinates, 77,881 word ranges and 31,180 translation texts/footnotes verified |
| Quran continuity checks | 6,122 consecutive source transitions checked |
| Resources and Java | API 35 resource/manifest and Java compilation passed; this is not an APK/device build |
| Combined native API 35 suite | 33 methods passed in 76.524 seconds: 15 recovery, 10 dispatch, 4 lifecycle, 4 reader-follow |
| Beam-focused checks | 31 focused assertions, including 300 utterances, bounded histories, reset and stale callbacks |
| Actual Hadith store | 13 pair-page parity scenarios, cancellation phases and 50 federated runtime assertions passed |
| Restricted spool regression | Old full-record page query fails under a 32 MiB per-file write limit; ID-first query returns the final 50 of 51,262 actual pair matches |

The spool regression runs in an isolated child process with the pinned
SQLite JDBC 3.45.3.0 implementation. An additional host observation using Python
SQLite 3.53.1 measured peak temporary-file sizes of 135,777,751 versus
6,082,007 bytes (about 129.5 versus 5.8 MiB), with the same 50 identities and
ordering. One observed query took 0.688 versus 0.161 seconds. These figures are
host observations, not Android handset latency or memory guarantees.

The complete host retrieval fixture reported p95 212.0 ms. No claim of a
universal 15 ms search time, whisper/noise recognition accuracy, or unsupported
speech-provider capability is made. Device microphone and provider behavior
still require real audio testing.

## Reproducing the durable gates

Run `python3 tools/check.py` with the documented Android API jar and `aapt2`
options for source, resource and Java validation. The Hadith runtime checker
includes pair-page parity and the restricted-spool child process. Run the native
voice recovery, dispatch and lifecycle options documented in
`tools/live-preview/README.md`; the lifecycle option includes reader-follow.

Local immutable validation generation for the combined run:
`1796989874998821072-312c2b0d`. Local logs are generated evidence, not application
assets. Corpus files, stored narration wording and source authenticity metadata
were not rewritten by these changes.
