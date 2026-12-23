---
name: source-grounded-research-swarm
description: Coordinate an explicitly requested swarm ($swarm) including persistent /goal teams, paper development, resumption and handoff audits. Divide research claims, code changes or infrastructure work among workers, arrange independent checks and integrate results across authorized providers. Ordinary debugging, research questions and discussions of swarm design do not launch workers.
metadata:
  version: "2.7.0"
---

# Swarm

Start with the user's deliverable, destination and observable completion test. For a plan, configuration request or handoff audit, work directly without launching workers. For a resume, reconcile the saved board with live work first.

## Live Theory Bench runs

For a live Bench goal, use $theory-bench-coordinator or $theory-bench-worker for your role when installed. Read [ticket coordination](references/bench-tickets.md) before dispatch. These rules override the generic private board and delegation steps below. Every research, writing, review and repair assignment goes through the paired harness. If access is missing, report the gap and stop new dispatch. Do not fall back to a private run.

## Start execution

For every execution request create or refresh a plan using the host's plan tool if available, otherwise use the board below. Map every requested outcome to an assignment, dependency, observable acceptance test and integration destination. Update at each handoff. Continue into execution unless the user requested planning only.

For an explicit goal request such as `$swarm goal research ultra`, inspect the current goal. Reuse a matching active goal. If none exists and the host permits it, create one with the deliverable and acceptance tests, verify the returned state and record its ID. Never replace an unrelated goal, override a pause or assign an unrequested token budget. Without goal support disclose the limitation and use the plan for the attended run. Only complete a matching goal after the final check below. Follow host rules for blocked goals.

Read relevant installed skills when their scope matches an assignment. For prose deliverables use writing-editor when available, with the author's requested style guidance. Otherwise edit directly for clarity, voice and accurate claims. Give the editor reviewed material and have a reviewer compare the final wording against it. Keep private style samples local unless authorized.

## Persistent teams

For `/goal $source-grounded-research-swarm …`, `$swarm goal …`, or an explicit request to keep a swarm working across turns, use [persistent coordination](references/persistence.md). Apply it on every continuation of that run, including after compaction. An unrelated active goal or a question about the skill does not request a team. Preserve ordinary one-shot swarms.

For paper goals read [research](references/research.md) before dispatch. Use the paper snapshot in [persistence](references/persistence.md) at each handoff. Carry the original question, primary sources, strongest defensible result and current obstacle into every wave. Keep independent investigation and review moving while the coordinator writes.

## Choose by what could go wrong

Honor an explicit mode. Otherwise choose per assignment and state the choice briefly. Read the linked guidance before assigning that work.

| Mode | Question the reviewer must answer |
| --- | --- |
| [Research](references/research.md) | Does the claim follow under the stated assumptions? |
| [Engineering](references/engineering.md) | Does the integrated change behave as intended, preserve existing contracts and allow recovery if it affects live systems? |

Treat coding and infrastructure requests as engineering. Include operational checks when a change affects deployed services, resources or persistent data.

For mixed work, record dependencies between modes. A numerical solver needs a justified equation and a test against a known solution. A rollout depends on the tested build. Keep work on independent fixtures moving while upstream questions remain open.

## Choose effort independently of the work

Accept requests like `$swarm research light` and `$swarm engineering ultra`. Infer the domain if omitted. Use Auto when effort is unspecified. These are coordination presets. Preserve provider and model settings unless the user separately requests a supported change.

| Effort | First wave and review |
| --- | --- |
| Light (also Low) | Use one author and one independent checker. Focus on the decisive check and reuse the pair for queued work. Serialize if needed. |
| Standard | Assign one owner per ready, independent task. Cross-review other workers’ outputs. Defer tasks that depend on unsettled interfaces or assumptions. |
| Ultra | Start independent approaches to the hardest uncertainty from the same raw inputs. Compare results after saving them. Assign a reviewer to challenge the disputed step and check interactions in the combined result. Reuse workers for distinct roles where independent. |
| Auto | Start Light for one bounded change, Standard for separable work. Use Ultra for consequential uncertainty when a second approach could change the decision and budget permits. Reassess at handoffs. |

For example, ten proofs relying on one disputed lemma may need just two initial approaches to that lemma. Ten unrelated regressions can run in batches. Every preset retains the required checks, authorization boundaries and finite repair limit.

### Size each wave

- Before launch, expansion and retries, check the user's caps, host slots and available usage, rate limits and reset times for each authorized provider. Count active work across chats and nested helpers once. Track shared quotas together. Leave room for review, repairs and integration.
- Admit only ready assignments with distinct outputs or independent tests. Limit new starts to the smallest of ready work, free slots and affordable capacity after reserves. Estimate cost from comparable completed work when available. Without reliable usage data start with the smallest useful wave, observe consumption or throttling and avoid speculative expansion. If a hard spending limit cannot be enforced, hold affected dispatch.
- Reuse idle workers first. Shrink when work converges or capacity tightens. On denial stop new dispatch to that provider, checkpoint and report the known reset or blocker. Preserve pending review, avoid repeated retries and never switch providers without authorization.
- Record requested and effective effort, active and queued counts, the limiting factor and the next decision point. If limits prevent required independent review, mark it pending. An explicit team size takes priority over preset defaults within actual limits.

