# Decisions — Gossip Goblin

## D-001 — Audio encoding/container and metadata format

Decision: AAC (.m4a) audio via Android MediaCodec/MediaMuxer, with a JSON sidecar file (`<session-start-timestamp>.json`) mapping audio positions to wall-clock timestamps.

Reason: Uses only standard Android APIs (hardware-accelerated AAC encoding), produces reasonably small files, and cleanly separates timing metadata from audio data — satisfying R-006's requirement to reconstruct wall-clock time at any playback position.

Consequences:
- Audio files use `.m4a` extension; metadata files use `.json`.
- Storage hierarchy: `Recordings/YYYY/MM/DD/<timestamp>.m4a` and `<timestamp>.json`.
- Playback time display reads the JSON sidecar, not audio elapsed time.
- No third-party encoding dependencies required.

Reconsider when: If session lengths routinely exceed several minutes and storage becomes a concern, or if a lossless format is later required.

## D-002 — Android microphone/background-service permissions and system restrictions

Decision: A foreground service with `android:foregroundServiceType="microphone"` holds the microphone continuously. The app requests `RECORD_AUDIO` runtime permission once at first use. On Android 14+ (API 34), the service declares the `microphone` type and the app declares `FOREGROUND_SERVICE_MICROPHONE`.

Reason: It is the only option that satisfies the vision's requirement for continuous background monitoring. The persistent notification is a platform requirement for all foreground services, and the `microphone` service type is the correct, review-safe declaration on modern Android.

Consequences:
- The app shows a persistent notification while monitoring is active.
- User must grant `RECORD_AUDIO` permission at least once.
- Monitoring survives app backgrounding and process restarts (with recovery per D-005).
- No misleading service types; compatible with Google Play review.

Reconsider when: If Android introduces a less intrusive background-audio API, or if the product vision drops the background-monitoring requirement.

## D-003 — Live chart behavior during playback

Decision: The live chart closes entirely while the playback panel is open. When playback ends, the chart reopens fresh (new scroll position, no preserved history from before playback).

Reason: User prefers the cleanest UI separation between monitoring and playback.

Consequences:
- A monitoring gap exists while the playback panel is open (levels are not displayed).
- R-008 ("chart MUST continue scrolling while playback panel is active, or must not display a static/blocked chart") is superseded by this decision — the chart is not displayed at all during playback.
- Chart scroll position and level history from before playback are not preserved.
- The microphone service continues running in the background (per D-002), so monitoring resumes immediately when the chart reopens.

Reconsider when: If the monitoring gap during playback becomes a product concern, or if R-008 is re-strengthened.