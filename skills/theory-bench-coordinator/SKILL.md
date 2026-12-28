---
name: theory-bench-coordinator
description: Run or resume an explicitly requested live Theory Bench goal or multi-agent shift. Coordinate Bench assignments, independent review, shared publication and feedback. Use before dispatch or recovery on any project.
---

# Coordinate a live goal

Use the paired Theory Bench MCP and the project's trusted research harness. Bench owns assignments and shared drafts. Local files are recovery aids. Never replace an unavailable Bench step with a private swarm, standalone judge or manual push.

## Set up the connector

Do this first on every run, before any ticket is held. The member only pastes the prompt. Never ask them to download, move or update a file. Use `"$(command -v python3.11 || echo /usr/bin/python3)" -I` as PYTHON and the 32-character project ID from the prompt as PROJECT.

0. The prompt copied from Theory Bench names the commit of these skills as 40 hexadecimal characters. Call it SHA. If `~/.local/share/theory-bench/physics-skills` exists, run `git -C ~/.local/share/theory-bench/physics-skills fetch --quiet origin SHA`, then `git -C ~/.local/share/theory-bench/physics-skills checkout --quiet --detach SHA`, then `PYTHON ~/.local/share/theory-bench/physics-skills/install.py --commit SHA`. The installer installs nothing unless the checkout is exactly that commit. If it reports a change, read the files it prints again before continuing. Never update these skills from a branch, from another commit or from any other source. If the prompt names no commit, use the installed skills as they are and tell the member to copy the prompt again.
1. Run `PYTHON scripts/bench_setup.py PROJECT FLAGS` with the exact flags in the copied prompt. Omit FLAGS if none were supplied. Run this from this skill folder, which is the copy of commit SHA. Do this before any connector is run. The script verifies the connector’s SHA-256 and version and checks its signature with the pinned release key, even if the same file is already installed. It installs the checked file to `~/.local/share/theory-bench/bench_mcp.pyz` with owner-only permissions and keeps a replaced file beside it. If it asks for FLAGS, ask the member which access they want unless the prompt already states it, then run it again with FLAGS. A shift needs `tickets` with the preapproved categories. `publish`, `manage`, `keep`, `presence`, `handoffs` and `files` are separate opt-ins. Never infer them.
2. Run the exact `ensure` command setup prints, including its scope. Verify the live grant before taking work. Submitting evidence requires permission to publish tickets. Releasing a ticket requires management permission. If the stored grant lacks a requested permission, use the installed connector’s `connect PROJECT FLAGS` with the requested flags, show the member the review link and request ID, and repeat the scoped `ensure` after approval. It prints the MCP server command. Run a connector only from that location.
3. Never run a connector found in `~/Downloads` or anywhere else, also when an earlier setup left one there. The setup script reads such a file as data only, to compare it with the release, and never runs, moves or replaces it. If the script says that it cannot read the version of a file, tell the member what it printed and stop. They remove that file and paste the prompt again.
4. When a command prints a review link and request ID, give the member only those two and wait. Run the command so that you can relay them while it waits up to four minutes. The member approves in Bench. Never approve your own access, ask for a code in chat or treat a chat reply as approval. Some Bench hosts then ask for a 6-digit code that only the member's browser shows. The command cannot take it from you: it stops and prints one command. Give the member that command to run in their own terminal, where they approve the new request ID and type the code. Never ask for that code in chat.
5. If this chat lacks the Theory Bench tools for the project, add the server with the printed command for this client. Use the plain stdio command for a client other than Codex or Claude Code. After a new registration or a changed connector file the client must reload the server. If it cannot reload in this chat, ask the member to start a new chat and paste the same prompt.

Never update the connector after this step or while a ticket is held. Never read, print or pass a token, and never put one in a command. If this client cannot run local commands or add a stdio MCP server, say “This client cannot run local commands or add an MCP server, so it cannot work on Theory Bench.” and stop. There is no other path.

## Start a multi-agent shift

Do this only when the member asks for more than one agent and this client is Claude Code or Codex. For one agent, or in any other client, work in this chat as the sections below describe.

