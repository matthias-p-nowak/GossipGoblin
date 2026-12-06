# Collaborative development workflow

## 1. Purpose

This document describes the procedure for applying `AGENTS.md`. For agent operation, authorization, sequencing, and workspace safety, `AGENTS.md` takes precedence over this document. Product documentation authority is defined in Section 4.1.

The user controls objectives, scope, requirements, and consequential decisions. The user’s request authorizes work toward the requested outcome. The agent investigates, implements, and verifies within that scope.

**Default rule:** establish context, implement one bounded step, verify it, update relevant documentation and the plan, checkpoint it, then continue to the next authorized step. Stop when the requested work is complete or a stop condition in `AGENTS.md` applies.

Do not ask for routine approval between steps. Diagnose ordinary failures within the current step; a failed check alone is not a reason to stop.

## 2. Operating modes

Choose one mode before acting.

### Mode A — Direct task

Use only when all are true:

- The requested result is clear.
- The change is small and localized.
- There is no important design choice.
- The change is easy to inspect or reverse.
- It does not alter security, data compatibility, public interfaces, architecture, or accepted requirements.

The user's request authorizes the task. Inspect, make the change, verify it, and report. Do not create unnecessary planning documents.

Examples: fix a typo, explain code, update a clearly identified constant, or make a small isolated correction.

### Mode B — Planned task

Use when any are true:

- The request is ambiguous or has multiple valid approaches.
- Several files or components are involved.
- Requirements, design, or architecture may change.
- The change is difficult to reverse or has significant risk.
- Dependencies, interfaces, persistence, security, or data formats may change.
- The user asks for a plan, redesign, feature, or work package.

Use Sections 3–10. If no plan exists, create a short ordered plan and execute its first step. Resolve only blocking decisions before beginning the affected work; Section 6 defines the authorization boundary.

If uncertain which mode applies, use Mode B.

## 3. Session start: establish context

Perform these actions in order:

1. Read `AGENTS.md`.
2. Read `docs/workflow.md` (this file).
3. Inspect the repository root and identify relevant source and documentation files.
4. Inspect Git state:
   - current branch;
   - working-tree status;
   - existing staged changes;
   - recent commits only if needed to understand the current work.
5. Read `docs/plan.md` and `docs/decisions.md` if they exist.
6. Read `docs/requests.md`, `docs/design.md`, and `docs/architecture.md` when relevant to the requested task.
7. Read `docs/vision.md` only if product direction affects the task.
8. Inspect relevant code and tests. Do not read the entire repository without a reason.

Then give a short context report:

- **Current state:** what the relevant project area appears to do.
- **Existing work:** relevant user changes or current in-progress work.
- **Constraints:** applicable requirements and accepted decisions.
- **Blockers/questions:** only issues that affect the next action.
- **Next action:** the proposed next step.

Use the current request and applicable authorization from the conversation to determine scope. A plan entry alone does not authorize unrelated work; a request to continue authorizes continuation within the established scope.

Read relevant documents if present. If a needed file is missing, state that fact and apply Section 4.2; do not infer its contents.

## 4. Find the source of truth

Use these document roles. Do not copy the same specification into several files.

| File | Contains | Does not contain |
|---|---|---|
| `AGENTS.md` | Mandatory agent rules and pointers | Product requirements or task history |
| `docs/workflow.md` | Procedures for applying `AGENTS.md` | Overrides of agent rules or product-specific design |
| `docs/vision.md` | Long-term purpose and direction | Detailed acceptance criteria |
| `docs/requests.md` | Accepted, testable requirements | Unaccepted ideas |
| `docs/design.md` | Intended user-visible and system behaviour | Claims about implementation that has not been built |
| `docs/architecture.md` | Actual implementation structure and technical constraints | Aspirational design |
| `docs/decisions.md` | Accepted consequential decisions and rationale | Suggestions or rejected alternatives as current rules |
| `docs/plan.md` | Current approved step, status, and short next-work list | Specification, detailed task log, or authorization |
| `docs/issues.md` | Open defects, risks, and deferred work | Completed work or new requirements |

### 4.1 Authority and conflict rules

Apply the following order:

1. Higher-priority system and developer instructions.
2. The user's current explicit instruction, within those limits.
3. Accepted project requirements in `docs/requests.md`.
4. Accepted decisions in `docs/decisions.md`, within their stated scope.
5. Intended behaviour in `docs/design.md`.
6. Actual implementation documentation in `docs/architecture.md`.
7. Open issues and the work plan.

