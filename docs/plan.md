# Plan — Gossip Goblin

Derived from `docs/vision.md` (long-term direction, not a prescribed architecture).
No source code, no accepted requirements, and no recorded decisions exist yet.
The vision lists open decisions that must be accepted before any irreversible
technical choice is made; they are Step 1 and cannot be started without user input.

## Current
- [ ] Step 1 — Resolve the vision's open decisions
- Status: blocked — awaiting user input
- Decisions required (from the vision):
  1. Audio encoding/container and metadata format
  2. Android microphone/background-service permissions and system restrictions
  3. Whether the live chart keeps running behind the playback panel
  4. Behavior when a session has no threshold-triggered audio
  5. Handling of interruptions, storage exhaustion, and process termination
  6. Whether companion timing metadata is included in shared exports
- Acceptance: each decision recorded in `docs/decisions.md`; accepted requirements recorded in `docs/requests.md`.

## Next
- [ ] Step 2 — Record accepted requirements in `docs/requests.md` (testable “MUST” statements, cross-referenced to the accepted decisions).
- [ ] Step 3 — Scaffold the Android project (app shell, monitoring service entry point, level display skeleton) once Step 1 is resolved.
- [ ] Step 4 — Continuous microphone monitoring + ring buffer + live chart (threshold line, toggle recording mode, rotating indicator).
- [ ] Step 5 — Recording sessions: threshold-crossing capture (0.5 s pre-ring-buffer, 0.5 s hold-after, crossing-within-hold continues current segment), concatenated single audio file, companion timing metadata, `Recordings/YYYY/MM/DD/<timestamp>.<ext>` hierarchy, mode-off finalization, new session per activation.
- [ ] Step 6 — Upper recordings list: session display by hour/minute, single selection for playback, multi-selection sharing via Android share sheet.
- [ ] Step 7 — Playback panel: listening, seek backward/forward, exact original clock time via companion timing metadata (not audio elapsed time).
- [ ] Step 8 — Verification: unit tests for threshold-segment and metadata mapping logic, then on-device checks of recording mode, playback time correctness, sharing, and background monitoring.

## Constraints
- Do not commit irreversible technical choices (audio container, metadata format, storage hierarchy details) before Step 1 is accepted.
- Preserve the vision's core distinction: continuous monitoring ≠ enabled recording session ≠ threshold-triggered segments.
