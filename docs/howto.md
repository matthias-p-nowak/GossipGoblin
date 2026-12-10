# Project how-to and troubleshooting notes

This file stores reusable solutions to obstacles encountered while working in this project and its local container.

**Required behaviour:** whenever an obstacle blocks or disrupts work, consult this file before troubleshooting. When a reusable solution is verified, record it here so future sessions can benefit.

These notes are practical guidance, not requirements or architectural authority. Check that an entry's context still matches before applying it.

## How to use this file

1. When an obstacle occurs, search this file for the error, symptom, command, tool, package, or subsystem.
2. Check the entry's prerequisites and environment details against the current environment.
3. Apply a matching solution and verify it.
4. If no entry matches, investigate using `docs/workflow.md`.
5. After resolving the obstacle, add or update an entry if the knowledge is reusable.
6. Do not record secrets or unverified claims.

## Troubleshooting entries

<!-- Add entries below. Keep each entry concise and specific. -->

### Fresh container — tools may need reinstalling

- **Symptom:** `java`, `javac`, `gradle`, `adb`, or `sdkmanager` not found; `/usr/lib/jvm` or `/opt/gradle/*` missing; `./gradlew` fails with `JAVA_HOME is not set and no 'java' command could be found in your PATH`.
- **Context:** the container can be replaced or rebuilt between sessions. Anything installed outside `/workspace` (JDK, Gradle distribution, Android SDK, adb) may be gone even though the repo and `tmp/` survive.
- **Cause:** the container filesystem is ephemeral; only the mounted workspace (`/workspace`, including `tmp/`) is persistent.
- **Solution:** before assuming a build tool is available, check `command -v java javac gradle adb`. If missing, reinstall per the existing entries below (`java-25-openjdk-devel`, Gradle 9.x, cmdline-tools + platform-35 + build-tools, `android-tools` for adb).
- **Verification:** `javac -version` and `gradle --version` both succeed.
- **Caveats:** `tmp/android-sdk/` lives in the workspace and may survive even when system packages do not — check it before re-downloading.

### Android build & ADB tooling in the container

- **Symptom:** sdkmanager prints `JAVA_HOME is not set and no 'java' command could be found in your PATH`; later Gradle fails with `Toolchain installation '<path>' does not provide the required capabilities: [JAVA_COMPILER]`; no `adb` on PATH.
- **Context:** Fedora 45 container, Java 25 runtime (JRE only, no javac), Gradle 9.9.3, no Android SDK. ADB comes from Fedora's `android-tools` package (here 37.0.0). SDK lives in `tmp/android-sdk/` (gitignored).
- **Cause:** `java-25-openjdk` is a runtime-only package (no `javac`), and `JAVA_HOME` was not exported — sdkmanager refuses to run without it.
- **Solution:**
  1. `sudo dnf install -y java-25-openjdk-devel` (provides javac); export `JAVA_HOME=/usr/lib/jvm/java-25-openjdk` before running sdkmanager/Gradle.
  2. Download Android cmdline-tools to `tmp/android-sdk/cmdline-tools/latest/` (e.g. `commandlinetools-linux-11076708_latest.zip`), then `sdkmanager --install "platforms;android-35" "build-tools;35.0.0" "platform-tools"`.
  3. `sudo dnf install -y android-tools` for adb.
  4. For the green monster tablet: run `adb -L tcp:5037 nodaemon server` in the foreground (do NOT include `127.0.0.1` in the `-L` argument), then use `adb -H 127.0.0.1 <command>` for client calls (IPv6 localhost hangs here).
- **Verification:** `javac -version`; Gradle `assembleDebug` succeeds and the APK builds; `adb version` prints; `adb -H 127.0.0.1 devices -l` shows the tablet after the debugging authorization prompt is accepted on the tablet (device appears as `device`).
- **Caveats:** sdkmanager needs `JAVA_HOME` set — it does not default to the runtime. The container's `android-tools` adb (37.0.0) is newer than the 29.0.6-debian tested in `tmp/green-monster.md`; the same procedure was verified with it. Tablet must prompt for authorization on its screen — adb cannot self-authorize. `tmp/android-sdk/` and adb server state are container- and session-specific.

### Gradle wrapper too old for Java 25 / invalid org.gradle.java.home

- **Symptom:** `./gradlew` fails with `Value '/opt/gradle/java' given for org.gradle.java.home Gradle property is invalid`, or after pointing it at the JDK: `BUG! exception ... Unsupported class file major version 69`.
- **Context:** container has only Java 25 (`/usr/lib/jvm/java-25-openjdk`); the project wrapper pinned Gradle 8.10, which cannot run on Java 25; `/opt/gradle/java` does not exist.
- **Cause:** Gradle 8.x does not support Java 25 as its runtime; the wrapper distribution and the `org.gradle.java.home` property were both stale.
- **Solution:**
  1. Use the locally installed Gradle 9.9.3: `/opt/gradle/gradle-9.9.3/bin/gradle assembleDebug` (do not use `./gradlew`).
  2. Set `org.gradle.java.home=/usr/lib/jvm/java-25-openjdk` in `gradle.properties` and export `JAVA_HOME` to the same path.
- **Verification:** `gradle assembleDebug` → BUILD SUCCESSFUL; APK produced at `app/build/outputs/apk/debug/app-debug.apk`.
- **Caveats:** session-specific — if `/opt/gradle/gradle-9.9.3` disappears, re-download a Gradle 9.x distribution instead.

### AAPT2 "resource drawable/...png not found" for an existing file

- **Symptom:** `AAPT: error: resource drawable/goblin_icon.png (aka com.example.hello:drawable/goblin_icon.png) not found` during `processDebugResources`, although the PNG exists and `aapt2 compile` succeeds on it.
- **Cause:** the manifest referenced the resource with the file extension (`android:icon="@drawable/goblin_icon.png"`). Resource references must use the resource name only.
- **Solution:** drop the extension: `android:icon="@drawable/goblin_icon"`.
- **Verification:** `gradle assembleDebug` succeeds; `aapt2 dump badging <apk>` shows `application-icon-*` entries and the expected `launchable-activity`.

### Model runner preload returns HTTP 401

- **Symptom:** `tools/try-models.py` reports `Preload failed: HTTP Error 401: Unauthorized`.
- **Cause:** direct preload HTTP requests omitted the credentials used by pi.
- **Solution:** the runner now reads the exact provider entry from
  `~/.pi/agent/auth.json` (singular `agent`), or `PI_CODING_AGENT_DIR/auth.json`.
  `LLAMA_SERVER_API_KEY` overrides stored credentials. See
  [tools design](../tools/docs/design.md) for resolution details.
- **Verification:** authenticated read-only `GET /models` returned HTTP 200 from
  both configured llama servers; all 11 runner tests passed. Keys were not logged.

### <Short description of the obstacle>

- **Symptom:** <observable behaviour or exact error>
- **Context:** <OS, tool and version, package, configuration, or relevant conditions>
- **Cause:** <confirmed cause; label hypotheses>
- **Solution:**
  1. <specific action or command>
  2. <specific action or command>
- **Verification:** <check that demonstrated the solution worked>
- **Caveats:** <when this solution does not apply, if relevant>