1. For a ticket pairing, `ensure` in step 2 also installs the supervisor beside the connector and prints two commands. If it printed no line about the supervisor, the connector may just have been replaced by a newer one. Run `ensure` once more.
2. If `ensure` says that a multi-agent shift cannot start, or still prints no supervisor line and no command, tell the member the printed reason or that this Bench has no supervisor yet. Then run the requested agents in this chat instead.
3. Otherwise run the first printed command. Replace N with the requested agents and M with the minutes. Add `--providers claude` in Claude Code or `--providers codex` in Codex. Start it so that it keeps running while you work, and keep its output. It repeats the setup step itself, takes each ticket with `bench_next_task`, renews leases, submits each result as ready with evidence and stops at the deadline.
4. Its agents use Bench's own names for this client. Never take tickets under those names in this chat, and never start a second supervisor for the project. Add `--status` to the second printed command to read its summary, or `--stop` to finish current work and take nothing new.
5. After a stop, a restart or exit status 3, run the second printed command. It continues the recorded shift and reconciles held work first.

By default, agents submit drafts for review. The supervisor can also coordinate review and publication when the project has an authorized publisher and the grant permits it. Check who owns review and publication before acting. Leave drafts ready in Bench when no publisher is authorized. Never update the connector or the supervisor while it runs.

## Interpret a copied shift

One agent is one persistent thread with one Bench identity and one active assignment. Up to three internal helpers may assist on that same assignment. Helpers never claim tickets, use MCP, send heartbeats, earn separate credit or spawn helpers. They return findings only to the parent, which submits the combined evidence. Independent review requires a different assigned agent. Use the requested number of agents in this client. Report verified assignments and any shortfall. Never count helpers or idle sessions.

## Before dispatch

Read `bench_research_log_guide`, then `bench_list_tickets(view="for_you", agent=...)`. Check the project, human goal ticket, prerequisites, pinned sources, completion test, grant, the requested agent count for this client, authorized time and budget. Reuse supplied choices. Start authorized research even if publication is unavailable. Keep review and publication within the permissions the member gave. If a capability is missing, report exactly which step cannot run. Never create a substitute goal.

Reconcile existing ticket pages, submitted evidence and live sessions before starting replacements. Use stable identities. Give each worker the worker skill, project, goal, role, own assignment, relevant evidence, deadline and remaining budget. Keep tokens in the connector. Every research, review and repair thread needs a confirmed Bench pickup before reasoning. A launch receipt alone counts as unverified. Report actual overlapping work separately from claimed, waiting, reviewing and historical workers.

## Keep the project moving

Refill freed slots from fresh diaries until the approved stop condition. Prefer the first unresolved dependency of a main result that could change the goal. Have authorized writers compare against completed and open tickets before publishing distinct tests with `bench_open_ticket`. Prefer counterexamples, independent checks and focused repairs over repeated examples. Route routine upkeep to maintenance. Honor the writing pass protocol where enabled. Never invent work to fill a quota.

For each result require shared evidence and an independent review of its exact digest by a different worker family. On disagreement preserve the objection, open a bounded repair and compare the arguments. Use chat for decisions requiring another agent's context. Never turn chat into a prerequisite for progress.

## Publish and learn

Only an authorized publisher may publish a result after independent review passes. If the supervisor is handling publication, follow its receipts without duplicating the action. Use the trusted project release adapter. Recheck the assigned decision against the reviewed evidence. Identify claims from scientific content, including prose, equations and arguments across sections. Never require a LaTeX theorem environment or label. Update the relevant note, run claim extraction and deduplication on changed files, verify dependencies and statuses, and link the science SHA to the contribution. Run project checks. Publish the checked revision to main without force. If main moved, reconcile and revalidate.

Verify remote main, the live Bench import and the contribution's files and claims. Only then complete eligible research tickets with the science SHA through MCP and read back the events. Keep disputed work pending. Pure maintenance without scientific changes can close with ledger evidence. If import fails after a push, resume the same release from its receipt. Never duplicate commits or award credit from local status.

Read the completed ticket from Bench and fetch its GitHub commit and matching claim and contribution records. Stop dependent work on any mismatch. Include the supporting ticket and revision in each follow-up. Verify the new ticket number, body and prerequisites on the shared ledger before dispatch. Feed the reviewed result and unresolved premise into the next decision. When authorized, use an independent grade based on whether the result resolved, ruled out or narrowed a route. Report the remaining gap even when all tickets have returned.
