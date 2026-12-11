# Joined Arabic search and source quotation priority

Validated on 11 December 2026, following merged PR #214.
Search trace version: `ranked-16-attested-spacing`.

## Failures found through live use and actual source tests

The native Codespace preview returned no Hadith for `انماالاعمالبالنيات`,
although its spaced words retrieved the archived narration. The production
Quran factory likewise returned no source for `قلهواللهاحد` or
`ولاتقتلواانفسكم`. A partially joined negative, `ولاتقتلوا انفسكم`, was more
serious: the original morphological path accepted Q4:66 and Q2:54 after losing
the negative boundary. Q4:66 was also observed as the second live result.

The first repair exposed a separate integration failure. Q112:1 was correctly
retrieved but ranked 94th behind 93 Hadith quotations of the same words. The
actual Activity rendered only the first 50 entries, so the original Quran
source was absent from the visible list. The native test failed with exactly
that state. These were source/ranking failures, not assumed transcription errors.

## Bounded spacing recovery

`WordSpacing` uses corpus vocabulary to propose missing or misplaced word
boundaries. Every proposed form conserves the normalized input characters.
Retrieval remains indexed; Hadith never scans the complete source library for
each query. A proposal is accepted only after the original compact input is
proved against one complete, contiguous source-token span.

The general repair path accepts Arabic phrases of 6–96 normalized UTF-16 units,
at most 16 words and four proposed forms. Generated dictionary words need at
least two code points and occupy at most 32 UTF-16 units. Whole-phrase vocabulary
enumeration is bounded at 2,496 terms. Separate negative-token lookup has
per-token bounds and preserves protection when surrounding noise exceeds the
whole-phrase repair budget. Database lookups are batched, cancellable and use the
existing vocabulary index. Hadith retains its 1,201-payload candidate ceiling;
repaired totals are explicitly limited candidates, not an exhaustive count.

Known whole words are not relabeled as hidden negative particles. Explicit
negative occurrences need witnesses inside the same source span. An attested
joined negative cannot escape through the old unsplit spelling, morphology,
translation or pronunciation path. A reproduced over-budget Hadith query is
also covered. Independent positive and ordinary literal queries keep their
existing paths, including exhaustive two-word paging.

These bounds deliberately do not promise recovery of every combination of
misspelling, arbitrary reordering, omitted words and missing spaces. The new
lane establishes normalized character agreement; it does not infer meaning.

## Derived evidence stays separate from the original query

The query field, remembered-search identity and exported original query retain
the user's input. A nonempty `evidenceQuery` comes only from the verified source
span. `TextMatch.verifiedSpacing` distinguishes this proof from a generic spacing
suggestion or an approximate pronunciation comparison.

The verified constructor requires complete source-phrase evidence, then records
`exact=0` and `phrase=false` for the original joined input. Generic repairs keep
their pronunciation metadata and cannot claim verified source characters.
Quran result copies, federation and the export trace preserve this distinction.

At otherwise equal evidence and speech-hypothesis priority, an original Quran
source now precedes Hadith quotations of the same verified compact wording.
The proof flag participates in the common comparator before the corpus tie, so
comparison remains symmetric and transitive. Stronger literal evidence and
earlier recognizer hypotheses still take precedence. Generic spacing receives
no quotation-priority bonus.

## The displayed passage is the passage that was proved

A repaired result is labeled as a spacing match. Its excerpt and highlighting
use the ordered, attested source phrase. An earlier dense but reordered group of
the same words cannot substitute for that phrase. Highlights paint original
characters, combining marks and complete Unicode boundaries without bold or
font-size changes. Opening a Hadith retains the complete archived text and
scrolls to the actual painted UTF-16 span.

Ordinary unordered search keeps its existing compact excerpt behavior. The
stricter contiguous path is enabled only by nonempty verified source evidence.

## Validation

The complete repository gate passed **3,518 core assertions**, **31/31 retrieval
fixtures**, all 20 unsupported-query cases and all 64 literal Quran pair
co-occurrences. It also verified 6,236 source coordinates, 6,122 consecutive
transitions, 77,881 original word ranges and 31,180 translation identities.
API35 resource/manifest linking and Java compilation passed. The host corpus
run reported p95 182.3 ms; this is not a handset latency guarantee.

The actual HadithStore regression recovers unchanged Bukhari 1 from six joined,
split, vocalized and source-scoped inputs. Negative/nonsense controls, indexed
cancellation and the candidate bound pass. All 51,262 literal pair matches retain
their paging behavior, including 13 page-parity comparisons and the existing
32 MiB temporary-file limit on the final 50-record page.

The actual production Quran/Hadith federation passed **68 assertions**. The
joined Q112:1 query now ranks the Quran source first while retaining all 93
matching Hadith quotations. Both joined negative forms rank Q4:29 first with
four Hadith quotations and exclude the two unsupported Quran examples.

Native API35 validation covered **17 distinct methods**: six source/snippet and
eleven Activity voice-dispatch methods. The combined 83.786-second run passed
16 methods; its remaining failure was the new test expecting `112:1` instead of
the source model's canonical `Q:112:1`. After correcting that fixture and its
negative-control IDs, the complete three-query method passed in 12.580 seconds.
The production inputs were unchanged between those runs. The final focused
generation was `1796992455242567347-dd45edfc`; all 64 app/core Java inputs and
all ten preview templates match the final working files byte-for-byte.

The native method retains the joined query, verifies the top source and its
original highlighted words, and excludes Q2:54/Q4:66 for both joined negative
forms. The Hadith method clicks the actual source card and confirms unchanged
full text. A separate adversarial excerpt test places the same words in a
different order before the actual contiguous phrase and verifies that only the
proved passage is painted. Live browser checks remain separate from host gates.

No Quran, translation, Hadith source text or authenticity metadata was edited.
No speech model, external transcription API or audio-upload path was added.
These source/native tests do not measure recognition of real whispers, noisy
recordings or physical microphone hardware.
