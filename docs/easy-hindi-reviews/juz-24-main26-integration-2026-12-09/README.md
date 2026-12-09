# Para 24: final corrections on accepted Para 26 main

Date: **9 December 2026**. Combined Easy Hindi edition: **1.3.77**.

This integration retains the completed Para 24 corrections while preserving the newer accepted Para 26 publication. The requested semantic work remains confined to Para 24; the incoming Para 26 content, fixture migrations, runtime and parallel reader workflow are preserved as accepted repository work.

| Publication | Commit | Tree |
| --- | --- | --- |
| Accepted Para 26 main, PR 175 | `ff57365da24d0e55777268a089fd5726fb685173` | `940cca31adc4d0746741e3b5038dd8afad8dbdd2` |
| Published Para 24 / Para 21 integration | `32f3ff446cf5f4c4e7118303d308146e11a93a7f` | `126099b6acd6bacae270bf1c3f4d17359b02e800` |

## Completed Para 24 reading

The review covers **39:32–75, 40:1–85 and 41:1–46**: **175 ayahs**, **2,520 Arabic body words** and **8 opening Bismillah words** under the application's canonical tokenization. Every Arabic word, complete Hindi paragraph, summary, clause, word card, note, primary owner and shared owner was read. The complete independent readings, returned readings of corrections and the comparison of all 102 differing records after PR 181 are documented in the [published follow-up report](../juz-24-note-followup-2026-12-09/README.md).

Across the original reading baseline `23dc4622397386c1f2b3b559bd116190f7648ad6` and the final Para 24 content, **93 ayah records contain changes**, including **16 complete Hindi paragraphs**. The record count includes notes, word cards and selection ownership; it is not a count of wholly incorrect translations.

All nine Para 24 source/runtime/export files for Surahs 039/040/041 are byte-identical between accepted main 4174 and incoming ff57365. Each of the four final corrections still matches its sealed predecessor. The existing corrected successors are therefore retained exactly, with no new linguistic changes during this integration.

## Four final corrections

| Reference | Final result |
| --- | --- |
| **39:42, word 5 — مَوْتِهَا** | Standalone base **उनकी मौत**, with the attached possessive explained; context **मौत के** retained. |
| **39:48** | Summary and matching clause note: **उनकी कमाई की बुराइयाँ सामने होंगी और जिस सज़ा का वे मज़ाक उड़ाते थे, वही उन्हें घेर लेगी।** |
| **41:21, word 6 — قَالُوا** | The note correctly identifies the answering **खालें**; base **उन्होंने कहा** and context **वे कहेंगी** retained. |
| **41:42, word 9 — خَلْفِهِ** | Standalone base **उसके पीछे**, referring to the previously mentioned book; context **पीछे** retained. |

Relative to accepted ff57365 main, this remains **four source-record changes, zero full-paragraph changes and zero ownership changes**. The [exact correction ledger and primary sources](../juz-24-note-followup-2026-12-09/corrections.md) are preserved unchanged.

## Preservation of accepted work

All production Java files are identical between accepted ff57365 and published 32f. The accepted native file contributes **243 method bodies and its complete helpers**; the unchanged published Para 24 three-card method gives **244 total methods**. The accepted Python validation file, including **111 cases**, is retained.

The incoming 85 mixed Para 25/26 fixture transitions are preserved exactly: 46 literal, 11 reverse and 28 note successors. Every changed reference is in Para 26, and every outside-scope row remains unchanged. The accepted predecessor/overlay mechanism and the parallel reader runner are retained.

Para 25 shares Surah 041 with Para 24. The new live wrapper protects the accepted Para 25 rows and its original transition/oracle checks while allowing only the exact published Para 24 successors in the other part of the file. All complete successor files and accepted source scopes remain authenticated.

The builder retains the accepted Para 26 audit/history, both earlier Para 24 metadata records and its executable behavior. Only the combined edition and a narrow integration record are added. The earlier note-follow-up and fixed Para 21 integration evidence directories remain unchanged.

## Verification and historical coverage

The 1.3.77 content build, structural validation, **111 Python tests** and **163 core checks** passed locally. Complete attributed translation identity remains intact for all **31,180 texts and footnotes**.

The current integration gate passed, preserving **2,859 accepted main files**, all **76 earlier Para 24 evidence files**, and the six exact source/export/runtime successor files. The bounded publication replay also passed: all five publication snapshots and the current checkout were authenticated before and after execution. The frozen accepted-main suite passed **61 controls**, the inherited Para 21 suite passed **16**, and the accepted Para 24 suite passed **57**. The saved command, complete output and parsed result are under `tests/`.

The earlier focused **12-method** execution remains evidence for its own publication. Static inspection confirmed that its Para 24 runtime, ten Para 24 method bodies, fixtures, canonical Arabic and fonts are unchanged. The accepted Para 26 helper branches do not change the Para 24 paths; the final **244-method CI** will execute the complete new union. No new local native execution is claimed.

The accepted workflow's **historical(main)** and **historical(para26)** matrix legs are retained. Historical(main) executes the exact unchanged 4174 offline workflow, including its complete dd3e plus seven-snapshot chain. The exact published 32f gate also runs its existing parent-publications-only replay on 4174, f35 and dd3e. That route supplies its parent gates, controls and authentication; its omitted nested command is already executed by historical(main). There is **no separate full-ten-snapshot 32f invocation**, and no historical command is silently omitted. The pinned parent workflows retain any internal overlapping checks of their own.

The accepted Para 26 [CI run](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48223447095) passed all four jobs and **243 native methods**, with zero failures, errors or skips, exact coverage and unchanged inputs. Its tested head `431cfaae` has the same tree as merged ff57365. The previous Para 24 [run 48224234354](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/48224234354) also passed both jobs and **240/240 native methods**, with zero failures, errors or skips, exact coverage and unchanged inputs. That result concerns the published 32f tree; final 1.3.77 must pass its own complete workflow before merge.

See [verification.md](verification.md) for the actual local results, preserved prior native evidence and final CI requirement. Publication is tracked in [PR 185](https://github.com/sundamunda299-rok/quran-app-advance/pull/185).
