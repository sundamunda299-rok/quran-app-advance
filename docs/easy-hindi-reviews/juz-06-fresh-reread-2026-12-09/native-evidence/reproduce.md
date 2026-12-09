# Para 6 local native verification: reproduction record

The local verification executed **20 distinct methods**: 17 focused methods and three final traversal/parity/inline methods. Both phases passed with **zero failures, errors, or skipped tests**. The complete retained suite has 307 methods; it was not executed in full locally. This run used Robolectric native Android graphics, not a physical device or an installed APK.

## Recorded environment

| Item | Value |
|---|---|
| Checkout | `/tmp/quran-para6-audit` |
| Review baseline | `5d376b0c7badfb3937517aa85a1144480b0c1f09` |
| Prepared harness / Maven working directory | `/tmp/para6-native` |
| Maven executable | `/tmp/para6-native-deps/apache-maven-3.9.9/bin/mvn` |
| Maven version | 3.9.9 |
| Isolated Maven cache | `/tmp/para6-m2` |
| Maven settings | `/tmp/para6-native-deps/maven-settings.xml`, mode 0600 |
| SDK directory | `/tmp/para6-native-sdk` |
| Java observed in Surefire XML | Debian OpenJDK 21.0.13.1, `/usr/lib/jvm/java-21-openjdk-amd64` |
| Platform observed in Surefire XML | Linux amd64 |
| Java compilation target | 17, from the unchanged harness POM |
| Test JVM heap argument | `-Xmx1536m` |
| Robolectric | 4.16.1 |
| Graphics / Android API | `GraphicsMode.Mode.NATIVE`, SDK 35 |
| Reviewed widths | 360 px and 510 px |
| Final `ReaderHitTest.java` SHA-256 | `64938f15eee72aca900168c7d0b4fdcc93a94e42b066b822778af8f840a4b953` |

The Maven commands below are the exact argument sequences used, with only display line wrapping. The shell inherited the existing execution environment; no task-specific `JAVA_HOME`, `MAVEN_OPTS`, or `JAVA_TOOL_OPTIONS` assignment was added to these test invocations. Maven received the recorded settings file via `-s`. Its proxy was generated from the live `HTTPS_PROXY` environment variable; endpoint and credential values are not included in this record.

## Harness and dependency setup

Executed from `/tmp/quran-para6-audit` against an initially empty/absent harness directory:

```bash
python3 docs/easy-hindi-reviews/native-reader/prepare.py --repo /tmp/quran-para6-audit --workdir /tmp/para6-native
```

The unchanged preparation script copied current production Java, the harness test and POM, and verified these downloaded AndroidX AARs before extracting their `classes.jar` files:

| Archive | SHA-256 |
|---|---|
| `androidx.test:monitor:1.8.0` | `56cb7496a06d9f2dca7d3ff76c50a8a30bd18e00a24a3b267d5a31437b278e67` |
| `androidx.test.espresso:espresso-idling-resource:3.7.0` | `5ff62326b49c308c1d060466ae3cf4aa0e3deaf9295f077a6886048dda3e9b14` |

Maven was installed under `/tmp/para6-native-deps` from `https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.tar.gz`. The archive was checked against the accompanying `.sha512` file. Its SHA-512 is:

```text
a555254d6b53d267965a3404ecb14e53c3827c09c3b94b5678835887ab404556bfaf78dcfe03ba76fa2508649dca8531c74bca4d5846513522404d48e8c4ac8b
```

The instrumented SDK jar was placed at `/tmp/para6-native-sdk/android-all-instrumented-15-robolectric-13954326-i7.jar`, from the Maven Central artifact `org.robolectric:android-all-instrumented:15-robolectric-13954326-i7`. Its verified SHA-512 is:

```text
5fc64ffccf4788154162686b3966ddd63abea8326542c465e2a7f0129fc92770d0e1e8ddcfabd7f1500e491ec02e3b4104b9e51b61fccd9cf08006c9dc02987c
```

The exact original Maven/SDK archive download shell invocations are not retained in the available execution log; their artifact identities and verified checksums are recorded above. The harness preparation and test command arguments are retained exactly.

The following proxy refresh code was executed before successful native test execution. It creates settings from the current environment without printing its values:

```bash
python3 - <<'PY'
from pathlib import Path
import os, urllib.parse, html
u=urllib.parse.urlsplit(os.environ['HTTPS_PROXY'])
x=lambda v:html.escape(str(v),quote=True)
s='<settings><proxies><proxy><id>task-proxy</id><active>true</active><protocol>http</protocol><host>'+x(u.hostname)+'</host><port>'+x(u.port or 80)+'</port>'
if u.username:s+='<username>'+x(urllib.parse.unquote(u.username))+'</username>'
if u.password:s+='<password>'+x(urllib.parse.unquote(u.password))+'</password>'
s+='</proxy></proxies></settings>'
p=Path('/tmp/para6-native-deps/maven-settings.xml');p.write_text(s);p.chmod(0o600)
print('Maven proxy settings refreshed from current process environment.')
PY
```

Dependency/compilation warm-up was executed from `/tmp/para6-native`. This command explicitly skipped tests and is not counted among the 20 passing methods:

