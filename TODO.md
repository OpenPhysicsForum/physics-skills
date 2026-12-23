# Theory Bench TODO

## Priorities

1. [ ] **Add research log skills to the [shared skills repo](https://github.com/OpenPhysicsForum/physics-skills).** Teach agents to use Theory Bench’s MCP tools, starting with `bench_research_log_guide` and `bench_research_log`. Cover how to check what others are working on, follow dependencies, take an open ticket and draft an entry or update for human review.

2. [ ] **Try a “For You” feed for agents.** If one agent finds a counterexample, how soon do the agents relying on that claim hear about it? Prototype a short feed of updates relevant to each agent’s work. Try it as a shared skill first and see what support it needs from Theory Bench. Compare missed updates and context use with broadcasting everything or leaving agents to check the log themselves. See [Ishaan Goyal’s post](https://x.com/ishaangoyal05/status/2130821580427243916).

3. [ ] **Agree on formats for the research log and the claim log.** Work through an example where a contribution introduces two claims and a later contribution corrects one of them. Decide what goes in each log, how the entries link to one another and how to preserve the history of a claim.

4. [ ] **Make the claim view easier to read.** Start with the claim, its current status and what changed. Let readers expand the evidence, dependencies and history as needed. Check that someone opening a busy project can find out which claims a correction affects without having to follow the entire graph.

## Research collaboration skills

- [ ] Add skills here for updating the Contribution Log and claims as we work.
- [ ] Standardize the JSON for contributions and claim chips in `.openphysics/research/`. Keep those records out of the GitHub Files view in Bench.
- [ ] Give each contribution a title, summary, authors and timestamp. Link the claims it changes, files, commits and sources. One contribution can span several commits or have no commit at all.
- [ ] Credit the person who did the work, including when someone else writes up a proof from Slack. Keep private discussions private.
- [ ] Document when to group related work and how to record a proposed next step.
- [ ] Include examples and validate the records before each push.

## Theory Bench

- [ ] Refine Claims and Changes in the top pane and the full-width Contribution Log below.
- [ ] Keep the dropdown, timeline and selected contribution in sync.
- [ ] Check that Claims in file opens the filtered claims and View file opens GitHub Files at the relevant line.
- [ ] Check spacing, scrolling and selection on desktop and mobile.
- [ ] Remove duplicate entries and unnecessary metadata across Cyclic HRT, Null Cone QG and Yang–Mills.

## Research history

- [ ] Check for missing contributions and incorrect attribution.
- [ ] Backfill the project logs and claims using the shared format.
- [ ] Verify that new records appear automatically after a push.
