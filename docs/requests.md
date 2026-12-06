# Requirements — Gossip Goblin

## Accepted Decisions (from vision.md)

The following decisions are still open and must be accepted before any irreversible technical choice is made. Each requirement below references the decision(s) that govern it.

- **D-1** Audio encoding/container and metadata format — open
- **D-2** Android microphone/background-service permissions and system restrictions — open
- **D-3** Whether the live chart keeps running behind the playback panel — open
- **D-4** Behavior when a session has no threshold-triggered audio — open
- **D-5** Handling of interruptions, storage exhaustion, and process termination — open
- **D-6** Inclusion of timing metadata in shared exports — open

## Requirements (testable MUST statements)

### Core functionality

1. **R-001** The app MUST display a continuously scrolling live audio level chart while the monitoring service is active.
   - *Cross-reference:* D-3

2. **R-002** Tapping the live chart MUST toggle recording mode on and off.
   - *Cross-reference:* D-3

3. **R-003** When recording mode is on and the measured level exceeds the threshold, the saved audio file MUST include the 0.5 seconds of ring buffer audio preceding the trigger point.
   - *Cross-reference:* D-1

4. **R-004** When recording mode is off, the app MUST display levels without saving any audio.
   - *Cross-reference:* D-2

5. **R-005** The app MUST store recordings in a journal-like directory hierarchy: `Recordings/YYYY/MM/DD/<session-start-timestamp>.<audio-extension>` and `<metadata-extension>`.
   - *Cross-reference:* D-1, D-6

6. **R-006** The playback panel MUST show the exact original clock time at any playable audio position, using companion timing metadata rather than assuming audio elapsed time equals wall-clock elapsed time.
   - *Cross-reference:* D-6

7. **R-007** The app MUST support selecting one or more recordings from the list and passing them to Android's standard share sheet.
   - *Cross-reference:* D-6

8. **R-008** The live chart MUST continue scrolling while the playback panel is active (or, if not implemented, must not display a static/blocked chart).
   - *Cross-reference:* D-3

9. **R-009** When a recording session has no threshold-triggered audio, the app MUST finalize the session with an empty or metadata-only file and display it in the recordings list.
   - *Cross-reference:* D-4

10. **R-010** The app MUST handle interruptions (e.g., app backgrounding, service termination) without losing the ring buffer state or corrupting the current recording session.
    - *Cross-reference:* D-5

## Notes

- Requirements R-001 through R-007 are fully testable "MUST" statements with clear pass/fail criteria.
- R-008, R-009, and R-010 are acceptance criteria for open decisions D-3, D-4, and D-5 respectively. These decisions must be accepted (or explicitly deferred) before the corresponding implementation choice is finalized.
