# Verification of Para 24 on accepted Para 21 main

Accepted main: `4174b8ac7fcd8f52b3c716dc8505deca5cfe57d2`.
Published Para 24 follow-up: `f35f120f3577acc59d643630a4669921c804f99c`.
Combined Easy Hindi edition: **1.3.76**.

## Completed local source checks

| Check | Observed result |
| --- | --- |
| Complete content build | PASS; 6,236 ayahs and all five attributed translations. |
| Easy Hindi structural validation | PASS; all authored ayahs present and zero pending clauses. |
| Accepted Python validation suite | **110/110 passed**, 20.403 seconds. |
| Java 17 core checks | **163 passed**. |
| Translation source identity | All **31,180 texts and stored footnotes** match their archived coordinates. |
| Incoming Para 24 preservation | All nine source/runtime/export files match dd3e; the four sealed predecessors match exactly. |
| Native merge identities | All **239 accepted method bodies/helpers**, plus the unchanged Para 24 card method: **240 total**. |
| Accepted production and Python files | Exact 4174 bytes retained. |
| Current combined integration gate | PASS; 2,829 accepted main files and 36 published follow-up evidence files preserved. |
| Workflow syntax and routing | PASS; YAML and all 17 shell run steps. |

Build, structural, Python and core logs are under `tests/`. Semantic reading evidence remains in the earlier review reports; these automated checks validate its implementation.

The live gate verifies the exact four Para 24 source successors, unchanged ownership, all published Para 24 card expectations and retained Para 25/27/29 expectations. It also checks accepted Para 21 source/readings and 719 independent cases, plus the accepted scoped Para 20 checks. The sealed contract SHA-256 is `73bc04c1828387ceab533a0c1eed5cc0f92ea356317f7df687499bb18bbaa8a4`.

## Authenticated parent publication replay

The bounded local replay passed all ten commands against exact 4174, f35 and dd3e worktrees. It ran the unchanged accepted Para 21 gate and **16 existing controls**, the unchanged Para 24 note-follow-up gate, and the dd3e inherited gate with **57 existing controls**, including their rebuild/rechecks. Complete parent publications and the current combined inputs were authenticated before and after execution.

This bounded local command explicitly records `nestedHistoricalReplayPerformed: false`. The unchanged full nested historical chain already passed on both parent CI trees and will execute again in final combined CI using all ten exact snapshots. The bounded mode is absent from the CI workflow.

The exact command, parsed result and execution receipt are under `tests/`. The raw replay log SHA-256 is `836aa3e62d077443dc49b3f068446106e1e564dd3e01a0713a8e09267dbc6398`.

Independent engineering review found no blocking defect after reading the complete final gate, seals, both replay modes, the resolved workflow, builder/native preservation, exact source/runtime file unions and saved execution receipts. All ten snapshots remain mandatory in CI; the local bounded result is not presented as a completed full historical replay.

## Focused native execution

The ten published Para 24 methods and the accepted Para 21 independent reverse/connected-continuation methods ran once in four fresh JVM batches. They exercise the corrected cards and all Para 24 targets under the accepted runtime, plus the newly enabled adjacent-ayah route.

| Measure | Observed result |
| --- | ---: |
| Passed methods | **12/12** |
| Failures / errors / skipped | **0 / 0 / 0** |
| Wall time | 98.174 seconds |
| Test time | 82.818 seconds |
| Repository inputs unchanged | **389/389** |
| Host inputs unchanged | **6/6** |
| Exact method coverage | PASS |
| Reruns | None |

The complete Para 24 traversal includes 175 ayahs, 2,520 Arabic body targets, 8 opening targets and **5,335 Hindi targets at each width**. It exercises 360 px and 510 px layouts, collapsed/expanded Hindi, Arabic taps from another selection, and fresh Hindi long presses. The three-card regression checks the complete possessives and correct skin-speaker note through 12 visible-card checks.

The two accepted Para 21 methods cover the changed continuation path and shared native helper branches. The static preservation proof confirms all 239 accepted bodies/helpers and the unchanged follow-up method. All 36 earlier follow-up evidence files remain byte-identical.

Complete commands, before/after input hashes, batch receipts, Surefire reports, runner output and losslessly archived Maven logs are saved under `tests/native-focused/`. The aggregate result SHA-256 is `a8535c8da7b5d10d9e790ca33a3c31eca37a30d34a4829f21c3840f6858a60d5`.

## Final CI requirement

The final combined publication must pass the complete **240-method API 35 native reader suite**, with zero failures, errors or skipped methods, exact method coverage and unchanged inputs. It must also pass the offline build and publication gates, retained historical replay, Android debug/release builds, lint and release bundle.

The earlier accepted 239-method run and the earlier Para 24 234-method run are evidence for their own trees. They are not used as substitutes for execution of the combined 1.3.76 tree. PR 185 and its CI artifact identify the final tested head, complete method inventory and input hashes.
