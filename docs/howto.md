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
