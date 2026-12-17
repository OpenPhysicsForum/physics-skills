# Editorial decisions

Use these examples when choosing module boundaries or revising a summary that is technically accurate but hard to understand. They illustrate the writing standard, not mandatory templates. The mathematical examples are deliberately synthetic and use elementary real-number arithmetic; they do not summarize a particular research paper.

## Replace topic lists with reasoning

Weak summary:

> We prove the result using sign cases, two square estimates, and a final step. Details are in the following sections.

Better summary, for a reader familiar with real-number arithmetic:

> For real numbers x and y, the sum x² + y² is nonnegative, and it is zero exactly when x = y = 0. The first part establishes that x² is nonnegative and vanishes only at x = 0; the second establishes the corresponding fact for y². Adding the two estimates proves nonnegativity of the sum. If the sum is zero, neither nonnegative term can be positive, so both variables must vanish. Conversely, when both variables vanish, the sum is zero.

In a reader for this example, link the descriptions of each square estimate and the final assembly to their child nodes. For a scientific work, apply the same writing standard while retaining that work's actual setting and hypotheses.

The better version states each child's job and the assembly logic. Details such as the sign cases can appear later, after the reader knows what they establish.

## Draw dependencies from the argument

In this example, the estimate for x² and the estimate for y² supply separate inputs to the final result. Neither estimate follows from the other. Show them as parallel inputs joined before the final assembly, with a label saying that both are required. Do not connect them into a sequence just because the text introduces x before y.

If an enclosing block groups the two estimates, its summary must explain why both are needed; the block expresses containment, while arrows express prerequisites. Keep the real-number assumption and the reasoning about equality explicit in the final inference. Arrows between the displayed modules do not replace assumptions or reasoning.

## Keep one level of detail at a time

An accurate top-level overview can still fail if it expands every multiplication rule and sign case before stating what the square estimates accomplish. Those details belong in the relevant children. Adding several new definitions in the overview does not reduce the reader's burden.

Instead, state the needed interface: for a real number x, its square is nonnegative and is zero only when x is zero. Explain how the nonnegativity and equality condition are used in the final assembly. The child can examine the positive, negative, and zero cases. The parent still has to retain the real-number assumption.

## Define the interface before hiding the implementation

A useful child interface says:

> Given a real number x, the estimate establishes x² ≥ 0, with equality exactly when x = 0. The final assembly will apply this result to the x in the original sum x² + y².

The parent may take that result as given while the child explains the sign cases. It cannot replace it with "apply the usual algebra": the quantity being bounded, its bound, and its equality condition are essential to understanding the parent.

A summary of a quantitative theorem must retain conditions essential to its truth. A schematic explanation can introduce simpler notation or suppress algebraic detail, but must say what is schematic and give the precise scoped claim nearby. A link alone cannot rescue a misleading theorem statement.

## Allocate attention by difficulty for this reader

Routine, when completing a square is familiar:

> For any real number x, completing the square rewrites x² − 2x + 3 as (x − 1)² + 2. The squared term is nonnegative, so the expression is at least 2, with equality at x = 1.

The algebra can live in a short leaf when it is routine for the intended reader. In a more complicated work, explain any constraint that prevents the usual square completion and the adapted argument; a standard method's name does not make every application routine.

## Stop at a natural leaf

- A single estimate with a stated input, six connected equations, and an explanation of where each inequality comes from is often one leaf.
- A two-page passage that constructs a new object, proves a separate structure theorem, and applies it in another setting may need decomposition despite its short length.
- A familiar half-page calculation should stay half a page. Do not pad it toward three pages.
- A derivation requiring eight pages of readable explanation should be split around intermediate results. Dividing it into arbitrary page ranges does not create useful interfaces.

## Preserve shared results

If two branches use the same inequality, give its explanation one canonical node. Each use should link to it and state how the local variables meet its hypotheses. Its place in the reading tree is an editorial choice, while its applications can cross branches. Do not duplicate the proof or force every use into the parent-child hierarchy.

## Development references

The architecture borrows immutable sources, maintained explanations, and explicit conventions from the [LLM Wiki pattern](https://github.com/nashsu/llm_wiki). Recursive named claims and expandable subproofs are developed in [Lamport's structured-proof essay](https://lamport.org/pubs/proof.pdf). These are design influences; the skill runs from its local instructions and does not require these tools or services.
