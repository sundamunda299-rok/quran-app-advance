# Para 24: final integration with accepted Para 21

Date: **9 December 2026**. Easy Hindi edition: **1.3.76**.

This publication carries the four final Para 24 card/note corrections onto the accepted Para 21 publication that reached `main` while the earlier follow-up was in CI. The requested Para 24 reading and corrections are complete; this integration preserves the newer accepted repository state and verifies the combined reader.

| Publication | Exact commit | Tree |
| --- | --- | --- |
| Accepted main, Para 21 PR 184 | `4174b8ac7fcd8f52b3c716dc8505deca5cfe57d2` | `34f6cc5e516c7e96f832776c758b46836592a483` |
| Published Para 24 follow-up, PR 185 | `f35f120f3577acc59d643630a4669921c804f99c` | `34e0099fe67b867b662dd3f15170ae1b2532db94` |

## Complete Para 24 scope

The review covers **39:32–75, 40:1–85 and 41:1–46**: **175 ayahs**, **2,520 Arabic body words**, and **8 opening Bismillah words** in the application's canonical tokenization. Arabic, complete Hindi paragraphs, summaries, clauses, standalone/contextual card meanings, notes, primary owners and shared owners were read. Two complete independent readings and the returned reading of changed records are linked in the [card/note follow-up report](../juz-24-note-followup-2026-12-09/README.md).

That report also records the complete reconciliation with the Para 24 review merged in PR 181: all **102 differing final records** were compared individually; the other 73 records were equal. Supported alternate Hindi wording and contextual sharing were retained. The final comparison with original reading baseline `23dc4622397386c1f2b3b559bd116190f7648ad6` remains **93 changed ayah records and 16 changed complete Hindi paragraphs**. This count includes card, note and ownership corrections, as well as paragraph edits.

Incoming Para 21 main was compared with the previous accepted main `dd3e027c`: all nine Para 24 source, runtime and export files for Surahs 039/040/041 were byte-identical. The four exact predecessors in the sealed change ledger also matched. No additional Para 24 semantic change or owner adjustment was needed during this integration.

## Four final corrections preserved exactly

| Reference | Final result |
| --- | --- |
| **39:42, word 5 — مَوْتِهَا** | Complete standalone base **उनकी मौत**, with the attached possessive explained; context **मौत के** is retained. |
| **39:48** | Summary and matching clause note: **उनकी कमाई की बुराइयाँ सामने होंगी और जिस सज़ा का वे मज़ाक उड़ाते थे, वही उन्हें घेर लेगी।** |
| **41:21, word 6 — قَالُوا** | The note identifies the answering **खालें**. Base **उन्होंने कहा** and contextual **वे कहेंगी** are retained. The obsolete note about several people speaking is removed. |
| **41:42, word 9 — خَلْفِهِ** | Complete standalone base **उसके पीछे**, with its reference to the previously mentioned book explained; context **पीछे** is retained. |

Relative to accepted main 4174, these remain **four source-record changes, zero full-paragraph changes and zero owner-mapping changes**. Exact before/after rows, primary-source checks and the three independent card expectations remain unchanged in the [published correction evidence](../juz-24-note-followup-2026-12-09/corrections.md).

## Accepted runtime and evidence preserved

The accepted `MainActivity.java` change enables an existing continuation connector specifically for **30:17–18**, alongside its previous Surahs 67–77 condition. Para 24's Surahs 39–41 do not enter that branch. This integration retains the accepted production Java and Python validation files exactly.

All **239 accepted native test bodies and their shared helpers** are retained, including the two inherited bodies legitimately updated by the Para 21 review. The unchanged three-card method from the Para 24 follow-up is added, giving **240 methods**. The existing Python suite remains **110 cases**, with its accepted Para 21 expectations.

The builder keeps the accepted Para 21 audit/status metadata and the complete earlier Para 24 follow-up metadata. Its executable behavior is unchanged; the edition becomes 1.3.76 and a narrow integration record is added. Accepted Para 21 data and the complete published Para 24 corrected source/runtime/export rows are preserved.

The new integration verifier checks the current combined content and preserves the full earlier publication contracts. The exact 4174 and f35 snapshots run their unchanged strict gates. The accepted historical chain, including dd3e and its seven earlier snapshots, is retained. Live Para 20 checks use the scoped wrapper already accepted with Para 21, because both paras share Surah 029; the unchanged Para 24 and retained Para 25/27/29 semantic expectations run against current data.

## Verification

The combined build, structural checks, **110 Python cases** and **163 core checks** passed locally. The focused native run also passed **12/12 methods**, with zero failures, errors or skips, exact coverage and unchanged inputs. It includes the ten Para 24 methods and the two accepted Para 21 reverse/connected-continuation methods. Para 24's complete traversal still covers **5,335 Hindi targets at each of 360 px and 510 px**, alongside all 2,528 Arabic targets including the openings. The native execution record and complete CI requirement are in [verification.md](verification.md).

The accepted Para 21 [239-method CI run](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48218981660) passed with zero failures, errors or skips, exact coverage and unchanged inputs. Its tested head `cd95e974` and merged main 4174 have the same tree. The earlier Para 24 [234-method run](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48219859660) also passed all 234 methods with zero failures, errors or skips, exact coverage and unchanged inputs; its synthetic merge `4e77cbbb` has the exact f35 tree. Both offline/Android jobs passed. The final combined publication must separately pass **all 240 native methods and the complete offline/Android workflow** before merge.

The final review and execution evidence are attached to [PR 185](https://github.com/sundamunda299-rok/quran-app-advance/pull/185). Earlier duplicate PR 179 remains closed as superseded by the accepted Para 24 review and this follow-up; its immutable reading records remain available.
