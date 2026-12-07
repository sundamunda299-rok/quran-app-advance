# Independent native expectations

The additional reviewer authored these expectations after the manual reading
and corrected-row rereading recorded in `independent-review.md`. Arabic word
positions and Hindi fragments were written explicitly from those decisions.
No production parser or script generated the expected owners or meanings.

| Fixture | Cases | What the expectation specifies |
| --- | ---: | --- |
| `literal-cases.json` | 145 | Complete meaningful Hindi character sets selected by an Arabic word, including shared pronouns/case markers and excluding neighboring words. |
| `reverse-cases.json` | 218 | Independent Arabic word positions for Hindi fragments, exercised by fresh taps and holds in both layouts at 360 and 510 px. |
| `note-cases.json` | 45 | Exact literal base and contextual card wording plus a required explanation excerpt. |
| `neutral-cases.json` | 12 | Eleven supplied conjunctions and 4:171's supplied यही must leave callbacks, selection, highlight and pin state unchanged. |

The reverse expectations cover the primary changes from all three correction
rounds, the split phrase groups, and the adjacent retained meanings. They also
retain positive controls for a real result lam (6:77), the emphatic तो (9:50),
and sudden-response इज़ा (9:58). Shared-owner cases are checked through exact
forward selections, because a correct Hindi primary alone cannot demonstrate
that an explicit Arabic suffix has its Hindi fragment.

The first focused execution exposed fixture authoring issues: the short
fragments न and उन occurred twice inside two overly broad anchors, and one
Arabic note excerpt accidentally contained a Devanagari letter. The anchors
and excerpt were corrected manually. These were fixture defects, not reader
mapping failures. The four new methods subsequently passed. Native tests are
engineering validation, not an additional semantic-reading pass or a physical
device test.

## Retained fixture adjustments

Older expected values must follow the newly reviewed mapping while historical
reading receipts retain their actual original content. The independent reviewer
made the following narrow expected-value changes:

- Para 5 literal fixtures: 4:24/31 include the explicit suffix's relative
  fragment; 4:127's noun excludes के बारे में. Its two corresponding card
  expectations now show the corrected context.
- Para 6/7 literal and reverse fixtures: 6:67 and 6:108 attach के लिए to the
  preceding li-bearing word; 6:71 attaches के आगे to لِرَبِّ; 6:74 attaches
  से to لِأَبِيهِ. Adjacent nouns/verbs retain only their own fragments.
- Para 6/7 card expectations: 5:89's relative excludes पास; 6:67/74/108 omit
  the preceding preposition from the noun card; 6:104's contextual card omits
  the repeated देखेगा belonging to the previous verb.

The lead separately maintains the older para 8–10 fixtures. No old raw reading
receipt or frozen coverage file was rewritten to claim it had read the new
mapping.

## Historical identity continuity

`retained-evidence-overlay.json` records the exact current bytes of the nine
source/export/runtime files for Surahs 4–6, and the exact prior objects for
their 81 changed ayahs. Its baseline is
`7dc155ee3f7242a249a6b25819f141a18d776b7a`. The existing para 6/7 verifier pins
the overlay and current change journal, verifies every current file hash,
reconstructs the historical canonical files, and then performs all original
receipt, row, scope, serialization and defect-closure checks.

This preserves the old receipts and `final-two-read-coverage.json` byte for
byte. It gives no old reading credit to changed current rows. The new manual
ledgers supply that separate reading record. Three negative controls changed
only mocked reads of the overlay, a current runtime asset, and the change
journal; each was rejected by its exact hash gate. No repository bytes were
changed by those controls.