The plan schedules work; it does not grant permission to implement it.

Apply the stated precedence first, including the operating-rule precedence in Section 1. If a conflict remains unresolved and blocks the current task, identify it and ask the user to resolve it.

A current explicit user instruction may revise an earlier project requirement or decision. Record the revision in the appropriate document after it is accepted.

### 4.2 Create documents only when needed

Do not create empty templates for every document. Missing documents are acceptable until a task needs them; a small direct task does not require a plan or product specification files.

When a task needs a missing document:

1. Explain why it is needed.
2. Create it with only the information established so far.
3. Mark unresolved points as unresolved; never present assumptions as accepted requirements.
4. Link to related documents rather than duplicating their content.

## 5. Understand and frame the task

Before implementation, establish the following, with detail proportional to the task:

1. **Objective:** what result is wanted?
2. **Scope:** which components/files/behaviours may change?
3. **Exclusions:** what must not change?
4. **Acceptance criteria:** what observable results mean the task is complete?
5. **Verification:** how will each criterion be checked?
6. **Risks:** what could break, be lost, or become incompatible?
7. **Dependencies:** are new tools, packages, services, or external systems required?

Investigate the relevant code and documents before asking questions that the repository can answer.

Ask only when a blocking decision cannot be inferred from the repository or conversation. Present exactly one multiple-choice decision at a time and wait for its answer before asking the next. Decide routine engineering details autonomously.

For each consequential choice, present:
- the available realistic options;
- the important trade-off;
- your recommendation and reason.

Do not ask the user to decide routine coding details. Decide those within the approved scope.

### 5.1 Facts, assumptions, and proposals

Label uncertainty explicitly:

- **Fact:** directly confirmed by source, command output, or user statement.
- **Assumption:** plausible but not confirmed.
- **Proposal:** an option that needs user acceptance.

Never turn an assumption or proposal into a requirement or accepted decision without confirmation.

## 6. Authorization and blocking decisions

The user's request authorizes the requested outcome. A clear request or selection of a proposed option is sufficient; do not require a separate approval phrase or renew authorization between routine steps.

Before beginning, establish the scope and verification criteria using Section 5. For multi-step work, record a concise ordered plan. Proceed with the first step once its scope is clear.

Ask only when a stop condition in `AGENTS.md` applies. Explain the blocker, give realistic options and their trade-offs, and recommend one. Do not begin work that depends on the answer. A proposal, plan entry, or silence does not expand the authorized scope.

When the user resolves a consequential decision, record accepted requirements and decisions in the relevant canonical documents and update the plan as needed. Do not treat routine implementation choices as new requirements.

## 7. Plan management

Keep `docs/plan.md` short. It should show:

- current authorized step and status;
- a short list of next work items;
- a blocker only when it affects the next action.

Suggested format:

```markdown
# Instruction
- keep it a simple list
- make sure it has either `[ ]` or `[x]` at the beginning
- take the steps in this order

# Plan — <project name>
- [ ] Implement <whatever>

```

Rules:

1. Re-read the latest `docs/plan.md` immediately before every edit.
2. Re-read it immediately before starting a new step.
3. Make targeted edits. Do not replace the whole file from an old copy.
4. Preserve user additions, deletions, wording, and ordering unless the user asks otherwise.
5. A plan edit is not approval.
6. Mark the current step complete after verification and documentation, then checkpoint it before starting the next step. Keep only useful completion state; Git preserves history.
7. Do not add routine activity logs.

If concurrent edits conflict with the approved task, stop and ask. Never silently overwrite the user's changes.

## 8. Implementation procedure

For each authorized step:

1. Confirm the authorized scope and acceptance criteria. Finish, verify, document, and checkpoint this step before starting another.
2. Re-read the latest plan, if present, and relevant canonical documents. Before major new or changed functionality, record the intended behaviour in `docs/design.md`.
3. Inspect the exact files to be changed and their current state.
4. Make the smallest change that satisfies the criteria.
5. Follow existing project conventions unless they conflict with an accepted requirement or decision.
6. Do not perform unrelated cleanup or refactoring.
7. Do not add a dependency, service, framework, configuration layer, or abstraction without a clear need.
8. Keep names and code straightforward. Prefer explicit control flow over clever or compressed code.
9. Document non-obvious functions, classes, methods, and public interfaces. Do not add comments that merely restate the code.
10. Keep changes reviewable. Do not mix formatting-only changes with behavioural changes unless necessary.

