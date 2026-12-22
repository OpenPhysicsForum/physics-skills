# Engineering

Pin the base revision and account for uncommitted changes. Identify the caller-visible contract and establish the baseline or reproduce the failure before editing where possible. Record an existing failure separately from a regression.

- Give one worker the smallest implementation surface and another the failing example or an independent compatibility check. Use isolated branches or worktrees when available. In a shared checkout assign disjoint paths and serialize writes to shared files, generated outputs and lockfiles. Preserve unrelated edits.
- Agree on shared interfaces before splitting producers and consumers. Give reviewers the original requirement and fixture so they can detect a test that simply echoes the implementation.
- Return a patch or revision, changed paths, commands with outcomes and untested cases. The integrator checks the actual diff, runs the focused regression and relevant project checks on the combined tree, then follows the repository's delivery instructions.

Example: A parser drops zero values. Test zero, missing and invalid input through its public caller. A patch that maps all three to zero fails even if the original reproduction passes.

## When a change affects services, resources or persistent data

Separate the proposed change from permission to execute it. Identify the account, environment, region, resource addresses, current state and recovery owner. If the target is ambiguous, continue offline review and withhold live changes.

1. Have one worker prepare the configuration diff and another inspect dependencies, access changes, replacements, downtime and data retention. Use sanitized evidence. Plans and state can contain secrets.
2. Validate syntax and inspect a scoped preview when authorized. Record tool version, target and state revision. Flag unexpected deletion, replacement, privilege expansion or drift. Resolve discrepancies and regenerate the preview before applying.
3. For authorized execution designate one operator per state or target. Confirm the reviewed revision and current state still match. Define a health signal, observation window, stop condition and recovery action before starting. Use a staged change where possible. On an uncertain timeout inspect actual state before retrying.
4. Verify service behavior and resource state independently. Report precisely what was previewed, applied and observed. For irreversible migrations describe backup and restore limits explicitly.

Example: A queue rename produces a replacement. Check pending messages and consumers. Hold the replacement until migration and recovery are accounted for. Reverting configuration alone cannot restore lost messages.
