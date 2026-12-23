# Layers and the separation table

## Layers

| Layer | Include | Typical examples | Watch for |
| --- | --- | --- | --- |
| `raw` | What the instrument recorded, before instrument-specific correction. | Detector counts or fluxes against wavelength or time; pixel positions or sky angles; pulse or photon arrival times; interferometric visibilities; strain time series; spectra. | A "raw" data release may already include calibration. Say which release or product you mean. |
| `reduction` | Corrections and selections that turn recordings into analysis-ready data, usually using instrument, atmosphere, or empirical models. | Detector response and flat-fielding; atmospheric delay or extinction correction; foreground or background subtraction; dispersion-measure correction; point-spread-function correction of shapes; quality cuts; stacking; combining photon returns into normal points. | Reduction can carry physical assumptions, for example a foreground model or a template. Record them. |
| `interpreted` | Quantities computed from reduced data with a physical, astrophysical, or statistical model. | Luminosity distance from standardized supernova light curves; $H(z)$ from differential galaxy ages; halo or cluster mass from lensing with a density profile or distance ratios; component masses or orbital decay from a timing model; equivalence-principle parameters from an ephemeris fit; cosmological parameters from any of these. | Derived does not mean wrong. The question is which assumptions the value depends on. |

Borderline cases:

- **Redshift** from identified spectral lines is close to raw: line positions are recorded, and the identification uses atomic physics. Calling it a recession velocity or an expansion factor is interpreted.
- **Compressed data products** such as a binned power spectrum, a correlation function, or a set of normal points are reduction, unless the compression used a fiducial physical model to define its coordinates or weights. If it did, record that model.
- **Simulation-calibrated corrections** are reduction when they correct the instrument, and interpreted when they correct for a physical population, such as a selection bias estimated from simulated sources.
- **Statistical fits** are interpreted when the fitted function or likelihood encodes a physical model, even if the fit itself is routine.

## Inference chain

Write the chain as ordered steps from raw data to the stated conclusion. For each step give:

1. Inputs (earlier quantities).
2. The operation (calibration, correction, fit, conversion).
3. Assumptions or priors added, each marked **stated** or **unstated** in the source.
4. Flags, if any: `circularity`, `unstated-prior`, `prior-sensitivity`.

Circularity test: would the derived quantity change if the theory assumed in deriving it were replaced by the theory being tested? If yes, and the comparison treats that derived quantity as independent evidence without recomputing it consistently under each theory or accounting for the dependence, flag circularity and name both theories. Shared or consistently recomputed assumptions are model dependence, not circularity.

Prior sensitivity also covers degeneracy: a parameter fitted jointly with the quantity of interest can absorb changes in an assumption. Record co-fitted nuisance parameters that are degenerate with the reported value.

Prior sensitivity: name the assumption and the direction or size of the change only when a source or a calculation supports it. Otherwise list it as untested.

## Observable–Model Separation Table

One row per quantity:

| ID | Quantity | Layer | Obtained from | Assumptions or priors | Stated in source? | Flags |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 | … | raw / reduction / interpreted | IDs of inputs, or "instrument" | … | yes / no / partial / n.a. | … |

Use `partial` in "Stated in source?" when the source reports some but not all of the assumptions listed for that quantity. Use `n.a.` only when the row lists no assumptions.

After the table give:

- **Claim audited:** quoted, with source.
- **Inference chain:** the ordered steps.
- **Verdict:** `raw-observable` if the conclusion follows from raw or reduced data without relying on physical-model assumptions; `model-dependent` if it relies on at least one physical-model assumption (in an `interpreted` quantity or a `reduction` step); `inconclusive` if a needed source, product definition, or assumption could not be checked.
- **Scope:** the assumptions the verdict depends on (noting which are shared across compared models and which are under test), what remains valid under other assumptions, and anything not checked.

## JSON form for the checker

```json
{
  "claim": "Quoted claim and the conclusion drawn from it.",
  "source": "Citation or file.",
  "quantities": [
    {"id": "Q1", "quantity": "…", "layer": "raw", "obtained_from": [], "assumptions": [], "stated_in_source": "n.a.", "flags": []},
    {"id": "Q2", "quantity": "…", "layer": "interpreted", "obtained_from": ["Q1"], "assumptions": ["…"], "stated_in_source": "yes", "flags": ["prior-sensitivity"]}
  ],
  "verdict": {"level": "model-dependent", "basis": "Which assumptions the conclusion depends on.", "depends_on": ["Q2"]}
}
```

Field notes:

- `verdict.depends_on` lists the IDs of the quantities the verdict rests on. Give it for `raw-observable` and `model-dependent` verdicts. If it is missing or empty, the checker warns and checks every quantity instead.
- `obtained_from` and `verdict.depends_on` must be lists of ID strings. IDs must be unique; on a duplicate, the checker keeps the first definition.
- A quantity that lists assumptions should say whether the source states them (`yes`, `no`, or `partial`).