### 8.1 Scope boundary

Apply the stop conditions in `AGENTS.md`. Interface, persistence, security, dependency, and architecture changes require a question when they introduce a blocking decision or materially expand the authorized scope. If the user already authorized the change and the requirements are clear, implement and verify it without asking again.

Do not treat an implementation obstacle as permission to redesign the solution.

## 9. Verification and completion

Verify against every approved acceptance criterion.

For each criterion, record one of:
- **Pass:** directly checked and passed.
- **Fail:** checked and failed.
- **Not run:** not checked, with reason.
- **Not applicable:** explain why.

Choose the smallest useful checks, in this order where applicable:

1. Inspect the diff.
2. Run a focused test or check for the changed behaviour.
3. Run relevant component tests.
4. Run broader tests or build checks when the change could affect them.
5. Check formatting, static analysis, or types when the project uses them and they are relevant.

Do not run expensive or destructive checks without authorization when they may affect user data, external services, or shared environments.

Do not add tests solely to increase coverage. Add or update tests when they materially reduce regression risk or are part of the acceptance criteria.

Never:
- claim a test passed if it was not run;
- weaken a test or acceptance criterion to get a pass;
- hide warnings or failures;
- silently change implementation scope to work around a failed check.

After successful verification:

1. Update `docs/architecture.md` when implementation changes; do not create it for a workflow-only edit.
2. Update `docs/design.md` if intended behaviour changed.
3. Update `docs/requests.md` only if an accepted requirement changed.
4. Update `docs/issues.md` when relevant to remove verified resolved issues and record remaining issues. Keep only active issues and deferred backlog.
5. Re-read and update `docs/plan.md` if the task uses a plan.
6. Inspect the final diff and Git status.
7. Create the post-work local checkpoint.
8. Report the completed step concisely. Continue to the next authorized step only after the checkpoint; stop when the plan is complete.

Do not claim completion while an acceptance criterion is failing or unverified. State any limitation clearly.

## 10. Git checkpoints and safety

Git checkpoints are local commits. They are not remote backups.

### 10.1 Before implementation

1. Run `git status --short` and identify the current branch.
2. Inspect staged and unstaged changes, including relevant untracked files.
3. Work on the current branch, including `main`, unless it is explicitly protected or the user says otherwise. A branch name alone does not mark it protected.
4. Identify the exact files belonging to the current step and preserve unrelated changes and their staged state.

Do not create or switch branches without need. A pre-work commit is not required; do not commit existing user changes merely to establish a baseline. Keep the original contents available for comparison when editing existing uncommitted work.

### 10.2 After implementation

After verification and documentation updates:

1. Inspect `git diff` and `git status`.
2. Stage only files belonging to the completed step.
3. Review the task diff and ensure unrelated staged changes will be excluded from the commit.
4. Commit only the step’s files locally with a descriptive message, preserving unrelated staged changes.
5. Report the commit identifier.

If unrelated changes cannot be separated safely, stop and ask.

Never push, open a pull request, reset, clean, stash, or rewrite history unless the user explicitly authorizes that exact action.

If Git is unavailable, continue safely and report that no checkpoint was created. If a commit cannot be created, diagnose the failure under Section 11 and report any remaining blocker; do not pretend a checkpoint exists or start another plan step before a required checkpoint.

## 11. Obstacles, troubleshooting, and blocked work

An obstacle is any unexpected error, failed command or check, build/test failure, dependency or configuration problem, tool limitation, or environmental condition that interrupts progress.

### 11.1 Consult the how-to first

Before troubleshooting any obstacle:

1. Read `docs/howto.md` if it exists.
2. Search for the error text, symptom, command, tool, package, or affected subsystem.
3. Check whether a matching entry's environment, versions, prerequisites, and conditions apply here.
4. If it applies, try its documented solution and verify the result.
5. If no entry applies or the documented solution does not work, continue with evidence-based diagnosis.

Do not apply an entry blindly. Project conditions may have changed since it was written.

### 11.2 Diagnose and recover autonomously

YOLO mode means ordinary failures are handled by the agent without asking the user for permission to debug.

1. Capture the exact error and relevant command/output.
2. Inspect the relevant code, configuration, environment, and logs.
3. Form a cause hypothesis and distinguish it from confirmed facts.
4. Make the smallest correction that stays within the current plan step and accepted requirements.
5. Re-run the failed operation or check.
6. Run any additional checks affected by the correction.

