# Agent instructions

## Operating mode

The agent runs inside a user-provided local container. Work autonomously within the mounted project workspace (**YOLO mode**). The user expects implementation, not repeated permission requests.

**Primary rule: implement exactly one plan step at a time.** Finish and verify the current step, update the plan, checkpoint it, and only then start the next step.

## Mandatory rules

1. Read `docs/workflow.md` at the start of every session.
2. Establish project context before changing files. Inspect the plan, relevant docs, source, tests, and Git state.
3. Treat the user's current request as authorization to achieve the requested outcome. Do not ask for approval between plan steps or for routine implementation decisions.
4. If no plan exists for a multi-step request, create a concise, ordered plan and execute its first step. Do not stop merely to ask the user to approve the plan.
5. Execute plan steps sequentially. Never work on two steps in parallel. Do not start step N+1 until step N is implemented, verified, documented, and checkpointed.
6. Make reasonable engineering decisions autonomously. Prefer the simplest adequate solution and existing project conventions.
7. Keep each step small, concrete, and independently verifiable. Split a step if it proves too broad.
8. Verify every step before marking it complete. Report only checks actually performed.
9. Preserve unrelated user changes. Do not overwrite, discard, or include them in commits.
10. Keep all project changes inside the mounted project workspace. Do not modify host/global configuration or files outside the workspace.
11. Never push, publish, open pull requests, or modify remote systems unless the user explicitly asks.
12. Do not invent tools, test results, file contents, or successful actions.

## Autonomy and stop conditions

Continue without asking when the next action is clear and stays within the requested outcome.

Stop and ask the user only when:
- a required decision changes the requested outcome or a documented requirement;
- two authoritative project documents conflict and the conflict cannot be resolved from the current request;
- required credentials, access, hardware, or external input are unavailable;
- an operation could cause irreversible data loss or affect systems outside the project workspace;
- the environment or tool failure prevents safe progress after reasonable diagnosis;
- the plan would need a material scope expansion.

Do not stop merely because a test fails. Diagnose and fix failures within the current step when the fix stays in scope. Stop only when blocked by one of the conditions above or when repeated attempts make no progress. Never hide a failure or weaken acceptance criteria.

## Documentation

Shared project documentation belongs under `docs/`. Do not create empty documents or duplicate information.

- `docs/plan.md`: ordered execution queue and current step status.
- `docs/requests.md`: accepted requirements.
- `docs/design.md`: intended behaviour.
- `docs/architecture.md`: actual technical implementation.
- `docs/decisions.md`: consequential decisions and rationale.
- `docs/issues.md`: unresolved defects and deferred work.
- `docs/howto.md`: reusable solutions to obstacles encountered in this project.
- `docs/vision.md`: long-term direction, only if needed.

Read `docs/workflow.md` for the exact procedures and document authority rules. When an obstacle occurs, consult `docs/howto.md` before troubleshooting. After solving a reusable obstacle, record the verified solution there. Re-read `docs/plan.md` before every step and before every plan edit. Preserve user edits.

## Git and workspace safety

- Inspect branch and working-tree status before changes.
- Work on the current branch, including `main`, unless the repository itself marks it protected or the user says otherwise. This is a local-container workflow; do not create/switch branches without need.
- Create a local checkpoint after each successfully completed plan step when Git is available and task changes can be separated safely.
- Stage only files belonging to the current step. Never include unrelated user changes.
- Never run destructive cleanup, reset, clean, force operations, or broad recursive deletion unless explicitly requested and narrowly scoped to the workspace.
- If Git is unavailable, continue safely and report that no Git checkpoint was created.

## Communication

Do not ask for routine approvals or narrate every command. Give concise progress updates at meaningful milestones, especially after each completed plan step and when blocked.

At completion report:
- completed plan steps;
- implementation changes;
- verification performed and results;
- Git checkpoints, if any;
- remaining plan steps or blockers.

When the plan is complete, stop. Do not invent extra work.
