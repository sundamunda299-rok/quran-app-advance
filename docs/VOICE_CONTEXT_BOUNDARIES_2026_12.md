# Search context, reader boundaries and retained result ownership

Follow-up validation dated 2026-12-11, based on merged PR #213.
Retrieval trace version: `ranked-15-context-windows`.

## Source context survives bounded retrieval

The short-query negative witness check was bypassed by three independent
long-query paths: a ten-token Hadith window, the corpus-rarity anchor probe,
and a Quran character window. Each could begin at a predicate while dropping
its immediately preceding negative. Actual installed-source regressions
demonstrated unsupported Bukhari 1 and Quran 2:54/4:66 matches through these paths.

`QueryContext` now selects original token positions. A predicate and its
immediately preceding protected negative run fit within the budget together or
are omitted together. Overlapping positions are deduplicated; separate negative
occurrences are not collapsed just because their spelling is identical. Unknown
vocabulary does not remove the adjacent negative from a rarity-selected anchor.
Character windows start/end at complete original tokens and have bounded context
look-behind. Context-only and over-budget fallback probes are omitted.

Independent positive quotation windows remain independently searchable. This
preserves adjacent lexical context; it does not infer the grammatical scope of
every negative in an arbitrary paragraph. Corpus text and highlight offsets are
unchanged. Core, actual HadithStore and production Quran/federated harnesses each
failed their new regression before the correction and passed afterward.

## Source hints retain joined Arabic particles

The existing hint-only protected particle list now accepts one explicit `و` or
`ف` prefix. Actual Q2:189 and Q46:32 previously split `وَلَيْسَ` / `فَلَيْسَ`
from the following source word at a hint boundary. The new hints keep those
groups together while preserving the original characters, order and size/count
bounds. Oversized groups are omitted. This does not add a general Arabic root
guesser or rewrite the provider's recognized text.

## Read the actual first-ayah body

Some stored first ayahs contain the unnumbered four-word Bismillah before a
single-word body. The generic single-word gate previously counted all five
source tokens and could not follow the body. In Q55:1, the normalized word also
occurs earlier in the Bismillah, creating a distinct source-offset ambiguity.

An attested local Quran candidate can now identify the exact one-word body after
the verified four-token prefix, only for the current/canonical-next source. Its
five-token source identity stays intact and it cannot certify that skipped header
words were spoken. Confirmed header progress, stronger multiword evidence,
distant sources, unsupported metadata, fuzzy singleton input and unmatched
negative context remain conservative.

At most three current local recognition alternatives are considered for this
specific case. A clean exact singleton can resolve an equally scored noisy
primary, without replacing a stronger multiword match or changing the displayed
primary transcript. Actual Q55:1 native tests verify the final nominative
`ٱلرَّحْمَٰنُ` range, unchanged source text and unchanged line geometry.

## Manual wheel scrolling has priority

An actual API35 mouse-wheel event was handled by the reader but did not enter
the manual-yield path. The old voice target pulled the reader back from scroll
position 913 to 732 after the user had moved it from 721. A successfully handled
`ACTION_SCROLL` now uses the existing four-second manual yield. Its pending word
can resume afterward; an unhandled event does not create a synthetic gesture.

## A retained card cannot change a newer query's PDF selection

The results list deliberately keeps its previous visual snapshot while loading
a new query. Its old Hadith checkbox callbacks lacked source ownership checks.
A real native tap on retained Bukhari 1 while Bukhari 556 was queued could put
the old record into the new query's PDF selection.

Both checkbox paths now require the current rendered query, scope, visible field
and generation to own the selection. Rejected checked and unchecked events
restore the view from the authoritative selection set. The equality guard makes
recursive callbacks converge without mutating the set. This also covers a
provisional voice correction A to B to A that returns to the same retained view
without rerendering. Same-query pagination remains usable.

The actual Activity regression holds both real search executors, taps the old
card, releases the work, and verifies the new result selection. It also checks
normal selection/deselection, a delayed same-record callback from an old
generation, and the provisional voice correction. The original test failed at
source contamination; the final focused method passed in 10.963 seconds.

## The desktop preview respects explicit selection during IME composition

The real API35 preview reproduced `old stable draft` becoming `old stable new`
after select-all and replacement. An old composing span took precedence over the
visible selection. The preview adapter now finishes composition before explicit
selection/navigation/host-paste commands. Normal IME revisions, partial/final
commitment and cancellation retain their existing path.

The expanded keyboard test failed before the fix and passed in 9.009 seconds,
including the prior Hindi/Arabic, surrogate-pair, modifier, clipboard and paced
input coverage. This adapter is a development-preview component. Its native
regression does not substitute for checking the browser/noVNC transport live.
The behavior follows the official
[InputConnection contract](https://developer.android.com/reference/android/view/inputmethod/InputConnection).

## Validation scope

The complete source gate passed 3,418 core assertions, 26/26 retrieval fixtures,
20 absent-query cases, all 64 literal Quran pair co-occurrences, 6,122 consecutive
source transitions, 6,236 coordinates, 77,881 word ranges and 31,180 translation
identities. API35 resource/manifest linking and Java compilation passed. One host
retrieval run reported p95 181.1 ms; this is not a handset latency guarantee.

Actual-store checks retain exhaustive pair-page parity and the restricted-spool
regression from PR #213. The production Quran/federated harness passed 53
assertions, including long-context negative preservation and positive controls.
The focused reader suite passed 96 assertions; its native body/wheel pair passed
in 12.81 seconds. Hint checks passed 32 assertions.

The final combined API35 native run passed **37 methods in 91.4 seconds**:
15 controller recovery, 11 Activity dispatch, 4 lifecycle, 6 reader-follow and
1 expanded keyboard method. The compiled immutable generation was
`1796991113672291735-c552af92`. All 63 app/core Java inputs and all 10 preview
Java templates were compared byte-for-byte with the final working sources;
there were no differences. The durable check registrations supplied the classes.

These are source, native UI and callback tests. They do not measure recognition
accuracy for real whispers, traffic, fan noise or a specific physical phone.
The application does not discard recognized text based on a low RMS display
level. Acoustic decoding remains the responsibility of the selected installed
speech provider. No source corpus text or authenticity metadata was altered.