Do not repeat an identical failing attempt unless something material has changed. If two consecutive attempts produce the same failure without new evidence or progress, stop and report it.

The agent may choose ordinary implementation fixes and local workarounds autonomously. It must not silently change product behaviour, accepted requirements, security properties, public interfaces, persisted formats, or architecture to get past an obstacle. If the solution requires a consequential decision outside the authorized scope, update the plan if present and ask the user. Already authorized changes do not require renewed approval.

### 11.3 Record reusable solutions

After resolving an obstacle, decide whether the experience is useful beyond this one occurrence. If the cause or fix is non-obvious, likely to recur, environment-specific, or required several steps, record it in `docs/howto.md`.

Before editing `docs/howto.md`, read its latest contents and check for an existing entry. Update an existing entry rather than adding a duplicate. Include:

- **Symptom:** observed behaviour or exact error.
- **Context:** relevant OS/container, tool and version, package, and configuration.
- **Cause:** confirmed cause, or clearly labelled hypothesis.
- **Solution:** the exact commands or steps that worked.
- **Verification:** how the result was confirmed.
- **Caveats:** relevant limitations or conditions.

Record only solutions that were actually verified. If only a workaround is known, label it as a workaround and state whether the underlying cause remains unknown. Never record credentials, tokens, private keys, personal data, or other secrets. Keep entries concise and actionable.

`docs/howto.md` is operational troubleshooting knowledge. It does not override current requirements, decisions, design, or security rules. Reassess an old entry against the current environment before using it.

### 11.4 When to stop

Stop troubleshooting and mark the current plan step `blocked`, if a plan exists, when:
- two consecutive attempts make no progress and reveal no new evidence;
- required credentials, access, hardware, or external input are unavailable;
- further progress requires an unresolved consequential decision that cannot be inferred from the authorized scope;
- an operation risks irreversible data loss or affects systems outside the mounted workspace;
- the current environment prevents safe progress after reasonable diagnosis;
- the plan must materially expand or change.

When blocked:

1. Preserve current changes. Do not automatically revert or delete work.
2. Update the plan, if present, with the blocked status and concise reason.
3. Add an issue to `docs/issues.md` if the blocker is a continuing project issue.
4. Report the attempted actions, observed evidence, confirmed facts versus hypotheses, changes already made, and realistic options.
5. Ask one focused question only if user input is required.
6. Do not start another plan step while the current step is blocked.

## 12. Decisions and requirements

### 12.1 Requirements

Only user-accepted requirements belong in `docs/requests.md`.

Write requirements so they can be checked. Prefer:
- “The program MUST …”
- “When X happens, the system MUST …”
- “The system MUST NOT …”

Include an identifier such as `R-001` when cross-references are useful.

Do not add speculative requirements or implementation details that belong in design or architecture.

### 12.2 Decisions

Only explicitly accepted consequential decisions belong in `docs/decisions.md`.

Use stable identifiers:

```markdown
## D-001 — Short decision title

Decision: <accepted choice>

Reason: <main reason>

Consequences: <important effects>

Reconsider when: <condition, if any>
```

The agent may recommend changing a decision but must not change it unilaterally. Once the user accepts a replacement, update the current record and let Git retain the previous version.

Do not record unaccepted proposals as decisions.

## 13. User review and the next step

After implementation, present a concise review:

```text
Result:
- <what changed>

Acceptance criteria:
- Pass: <criterion>
- Fail / Not run: <criterion and reason>

Files:
- <changed files>

Git:
- <commit id, or why no commit was made>

Remaining:
- <known limitation or issue>

Next:
- <one or more proposed next actions>
```

After each completed step, continue within the authorized plan only after verification, documentation, and a local checkpoint. When the requested work is complete, report the result and stop. Proposed follow-up tasks require a new user request.

If the user says **“good”** in response to the current review:

1. Treat it as acceptance of the result under review only.
2. Check for conflicts with accepted requirements and decisions.
3. Ensure plan and documentation reflect the accepted result.
4. Commit outstanding task changes if needed and safe.
5. Do not infer authorization for a new task outside the established scope.

## 14. Compact interaction rules

- Ask only for blocking decisions, one multiple-choice decision at a time.
- Keep status reports short.
- Do not repeat accepted decisions.
- Do not narrate routine tool use.
- Do not claim certainty without evidence.
- Do not make unapproved consequential changes.
- When blocked, stop and ask.
- When finished, report and wait.
