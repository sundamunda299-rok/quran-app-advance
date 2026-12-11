# Smart search: references, complete literal retrieval and responsive results

This upgrade extends the existing offline Quran/Hadith search. It keeps the
archived source text, verse coordinates, translations and authenticity metadata
unchanged. The application still retrieves source records; it does not generate
new scripture or claim that every paraphrase has an exact match.

## One search field

The search field accepts ordinary remembered words, explicit requests and exact
references. Words can appear in a different order or far apart in a source
record. Complete literal evidence remains stronger than a related topic suggestion. Strong
source-grounded topics can rank above weak meaning suggestions from the other
corpus. If complete matches from one corpus fill the first page, a visible
button opens the other available corpus through the existing scope filter.

Examples of reference input:

| Input | Meaning |
| --- | --- |
| `25, 32`, `25:32`, `25 / 32`, `25 32` | Surah 25, ayah 32 |
| `२५, ३२`, `٢٥، ٣٢` | The same coordinate with supported decimal digits |
| `सूरह पच्चीस आयत बत्तीस` | Explicit Hindi spoken-number reference |
| `आयत दो सौ पचपन सूरह दो` | Reversed, explicitly labeled coordinate |
| `surah Al-Baqara ayah 255` | Exact bundled roman Surah name |
| `سورة آل عمران آية 200` | Exact bundled Arabic Surah name |
| `सूरह Al-Furqaan आयत बत्तीस दिखाओ` | Explicit request around an exact name and number |
| `Bukhari 1` | Existing collection/record reference |

The live result previews a valid Quran coordinate without building the full-text
index. Tapping Search or the keyboard Search action opens the reader at that
exact ayah. Typing an intermediate value such as `25, 3` does not steal the
editor before the user finishes `25, 32`. Incomplete and invalid coordinates
produce correction help; they are never clamped to a different ayah. A bare
single number retains the existing Hadith-number routing. An explicit corpus
filter remains authoritative.

Reference parsing is bounded to 256 characters and recognizes the whole input.
It does not extract unrelated numbers from remembered prose. Named references
use the 114 exact bundled Arabic/roman name pairs and their verified ayah
counts, with explicit Surah and Ayah labels. Unknown names are not guessed.
Hindi cardinal spellings are finite, attributed CLDR data with a small explicit
alias set. The query shown in the field and stored in retrieval provenance
remains the user's original wording.

## Quran retrieval

The existing literal, word-form, pronunciation and meaning lanes remain. New
posting-based eligibility checks avoid expensive scoring of records that cannot
meet the same evidence requirements. The optimization imposes no word-distance
or word-order cutoff. Source word counts are reused rather than repeatedly
tokenizing every accepted candidate.

An explicit request such as `मुझे नमाज और सब्र वाली आयत दिखाओ` can produce a
secondary formulation that omits the request scaffold. The original literal
formulation remains independently searchable. This matters because words such
as `show`, `tell`, `أرني` and `أعرض` also occur in the actual source/translation.
Removing a word merely because it starts or ends a query would lose quotations.
Bare `show mercy`, `tell them that the water`, `أرني` and `أعرض` therefore retain
their literal source behavior.

Curated topic aliases cover additional common concepts, including patience,
intentions, deeds, charity, mercy and parents. These are labeled meaning
retrieval, not exact quotations. Distinct concepts such as sadaqah and zakat
remain separate. Unknown requests can return no supported source match.

Explicit negatives remain required evidence. This includes normalized `don't`
and Hindi `न`/`ना`, in addition to the existing protected negative vocabulary.
A negative may bridge only to another supported negative, and a repeated
negative requires distinct source occurrences. These are conservative token
guards, not a claim of complete sentence-level logical interpretation.

Each original word-gloss field and full translation edition now keeps its own
search boundary. Previously, joining them could invent an apparent phrase
between an English gloss and the following Hindi gloss. Complete word recall
across those fields still works, but **Exact phrase** requires a contiguous
span inside one original field. Generated Hindi-to-Hinglish spellings retain
retrieval value and are labeled as derived meaning evidence; they do not count
as literal source words. Compact field/generated-token bitsets preserve that
distinction without duplicating the full index. Cold index preparation also
checks interruption while reading and romanizing translation fields.

Word order and proximity also require positions in one source field. When the
same remembered words occur together in a real translation, that allocation
takes priority over a shorter artificial boundary between fields. Otherwise,
complete and sparse word recall remain available without a fabricated order or
distance claim. Reversing the words does not remove their lexical coverage.

## Hadith retrieval

The installed Hadith corpus contains original Arabic records. Literal queries
with 3–12 query words, including repetitions, now use complete indexed intersections and deterministic
pagination, extending the existing exhaustive one-/two-word behavior. An exact
phrase no longer hides other records containing every query word in a different
order. Repeated words are checked against actual source occurrence counts.

SQLite sorts compact record identities first. Only the requested page's complete
bodies are materialized, with cancellation checked during both phases. This
avoids sorting hundreds of megabytes of Arabic bodies for a late page. Offset
pagination is still work proportional to its candidate set; it is not promised
to be constant-time.

For supported Hindi, Hinglish and English topics, each recognized concept must
have an attested Arabic alias in the source. All required concept groups must
be witnessed. The result is labeled **RELATED TOPIC**, carries the original
query and highlights only witnessed Arabic words. It is not presented as a
Hindi Hadith translation, a literal quotation or an authenticity judgment.
Generic standalone person labels are not treated as useful topic queries.