```bash
/tmp/para6-native-deps/apache-maven-3.9.9/bin/mvn -B -ntp \
  -s /tmp/para6-native-deps/maven-settings.xml \
  -Dmaven.repo.local=/tmp/para6-m2 -U -DskipTests test \
  > /tmp/para6-native-dependencies-proxy.log 2>&1
```

After the reviewed harness edits, its current test file was copied into the prepared harness. The production source copies remained unchanged and were subsequently authenticated by `run_all.input_hashes`:

```bash
cp docs/easy-hindi-reviews/native-reader/ReaderHitTest.java /tmp/para6-native/src/test/java/com/aaris/quran/ReaderHitTest.java
```

The working directory for that copy was `/tmp/quran-para6-audit`. A fresh reproduction can prepare directly from the final checkout instead of needing this subsequent copy.

## Phase 1: exact 17-method focused invocation

Working directory: `/tmp/para6-native`.

```bash
/tmp/para6-native-deps/apache-maven-3.9.9/bin/mvn -B -ntp \
  -s /tmp/para6-native-deps/maven-settings.xml \
  -Dmaven.repo.local=/tmp/para6-m2 \
  -Daaris.repo=/tmp/quran-para6-audit \
  -Drobolectric.dependency.dir=/tmp/para6-native-sdk \
  '-Dtest=ReaderHitTest#juzSixFreshRereadLiteralTargetsAtBothWidths+juzSixFreshRereadReverseTargetsAtBothWidthsAndLayouts+juzSixFreshRereadWordCardsAtBothWidths+reviewedJuzSixLiteralTargetsKeepCompleteContext+juzSixReviewedBaseMeaningsAndNotesStayVisible+juzSixCompleteReviewLiteralTargetsAtBothWidths+juzSixCompleteReviewReverseTargetsAtBothWidthsAndLayouts+juzSixCompleteReviewWordMeaningsAtBothWidths+juzSixCompleteReviewBaseMeaningsAtBothWidths+juzSixAndSevenFinalLiteralTargetsAtBothWidths+juzSixAndSevenIndependentReverseTargetsAtBothWidthsAndLayouts+juzSixAndSevenFinalWordMeaningsAtBothWidths+juzFiveToTenRereadLiteralTargetsAtBothWidths+juzFiveToTenRereadIndependentReverseTargetsAtBothWidths+juzFiveToTenRereadWordMeaningsAtBothWidths+juzFiveToTenRereadSuppliedWordsRemainNeutral+juzSixShortHindiWordTapAndHoldKeepExactTargets' \
  -DargLine=-Xmx1536m test \
  > /tmp/para6-native-focused.log 2>&1
```

Result: **17 tests, 0 failures, 0 errors, 0 skipped**. Surefire test time: 25.16 seconds. The report was preserved before the next invocation overwrote Maven's standard report location:

```bash
cp /tmp/para6-native/target/surefire-reports/TEST-com.aaris.quran.ReaderHitTest.xml /tmp/para6-native-focused-results.xml
```

## Final phase: exact traversal/parity/global-inline invocation

Working directory: `/tmp/para6-native`.

```bash
/tmp/para6-native-deps/apache-maven-3.9.9/bin/mvn -B -ntp \
  -s /tmp/para6-native-deps/maven-settings.xml \
  -Dmaven.repo.local=/tmp/para6-m2 \
  -Daaris.repo=/tmp/quran-para6-audit \
  -Drobolectric.dependency.dir=/tmp/para6-native-sdk \
  '-Dtest=ReaderHitTest#juzSixFreshRereadRuntimeCardParity+productionTapsForEveryJuzSixWord+reviewedLiteralPhraseOraclesRetainEveryMeaningWord' \
  -DargLine=-Xmx1536m test \
  > /tmp/para6-native-final-traversal.log 2>&1
```

Result: **3 tests, 0 failures, 0 errors, 0 skipped**. Surefire test time: 29.31 seconds. The final XML was preserved as `/tmp/para6-native-final-traversal-results.xml` using `shutil.copy2` in the evidence-collection script.

Immediately before this final phase, the current `docs/easy-hindi-reviews/native-reader/run_all.py` module's `input_hashes(Path('/tmp/quran-para6-audit'), Path('/tmp/para6-native'))` result was saved to `/tmp/para6-native-final-inputs.json`. Calling the same function after execution produced an exactly equal mapping of **489 files**. This snapshot was taken after the focused phase and before the final phase; the before/after immutability claim applies specifically to the final phase.

## Additional executed checks and evidence

Working directory for both Python test commands: `/tmp/quran-para6-audit`.

```bash
python3 -m unittest discover -s docs/easy-hindi-reviews/native-reader -p 'test_*.py'
python3 -m unittest discover -s docs/easy-hindi-reviews/juz-26-main-integration-2026-12-09 -p 'test_parallel_reader.py'
```

Results: **21 runner unit tests and 32 parallel-runner unit tests passed**.

The structured local result is `/tmp/para6-native-final-summary.json`. It records the actual method names from both Surefire XML reports, log/XML SHA-256 values, the final input snapshot digest, and the verified traversal and fixture counts. It explicitly identifies the 20-method local scope and does not claim a full 307-method local run.
