# Keep a team working on one goal

Example request in a host that supports goals

    /goal $source-grounded-research-swarm research ultra — Keep a team on the original paper until 09:00 local tomorrow. Test the missing implication and produce a readable, verified revision.

A goal can persist while every worker is idle. The coordinator is responsible for dispatch on each continuation. This skill does not install a command, daemon or scheduler.

## Bind once, reconcile every time

Read the live goal. Reuse a matching goal, or create it when explicitly requested and supported. Keep its exact objective, ID, stopping rule, time zone, provider permissions, requested team, delivery destination and board location together in private state. Resolve relative dates once. Distinguish a deadline from a request to keep working until that time. Never extend the deadline on resume. Include the skill name and private checkpoint location in a newly created goal so the next continuation knows how to resume. For an existing goal keep its objective intact and persist those details in the handoff. At every continuation, compare the bound goal ID with the live one before acting. A mismatch requires reconciliation. Never attach the team to another objective automatically.

Without goal support, run the attended waves, provide a resumable checkpoint and state the limitation. Do not substitute recurring jobs.

On each return, handoff, new direction or timeout, before any progress report or completion decision:

1. Check current time and live goal state. Honor cancellation or a pause first. Leave enough time to retire workers and verify the handoff before a hard stop. Preserve the user's instructions across context resets. A status question does not cancel the run.
2. Read the actual artifact, latest objections and authoritative worker handles. Reconcile native threads and each external job independently. Count active workers separately from the coordinator, idle threads and pending dispatch. If status is unknown, recheck that handle and keep its resources reserved. Never relaunch solely because a poll timed out.
3. Rebuild the ready queue from the original acceptance tests. Name the nearest unresolved dependency, its decisive test, and which finding would change the deliverable. For a paper, refresh the research record in [research](research.md). If a detour cannot affect a central claim, retire it.
4. While authorized and before the shutdown reserve, dispatch useful work now within budget. Answer status questions promptly from verified state. A status-only request grants no new execution authority. Reuse idle workers for independent routes, attempts to disprove the claim, source checks or review of the changed manuscript. Confirm actual starts. When a requested provider is unavailable report the limitation and continue other authorized work. If only the coordinator can advance the next step, say so, perform it and reopen parallel review as soon as possible.
5. Record what changed, which workers are actually running, which work is queued and what triggers the next decision. A completed wave is a handoff. Continue through integration and further review. Wait on live handles only when useful independent work is exhausted. Do not launch filler tasks or repeat unchanged checks to occupy time.

At the stop, retire owned jobs, verify the current deliverable against the full objective and report any open claim or unconfirmed shutdown. Use the host's goal lifecycle accurately. Time expiry, provider exhaustion, a passing checker or a conditional theorem alone cannot establish success.

## Check the handoff

On resume and wave changes, use `python3 "$SKILL/scripts/check_wave.py" wave.json` or check the same fields manually. Keep this snapshot next to the private board. Replace the example dates using the live clock, set recheck_at to the next meaningful poll and set stop_at to the dispatch cutoff allowing for shutdown. Use null only for an open-ended goal.

```json
{
  "goal_id":"host-7", "goal_state":"active",
  "objective":"Determine whether the bound holds through the endpoint",
  "decision":"endpoint", "next_test":"Check convergence at zero",
  "observed_at":"2030-01-01T07:00:00-05:00",
  "recheck_at":"2030-01-01T07:05:00-05:00",
  "stop_at":"2030-01-01T08:50:00-05:00",
  "jobs":[{"handle":"host:9","state":"running","evidence":"host status running at observation","decision":"endpoint"}]
}
```

Only put actual worker handles in jobs. Record timeouts as unknown unless a live check confirms running, idle, finished or stopped. Mark withdrawn optional tasks on the completion board with state superseded, required false, evidence and a reason. Keep every worker in the history. Identify the coordinator by ID in coordinator and use those exact IDs for author and reviewer. Never retire a required deliverable this way.

Exit 0 means the snapshot records at least one active worker on the named decision. Exit 1 calls for action, exit 2 for input repair. The script cannot poll providers, verify a scientific claim, dispatch jobs, wake a sleeping host or close a goal. Verify worker count, independent review and progress against the actual request even after a pass.

### Paper handoffs

For a paper set `mode` to `paper` in the snapshot. Add a `paper` object with these nonempty strings. Use a frozen brief as the first revision before a manuscript exists.

```json
{
  "question":"Does the bound include the endpoint?",
  "source":"Original note section 2, decision log entry 4",
  "revision":"draft-3",
  "claim":"The estimate holds on the open interval",
  "gap":"The limiting integral may diverge",
  "destination":"Theorem 1 and abstract"
}
```

At least one running job on the current decision must carry that exact `revision`, a `test` equal to `next_test`, and distinct `if_pass` and `if_fail` actions. For the example, test convergence at zero. A pass extends Theorem 1 after review. A failure keeps the interval open and adds the divergent example. Use the actual assignment. Never relabel a stale job to pass the check. Other workers can explore alternatives or review an older argument.

At handoff read the output. Record which action the evidence supports or why it is inconclusive. If two waves leave the same gap and evidence unchanged, change the method or narrow the next test. Preserve the original target. Before expanding the manuscript, name the assumption removed, the physical prediction changed or the reader confusion resolved. Otherwise keep the work in private notes. The checker compares fields only. The coordinator must judge whether the test bears on the question.
