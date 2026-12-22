# Definition-only Lean review and dependency identity

Use the task's pinned Lean/mathlib environment. Review the canonical meaning and
selected declarations, including constructor field types and supplied operations.
Definitions may state necessary laws as fields or hypotheses. Preserve those laws;
compilation after deleting an assumption does not establish semantic preservation.
Do not add authored theorem, lemma, example commands, property proofs, concrete
instances, or unnecessary helper layers to a definitions-only assignment.

An edge is about the actual selected mathematical object. A shared label or alias
is insufficient. Compare carrier, algebraic structure, representation, dimension,
regularity, topology, domains, and restrictions. Examples requiring attention:

- A classical four-momentum is not a selected quantum momentum operator.
- An external semidirect-product construction is not automatically an internal
  subgroup-factorization predicate.
- An arbitrary-dimensional weak PDE is not the selected fixed-dimensional
  classical smooth-function PDE without a checked correspondence.
- A group action used by a dependent must bind the same chosen action structure,
  even when the reader-facing label simply says 'group action'.

Extract direct dependencies from the selected compiled declaration's type and
value, and constructor types for structures. Resolve actual declaration names and
source hashes. Keep imported library constants visible. Reverse these same edges
for dependents; never build the two directions from different graphs. Traverse
helper declarations only with the path recorded. An identity-checked transparent
adapter may bind its underlying library declaration; a guessed alias may not.

The old prose/semantic graph may suggest work, but is not dependency authority.
An uncompiled concept has unknown formal prerequisites; do not invent a layer.
Stale source receipts are historical evidence, not current compilation. Separate
formal declaration edges from reviewed concept bindings and unresolved mappings.

If the author owns frozen source, put repairs and evidence in the assigned handoff
folder. Do not silently edit another lane's source or self-approve changed content.
Count duplicate canonical IDs once; an alternative representation is not a new
concept. A review must say whether it accepts the mathematical core, the concept
binding, or both. A core with an unresolved binding is not integration-ready.
