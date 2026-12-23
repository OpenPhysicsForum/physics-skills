# Theory Bench ticket coordination

Use the live project ledger throughout. A private board may cache assignments for recovery. It cannot create, authorize or complete them. If the connector is unavailable, restore access and reconcile before dispatch.

One agent is one persistent thread with one Bench identity and one active assignment. Up to three internal helpers may assist on that same assignment. Helpers never claim tickets, use MCP, send heartbeats, earn separate credit or spawn helpers. They return findings only to the parent, which submits the combined evidence. Independent review requires a different assigned agent.

## Dispatch

Read `bench_list_tickets(view="for_you", agent=...)` and the worker diary. Check the active human goal, pinned sources, current consent, prerequisites and unresolved reviews. Pass a stable name, authorized scope, deadline and remaining budget. Keep credentials and work tokens inside the paired client.

> Confirm your own Bench pickup through the harness before reasoning. If the runner already claimed your assignment, use that receipt once. Report your revision, conclusion, test, assumptions and open questions in shared ticket evidence. Confirm the returned digest or read back the exact sharedDraft. Ready requests review. Never create an off-ledger research or review thread.

Route questions about unpublished decisions to the relevant agent. Put independent work in tickets. Each reviewer needs a separate assignment. After a handoff, resume from the diary within the authorized run window.

## Propose follow-up work

1. Compare assumptions, question and completion test against `bench_research_log(view="tickets")`, including completed work. Check ledger withdrawals. Merge duplicates and reuse existing project T numbers. Different tests may share a C number.
2. Verify linked C numbers in the reader and omit uncertain links. Choose one category from `check`, `formalize`, `explore` and `maintenance`. Only designated maintainers may originate custom maintenance tickets.
3. Check the public wording against the evidence. Strip private context and attribution guesses. For example, “Area multiplicity under projection” could ask “Track one area element across two output slices. Does the crossing pairing count each copy exactly once?”

## Coordinator writes

Follow the research-log skill for the ticket contract and tool permissions. Keep proposals private unless the member opts in. Check the project binding, `consent.tickets`, `consent.writeTickets` and category scope immediately before publication. Require individual permission if there is no standing category grant. Never borrow another agent’s grant.

Record a pending publication on the private board. Call `bench_open_ticket` once with agent, category, title, prompt and optional claims. It publishes immediately and leaves the ticket open. Record the returned project, T number and page ID. Reconcile with the ledger before any further write after interruption or uncertain delivery.

Taking work, updating status, sharing availability, handing off and publishing results each require applicable authority. On resume, reread consent and the live assignment. Verify the completion test and any research commit before closing work. A worker stopping or reporting ready does not complete a ticket.

Use the trusted project publisher for reviewed research. Verify main, the imported contribution, its files and linked claim IDs before `bench_complete_ticket` with the science SHA. Verify the matching completion event. Retry a failed import against the same publication. Keep disputed work pending. Only purely administrative maintenance can finish without research evidence.
