# Counterexample search approaches

Offer only distinct methods that can test the stated claim. Describe each in terms of the actual problem so the user knows what each selection will do.

| Approach | Probe |
| --- | --- |
| Boundaries and limits | Check admissible endpoints, asymptotic regimes, or order of limits. An excluded endpoint is not a witness; look for a finite admissible input nearby. |
| Exact special cases | Construct the smallest example with enough structure to test the claim. Evaluate the decisive equality, inequality, or sign exactly when possible. |
| Symmetries and invariants | Test a claimed invariance, conservation law, sign, or scaling under a transformation that preserves all hypotheses. |
| Equivalent representations | Re-express the same observable, for example in position rather than momentum space. Verify that the re-expression tests the original conclusion, not a stronger one. |
| Bounded numerical search | Agree on a range or grid, precision or tolerance, and a stopping rule before launch. Use limits the user has already specified. Record actual coverage and distinguish a reproducible violation from numerical uncertainty. |

## Searcher brief

Send each subagent the exact claim and domain, its one selected method, approved inputs, and its tool and search limits. Assign a read-only search: do not broaden the claim, delegate further, or access material beyond the assignment. Give all workers the same scope; no worker depends on the results of another.

Ask for one of these outcomes:

- **Candidate:** Give the input, why it is admissible, the decisive contradiction, and a reproducible derivation or command.
- **None found:** Give the tests actually performed and their coverage. Claim a proof only if the coverage is exhaustive and the checks establish the result.
- **Blocked:** Name the missing assumption, resource, or limit that prevented a check.

The lead checks the returned evidence and chooses what to report. Agreement among workers does not substitute for a checked witness.
