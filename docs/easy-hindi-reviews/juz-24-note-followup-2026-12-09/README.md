# Para 24: final card and note corrections after review reconciliation

Date: **9 December 2026**. Easy Hindi edition: **1.3.75**.

Accepted main: `dd3e027c6f2488f11214347a2594b03641857771`.
Accepted tree: `7d9c8d198397c38a11407c8f7c5bcf070a224b6f`.

This follow-up preserves the complete Para 24 review already merged in [PR 181](https://github.com/sundamunda299-rok/quran-app-advance/pull/181), including the accepted Para 20 and Para 29 work. It makes **four small source-record corrections**: three standalone word cards and one summary with its matching clause note. Full Hindi paragraphs, Arabic, clause boundaries and both directions of word ownership remain unchanged.

## Complete reading and reconciliation

The requested range is **39:32–75, 40:1–85 and 41:1–46**: **175 ayahs**, **2,520 Arabic body words**, and **8 opening Bismillah words**, using the application's canonical tokenization.

Our earlier work completed two independent readings of the entire range, followed by returned readings of corrected source records and generated cards. Those six reading ledgers remain available at the immutable [earlier review commit](https://github.com/sundamunda299-rok/quran-app-advance/tree/2b9f28fb3f54657b1737900719480ce4eb2c2010/docs/easy-hindi-reviews/juz-24-fresh-reread-2026-12-09).

During final verification, the independently authored PR 181 was merged. Its review had already compared all 68 source records changed in our earlier PR 179 and imported nine concrete omissions, including the 40:25 preposition split and the 41:37 shared conjunction. Its other accepted wording and contextual sharing decisions required a new comparison rather than replacing them wholesale.

We therefore read every differing final source record against the earlier reviewed version: **23 in Surah 39, 47 in Surah 40 and 32 in Surah 41**, for **102 records**. The remaining 73 records in the para were equal. Each differing record was checked with its Arabic, both complete Hindi paragraphs, every differing effective card and note, and its complete primary/shared ownership arrays. The three reconciliation reports record per-ayah conclusions:

- [Surah 39: all 23 differences](reconciliation-039.md)
- [Surah 40: all 47 differences](reconciliation-040.md)
- [Surah 41: all 32 differences](reconciliation-041.md)

Valid alternate Hindi formulations and the accepted contextual subject-sharing convention were retained. The four corrections below address one definite contextual speaker error and the user's additional request for complete standalone glosses and ordinary, clear Hindi. Each complete affected record was read again after editing.

## Four corrections

| Reference | Correction | Why it is needed |
| --- | --- | --- |
| **39:42, word 5 — مَوْتِهَا** | Base **उनकी मौत**; contextual fragment remains **मौत के**. | The isolated card now includes the attached possessive pronoun. Its note explains the reference to the souls already mentioned. |
| **39:48** | Summary and matching clause note now say: **उनकी कमाई की बुराइयाँ सामने होंगी और जिस सज़ा का वे मज़ाक उड़ाते थे, वही उन्हें घेर लेगी।** | Replaces the awkward phrase **मज़ाक उड़ाया हुआ अज़ाब** with ordinary Hindi. The full ayah and selections are unchanged. |
| **41:21, word 6 — قَالُوا** | Keeps base **उन्होंने कहा** and context **वे कहेंगी**; explicitly identifies the answering skins. | The generic generated note incorrectly described the speakers as several people. Here the skins answer the people questioning them. |
| **41:42, word 9 — خَلْفِهِ** | Base **उसके पीछे**; contextual fragment remains **पीछे**. | The isolated card now includes the attached pronoun referring to the book mentioned in 41:41. |

The complete source rationale and exact three card fields are in [corrections.md](corrections.md). The gate binds each permitted source successor and rejects changes to other fields or rows. The final source comparison against the original reading baseline `23dc4622` contains **93 changed ayah records** and **16 changed full Hindi paragraphs**. These counts describe records containing any correction; they do not mean that 93 full translations were wrong.

## Primary-source checks

- [Ibn Kathir on 41:21](https://quran.ksu.edu.sa/tafseer/katheer/sura41-aya21.html) explains that the organs answer when the people blame their organs and skins for testifying. This supports the contextual speaker correction.
- [Corpus morphology, 41:21:6](https://corpus.quran.com/wordmorphology.jsp?location=(41:21:6)) identifies a perfect plural verb and its attached subject pronoun. The Hindi scene is future, with feminine agreement for **खालें**.
- [Corpus morphology, 39:42:5](https://corpus.quran.com/wordmorphology.jsp?location=(39:42:5)) identifies the noun and attached possessive pronoun represented by **उनकी मौत**.
- [Corpus morphology, 41:42:9](https://corpus.quran.com/wordmorphology.jsp?location=(41:42:9)) identifies the noun and attached possessive pronoun represented by **उसके पीछे**.

## Verification and preservation

The new native regression opens the actual word details through Arabic taps, checks the selected Arabic identity and underline, checks the displayed base and contextual meanings, and requires the correct note. At 41:21 it additionally rejects the exact stale sentence **यह कई लोगों की कही बात बताता है।** This runs at **360 px and 510 px**, from both collapsed and expanded starting states.

All **10 focused native methods passed**, with zero failures, errors or skips. They include the nine accepted Para 24 methods and the new three-card regression. The full traversal checked **175 ayahs, 2,520 Arabic body targets, 8 opening targets and 5,335 Hindi targets at each width**. These are the current accepted-main counts; the superseded earlier PR used a different Hindi count.

All **233 accepted native method bodies** and the existing helpers remain intact. One new method raises the complete suite to **234 methods**. All **110 existing Python cases** and their file remain unchanged. No historical fixture successor was necessary for this follow-up, and no historical fixture file was changed.

The accepted main's original full [233-method CI run](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48213846202) passed with exact coverage and unchanged inputs. Its tested head `603464b7` has the same tree as merged main `dd3e027c`. The new follow-up must separately pass the complete 234-method reader suite and the offline/Android jobs before merge; the earlier run is not substituted for that result.

The follow-up gate checks live compilation and retained semantic expectations, exact source scope and all preserved accepted files. Immutable earlier publication gates retain their own authenticated snapshots. The complete accepted Para 24/Para 20 integration gate and its controls replay on exact `dd3e027c`; its existing historical chain is preserved.

See [verification.md](verification.md) for commands, execution receipts and the final CI requirement. This records AI semantic reading and native runtime verification, without claiming a physical-device test or a human scholarly sign-off.