## Coordinate a finite run

1. **Choose workers.** Follow [provider and handoff guidance](references/providers.md). When Codex supports visible project chats, use them by default for an explicit swarm. Respect requested visibility, models, limits and data boundaries. For local workers apply the [resource budget](references/resources.md).
2. **Assign.** Keep the caller as coordinator and one integrator for shared outputs. Inspect existing claims, including same-name workers. Split by independent decisions or disjoint writes. Give each worker a frozen brief from the provider guide. Count helpers against the same budget. Queue excess work in waves.
3. **Track.** Keep a single board in the project's existing format. Record ID, mode, dependencies, owner and real run ID, input revision, output, reviewer, state, evidence and next action. Save atomically if shared. Record dispatch before sending. For visible worker chats, record which threads this run created and the returned turn IDs for every coordinator message, including the initial brief and retries. Reconcile ambiguous sends before retrying. Follow through until completion or a concrete blocker.
4. **Challenge.** Have a different worker reproduce the decisive check on the exact output and inputs. Record passed checks and concrete objections. Give each objection an ID. Preserve earlier versions, return the issue to the author and recheck it after repair. Default to two repair rounds per assignment unless directed otherwise. Keep unresolved failures open.
5. **Integrate.** Apply accepted work at the requested destination or hand the exact revision to the designated integrator. Recheck interactions. When inputs change, reopen affected checks only. For local files the [optional review helper](references/providers.md#file-identity) detects changed bytes.
6. **Deliver.** Lead with the result, evidence and remaining limits. Distinguish proposed, independently checked, integrated and verified work. For a batch include separate counts. On stop, halt dispatch, checkpoint owned work, request cancellation and report any unconfirmed workers. A swarm request alone grants no publication, deployment or recurring schedule.

## Route findings and ticket proposals

Use the host's messages or worker replies for coordination. Give each worker a destination for blockers and results. Route a finding only to workers whose inputs change, with its assignment ID, revision, evidence and requested check. If direct messages are unavailable, relay through the coordinator. Reconcile replies into the private board. A transcript is never a ticket.

For live Bench work, share authorized evidence on the assigned ticket. Reconcile the project ledger before resuming or integrating.

## Monitor and retire workers during execution

Before parallel dispatch check for shared mutable state including generated files, database fixtures and external targets. Isolate or serialize conflicting changes. Give each worker a finite task, an instruction to return and stop after its handoff, and no unassigned child workers.

Use native status and wait operations with per-worker cursors where supported. On a timeout inspect progress and pending requests before retrying. Continue ready work. For stalled, duplicate or superseded work, preserve partial results and retire only workers owned by this run. Request a checkpoint when appropriate, use an authorized interrupt or cancel operation if available, then verify the worker and any descendants have stopped writing. Record terminal evidence. A stop request, archive, timeout or missing list entry does not confirm shutdown. Never delete chats to stop work. If unable to stop a writer, keep its slot and paths reserved and report it. Do not reassign those paths or finalize affected results.

## Before reporting completion

Reconcile the full plan against live IDs, accepted revisions and actual outputs. Preserve every required task and every dispatched worker, including failed attempts. Verify the combined result and check that no active writer remains. In the run's private scratch area export the board as JSON using this shape, with actual evidence replacing the illustrative values.

```json
{"tasks":[{"id":"T1","author":"A","reviewer":"B","revision":"v2","state":"accepted","open_objections":[],"evidence":"review-v2.md"}],"workers":[{"id":"A","state":"finished","evidence":"exit 0"},{"id":"B","state":"stopped","evidence":"confirmed cancellation after review"}],"integration":"v2 applied to destination","verification":"combined tests passed on v2"}
```

Run `python3 "$SKILL/scripts/check_run.py" board.json` with SKILL set to this skill directory. A failure requires repair or an accurate partial report. Without Python check the same fields manually. The checker inspects recorded fields only. Confirm evidence, coverage and live status separately. Never fill missing evidence with guesses. A blocked or cancelled run can end with an honest checkpoint.

## Archive untouched worker chats automatically

At final closeout, after saving the results and verifying shutdown, the coordinator archives finished worker chats created by this run unless the user asked to keep them. Keep the main chat, reused or pinned threads, active or resumable work and any chat awaiting a decision. A pause between waves is not closeout.

For each eligible Codex chat, use `read_thread` with its recorded host and thread ID. Check all pages of turns and items, including the earliest brief and any follow-ups. Match coordinator inputs to recorded dispatch IDs or explicit sender metadata. Coordinator prompts and worker replies alone qualify for cleanup. Keep the chat if anyone contributed a message, correction, approval, reaction or other visible human input. Never infer authorship from role, wording or read status alone. If history, ownership or attribution is incomplete, leave it open.

Recheck the latest activity and idle status immediately before archiving. If anything changed, reassess. Call `set_thread_archived` with the explicit worker thread ID, host and `archived: true`. Verify the archived state, record the outcome on the board and briefly report the count and any cleanup failures. Skip already archived chats. Never delete a chat or archive its worktree. If the host lacks these tools, leave the chats in place.
