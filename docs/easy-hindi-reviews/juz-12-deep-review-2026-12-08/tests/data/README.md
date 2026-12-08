# Python and content verification evidence

## Latest complete final run

`post-native-reconciliation/` is the latest complete final execution. All **18 assigned non-build commands passed**, with no omitted commands and no observed test skips. This includes **186 Python unittest cases**, plus the separate Para 2 gate’s **11 checks**, which reject nine corruptions.

The run began after the final native-harness selector reconciliation and updated publication/retained-identity/scope receipts. Its initial input manifest explicitly includes gitignored generated SQLite databases and manifests, along with the current scripts, review fixtures, native harness, Gradle wrapper and relevant source inputs. The full input map and eight tool/dependency files are identical before and after execution. Exact counts and hashes are in `summary.json`.

Every command has its exact argv, start/end time, elapsed time, exit status and complete hashed log in the compressed results. The all-content validator covers 6,229 teaching ayahs with zero missing rows; the content/app check covers 6,236 Quran coordinates and 77,881 word ranges and uses the actual API 35 jar and aapt2. The standalone Hadith validation covers 65,751 Arabic records. Production HadithStore runtime checks pass search, references, reader navigation, pagination and cancellation.

## Previous executions retained

- `final-pass/` preserves the earlier complete 18-command pass before the final native selector changes.
- `asset-binding/` preserves its two passing supplemental checks with explicit hashes for ignored generated assets. No supplemental repetition is needed for the latest run because its initial map already includes those files.
- The files directly in this directory preserve the initial interrupted attempt. Its 91-test Hindi validation run caught one stale 12:23 note-wording assertion. The root reviewer reconciled that expectation, preserved exact master/emphasis mappings and added alternate-interpretation/pronoun-base assertions before restarting the full suite.

The earlier local full native UI run is **not** represented as passed: root reported 157 executed, 156 passes, one stale-selector failure and four unrun methods. Native focused reruns and the required complete 161-method GitHub CI on the exact published head are owned and recorded separately by root. This Python suite runs the 21 native-runner unit controls, not that full UI suite.

Build-content and Hadith regeneration are excluded here because those shared assets were already built and Gradle staging is independently owned. Temporary fixtures created by the requested tests are isolated. Linux network namespaces are unavailable (`unshare --net` returned Operation not permitted); local supplied dependencies are used without claiming namespace isolation.
