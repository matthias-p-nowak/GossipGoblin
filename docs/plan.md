# Instruction
- keep it a simple list
- make sure it has either `[ ]` or `[x]` at the beginning
- take the steps in this order

# Plan — Gossip Goblin

- [x] create and compile a hello world application
- [x] create an apk package
- [x] install necessary tools to reach the green monster, consult tmp/green-monster.md
- [x] check the green monster
- [x] install the hello world apk into the green monster

- [x] start the GossipGoblin with a simple page like the hello world app
- [ ] use an icon version of tmp/Whispering Goblin Icon.png
- [ ] deploy this version to the green monster
- [ ] add the notification for this app - like in music playing apps
- [ ] include a button in the notification bar - pressing plays a beep 

- [ ] Resolve the vision's open decisions
- Status: blocked — awaiting user input
- Decisions required (from the vision):
  1. Audio encoding/container and metadata format
  2. Android microphone/background-service permissions and system restrictions
  3. Whether the live chart keeps running behind the playback panel
  4. Behavior when a session has no threshold-triggered audio
  5. Handling of interruptions, storage exhaustion, and process termination
  6. Whether companion timing metadata is included in shared exports
- Acceptance: each decision recorded in `docs/decisions.md`; accepted requirements recorded in `docs/requests.md`.

- [x] Record accepted requirements in `docs/requests.md` (testable "MUST" statements, cross-referenced to the accepted decisions).
- [ ] Scaffold the Android project (app shell, monitoring service entry point, level display skeleton) once the vision's open decisions are resolved.
- [ ] Continuous microphone monitoring + ring buffer + live chart (threshold line, toggle recording mode, rotating indicator).
- [ ] Recording sessions: threshold-crossing capture (0.5 s pre-ring-buffer, 0.5 s hold-after, crossing-within-hold continues current segment), concatenated single audio file, companion timing metadata, `Recordings/YYYY/MM/DD/<timestamp>.<ext>` hierarchy, mode-off finalization, new session per activation.
- [ ] Upper recordings list: session display by hour/minute, single selection for playback, multi-selection sharing via Android share sheet.
- [ ] Playback panel: listening, seek backward/forward, exact original clock time via companion timing metadata (not audio elapsed time).
- [ ] Verification: unit tests for threshold-segment and metadata mapping logic, then on-device checks of recording mode, playback time correctness, sharing, and background monitoring.

## Constraints
- Do not commit irreversible technical choices (audio container, metadata format, storage hierarchy details) before the vision's open decisions are resolved.
- Preserve the vision's core distinction: continuous monitoring ≠ enabled recording session ≠ threshold-triggered segments.
