# Native app live preview

From the repository root:

```sh
python3 tools/live_preview.py --watch
```

Or run **Tasks: Run Task → Native app: live preview** in VS Code. Open the printed
noVNC URL through the Codespaces Ports panel and keep port **6080 private**.
The URL enables noVNC's documented automatic reconnect after 1.5 seconds when a
background browser tab loses its connection.
The runner reuses an existing display/viewer; otherwise it starts its own Xvfb,
x11vnc and websockify processes. Ctrl+C stops only children owned by this invocation.
It never searches for and kills processes by name or takes over an occupied port.
New desktops default to **520 × 1000** so the native phone fits beside the editor;
`--geometry 600x1000` changes that only when this invocation creates a display.

Prerequisites on Ubuntu (install explicitly once):

```sh
sudo apt-get install openjdk-21-jdk maven xvfb x11vnc novnc websockify openbox
```

JDK **21 with GUI libraries** is required for the observed Robolectric 4.18
interactive screenshot path; its `List.getFirst()` call fails on JDK 17 even
though a simple native Canvas smoke test can pass there. Java sources still
compile with `--release 17`. Use `--java-home` if the JDK is installed elsewhere.
The runner prints missing prerequisites and never silently installs system
packages or the Android SDK. Its pinned standalone AAPT2 comes from Google Maven;
the Apache/dependency NOTICE is preserved. Framework and test dependencies come
from official Maven repositories and stay outside production app dependencies.

The preview runs the actual current `QuranApp`, `MainActivity`, app/core Java,
compiled Android resources and packaged assets under API 35 native graphics.
It is an interactive host simulator, not an installed APK, emulator or phone.
Microphone/provider, background-service, GPU and real-device behavior need their
own validation. No substitute web UI is generated.

Edits settle for 600 ms before compilation. Every build gets a separate source
and class directory under ignored `build/live-preview`; deleting a source cannot
leave an old class in a new generation. The running preview is untouched while
compilation runs. A failed or superseded build leaves it open; the latest
successful build restarts the app. Transient navigation/listening state resets:
this is a native process restart, not hot reload. Runtime startup errors are
printed with the generation log, and the watcher remains available for the next
fix.

Java-only edits reuse the immutable compiled resource package and generated R
source. Resource, manifest, configuration or packaged-asset changes invalidate
that cache; hundreds of MiB of assets are not copied/repacked on every Java save.
File polling uses path/size/nanosecond-mtime metadata. Touch a file or delete
`build/live-preview/cache/resources` if an external tool deliberately preserves
all those attributes while replacing content. Do that while the preview is stopped.
Generated scripture assets are built from the local source vault only if missing.
Content-authoring changes in the vault still require the normal content builder.

Dependencies use Maven's normal shared repository. Optional `--maven-settings`
and `--maven-repo` support an existing development proxy/cache without embedding
credentials. `--no-watch` runs one prepared generation. The complete log and
exact copied Java hashes are retained in the current generation directory.

Focused watcher check (no display or Maven required):

```sh
python3 tools/test_live_preview.py
```

This check launches real child processes and verifies compilation failure,
superseded edits, recovery, debounce, cache invalidation and ownership-limited cleanup.

Native layout regressions (run with the watcher stopped; no display required):

```sh
python3 tools/live_preview.py --check-layout
```

Two actual-app tests exercise cold opening, search/reader navigation, navigation
visibility, and the microphone/status dock at 200% text size in a 320 dp RTL
viewport. They use native Canvas rendering with frame advancement and write PNG
snapshots into the printed generation directory. They do not simulate a speech
provider or validate microphone hardware.

Primary documentation: [Robolectric Simulator](https://robolectric.org/simulator/),
[standalone AAPT2](https://developer.android.com/tools/aapt2),
[Codespaces port forwarding](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace),
[noVNC reconnect options](https://github.com/novnc/noVNC/blob/master/docs/EMBEDDING.md).