The Hadith topic lane also recognizes a small set of Hindi/Hinglish remembered
sentence frames. Deeds-and-intentions requests can include connectors such as
`के हिसाब से` and `ke hisab se`. Brother/self/love wording requires all three
concepts to be present in the query and witnessed in the same Arabic record.
These reductions keep unknown content words, negatives and quantities blocking;
they do not alter Quran matching or turn remembered wording into a quotation.

The ordinary fuzzy-search cache now records its candidate budget. A smaller
400-candidate internal recall probe cannot silently satisfy a subsequent
1,200-candidate typed search. Once the sufficient cache is built, its subsequent
pages reuse the same candidates and do not rescore all source bodies.

## Loading, controls and recovery

Quran and Hadith workers publish independently. A ready source appears while
the other source is still searching. A separate small worker handles exact
references and result metadata, so a full-text build cannot block those tasks.
Coalesced rendering keeps a later source completion from being dropped during
an earlier result batch.

Every result round owns a generation, query, scope and cancellation signal.
Old worker completions, detached fields and retained checkboxes cannot overwrite
or select results for a newer query. First results for a new query start at the
top; later source updates preserve the current scroll position.

Results use a 50-card window with Previous/Next navigation. Advancing a page
releases the preceding Android text layouts instead of rebuilding the entire
prefix. A new page starts at its top; loading additional Hadith records into the
same page preserves the scroll position. Detached navigation controls cannot
skip a newer page or change a different query. Selected source IDs remain
available for PDF export even when their cards are on another page.

Translation lookups split missing IDs into batches of at most 400, plus the
edition parameter. A focused test enforces a 999-bind SQLite limit and compares
all 6,236 returned English records with an independent source query, including
mixed cache hits, duplicate IDs, unknown IDs and edition changes.

The multiline field exposes a keyboard Search action and has accessible Clear
and Search buttons. Its help changes with the selected corpus. Clearing cancels
pending work and keeps the editor available. Invalid references stop loading
and show correction help. A failed source retains the other source's matches
and offers Retry. Optional translation/grading failures preserve the available
original text and expose a separate details warning; a successful retry clears
the previous clickable/accessibility retry state.

Quran reference cards do not highlight the Surah name as quotation evidence.
Hadith topic evidence is not used as a literal voice-follow anchor or as a
verified contiguous quotation in excerpts and exports.

## Microphone recovery

Synchronous failures while creating a recognizer or calling `startListening`
now participate in the existing provider-health counter. Previously those
failures could repeatedly enter a generic retry path without reaching the
already-authorized fallback. The existing three-failure threshold, bounded
backoff, foreground/session checks and user-selected provider permission remain.
Security/permission exceptions remain fatal rather than authorizing fallback.

A late permission result after Stop no longer restarts capture or falsely says
that a granted permission was denied. A current permission request still starts
normally on a grant and explains a real denial. Native tests exercise actual
Activity permission dispatch, avoiding a fixture that would leave Android's
internal permission-request flag set.

Speech-provider shadows cannot establish whisper, noise or handset microphone
accuracy. Those behaviors still depend on the actual device and installed
recognition provider.

## Reproducible checks

`tools/check.py` verifies the archived content hashes and coordinates, all core
checks, complete Quran retrieval fixtures and optional Android resource/Java
compilation. `tools/check_hadith_runtime.py` verifies actual production
HadithStore behavior through pinned host SQLite adapters, including exhaustive
pages, repeated source words, independent source-ID oracles, cancellation and
the 32 MiB temporary-file write budget.

`tools/check_federated_search.py` runs the original federation suite, the
additional actual-corpus Quran checks and the bounded translation-read checks.
An independent source-field suite checks artificial language/edition seams,
genuine phrases in four languages, generated spellings, and untouched source
identities against original SQL fields rather than the search index itself.
The new native UI checks run through the
actual app with API 35 native graphics:

```sh
python3 tools/live_preview.py --check-search --check-voice-recovery --check-snippets \
  --check-layout --check-input --check-lifecycle
```

Each test family gets a fresh JVM. Per-family logs, the source snapshot hashes
and generated layout images are retained. Standard CI runs these native search
checks in addition to the existing content, reader, lint and Android build gates.

The search check also runs a paced scenario matrix using one real Application
and Activity: word-order changes, distant words, Hindi topics, numeric/spoken/
named references, unsupported queries, negative words, scope changes, canceled
queued jobs, stale selections, Clear and reader round trips. Source text and
current-query ownership are asserted after each scenario.

An explicitly requested long run uses real monotonic elapsed time:

```sh
python3 tools/live_preview.py --search-soak-seconds 10800
```

It continuously exercises the same scenarios and logs operation counts,
recent UI latency, heap and thread observations every 30 seconds. Simulated
Android frame time does not count toward elapsed wall time. These measurements
are host diagnostics, not Android phone latency or battery guarantees.

The existing verification workflow also accepts an explicit manual endurance
run without repeating the normal build and historical review jobs:

```sh
gh workflow run verify-offline-content.yml --ref YOUR_REVIEW_BRANCH \
  -f search_soak_seconds=7200
```

The default value `0` retains standard verification. A positive duration runs
only the requested endurance check, streams its live heartbeat, and preserves
the exact app/core source hashes and complete test log. Its concurrency group
is separate from normal branch verification, so a later push cannot silently
cancel an already running endurance observation.
