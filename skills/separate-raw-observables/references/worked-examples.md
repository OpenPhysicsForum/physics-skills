# Worked examples

Each example separates layers for a standard analysis. None judges whether the reported conclusions are correct. Statements about what a source does are tied to the cited source.

## 1. Type Ia supernova light curves and luminosity distances

Sources: A. G. Riess et al., "Observational Evidence from Supernovae for an Accelerating Universe and a Cosmological Constant," *Astron. J.* **116**, 1009 (1998), [arXiv:astro-ph/9805201](https://arxiv.org/abs/astro-ph/9805201). S. Perlmutter et al., "Measurements of Ω and Λ from 42 High-Redshift Supernovae," *Astrophys. J.* **517**, 565 (1999), [arXiv:astro-ph/9812133](https://arxiv.org/abs/astro-ph/9812133), [doi:10.1086/307221](https://doi.org/10.1086/307221).

| ID | Quantity | Layer | Notes |
| --- | --- | --- | --- |
| Q1 | CCD images of supernova fields at several epochs and passbands; spectra used for classification | raw | Recorded detector data. |
| Q2 | Photometry calibrated to standard stars; host-galaxy light subtracted; K-corrections between observed and rest-frame passbands | reduction | Riess et al. list photometric calibration and K-corrections among the steps that determine luminosity distances. K-corrections use a Type Ia spectral energy distribution; Riess et al. note that it assumes SNe Ia of a given age have homogeneous spectra, while their colours vary. |
| Q3 | Light-curve shape and colour parameters | reduction | Fitted with empirical light-curve models (Riess et al. use MLCS and a template-fitting method). |
| Q4 | Luminosity distance or distance modulus | interpreted | Uses the luminosity/light-curve shape relation and a colour or extinction correction to standardize peak luminosity. |
| Q5 | Cosmological parameters such as $\Omega_M$, $\Omega_\Lambda$, $q_0$ | interpreted | From fitting distance–redshift relations of a cosmological model to Q4 and the redshifts. |

Chain: Q1 → Q2 → Q3 → Q4 → Q5.

Audit points: a Hubble diagram compares standardized distances, not raw fluxes. Standardization is empirical, calibrated on nearby supernovae; whether the same relation holds for the distant sample is an assumption to record. A comparison between cosmological models at the level of Q5 inherits the standardization choices in Q4.

## 2. Cosmic chronometers and $H(z)$

Sources: R. Jimenez and A. Loeb, "Constraining Cosmological Parameters Based on Relative Galaxy Ages," *Astrophys. J.* **573**, 37 (2002), [arXiv:astro-ph/0106145](https://arxiv.org/abs/astro-ph/0106145). M. Moresco, "Addressing the Hubble Tension with Cosmic Chronometers," in *The Hubble Constant Tension*, Springer Series in Astrophysics and Cosmology (2024), [arXiv:2307.09501](https://arxiv.org/abs/2307.09501).

| ID | Quantity | Layer | Notes |
| --- | --- | --- | --- |
| Q1 | Galaxy spectra and spectroscopic redshifts | raw | Line positions are recorded; identifying the lines uses atomic physics. Treating the redshift as a recession velocity or expansion factor would be interpreted. |
| Q2 | Selection of passively evolving galaxies; measurement of the 4000 Å break index $D4000$ | reduction | Jimenez and Loeb require galaxies that evolve passively on timescales much longer than their age difference. |
| Q3 | Difference in $D4000$ between redshift bins | reduction | Moresco describes $dD4000$ as purely observational, carrying the statistical errors. |
| Q4 | Differential age $dt$ | interpreted | Converted from $dD4000$ with a calibration factor $A$ that depends on metallicity and star formation history and is obtained from stellar population synthesis models. |
| Q5 | $H(z) = -\frac{1}{1+z}\frac{dz}{dt}$ | interpreted | Moresco states that the method assumes a Friedmann–Lemaître–Robertson–Walker metric, and that the systematic covariance includes the stellar population synthesis model, stellar library, initial mass function, and star formation history. |

Chain: Q1 → Q2 → Q3 → Q4 → Q5.

Audit points: "cosmology-independent" in this literature means independent of an assumed expansion history. It does not mean free of astrophysical modelling: Q4 depends on stellar population synthesis. Record which sense is meant before comparing models.

## 3. Weak-lensing shear and inferred mass

Source: M. Bartelmann and P. Schneider, "Weak Gravitational Lensing," *Phys. Rept.* **340**, 291 (2001), [arXiv:astro-ph/9912508](https://arxiv.org/abs/astro-ph/9912508).

| ID | Quantity | Layer | Notes |
| --- | --- | --- | --- |
| Q1 | Images of background galaxies | raw | |
| Q2 | Galaxy ellipticities after correcting for the point spread function and atmospheric seeing | reduction | Bartelmann and Schneider note that seeing affects the observed ellipticities. |
| Q3 | Shear estimate | reduction | Borderline: a statistical average of corrected shapes, with no density or distance model yet. The average over many galaxies assumes that intrinsic ellipticities are randomly oriented; selection or alignment effects violate this. |
| Q4 | Surface mass density or halo mass | interpreted | Conversion uses the critical surface mass density, which depends on lens and source redshifts through angular-diameter distances, and often a density profile for the lens. Source redshifts are often photometric estimates. |

Chain: Q1 → Q2 → Q3 → Q4.

Audit points: lensing maps are often described as direct mass maps. At the level of Q2 the data are shapes. The mass in Q4 depends on distance ratios, which in the standard analysis are computed in a cosmological model, and on profile assumptions when a parametric mass is quoted.

## 4. Lunar laser ranging and equivalence-principle tests

Sources: J. G. Williams, S. G. Turyshev, and D. H. Boggs, "Lunar Laser Ranging Tests of the Equivalence Principle," *Class. Quantum Grav.* **29**, 184004 (2012), [arXiv:1203.2150](https://arxiv.org/abs/1203.2150). T. W. Murphy, "Lunar laser ranging: the millimeter challenge," *Rep. Prog. Phys.* **76**, 076901 (2013), [arXiv:1309.6294](https://arxiv.org/abs/1309.6294).

| ID | Quantity | Layer | Notes |
| --- | --- | --- | --- |
| Q1 | Photon arrival times at the detector after a laser firing | raw | |
| Q2 | Normal points: round-trip flight times from combining photon returns over minutes to tens of minutes, with pressure, temperature, and humidity | reduction | As described by Williams et al. |
| Q3 | Modelled range, including atmospheric delay, station and reflector positions, Earth and Moon rotation and orientation, tides, and lunar interior | interpreted | Borderline: it includes station- and atmosphere-level corrections, but the predicted range comes from a dynamical model of the Earth–Moon–Sun system. That model includes many fitted parameters besides the effect under test. |
| Q4 | Equivalence-principle parameter, such as the difference in gravitational-to-inertial mass ratios of Earth and Moon | interpreted | Fitted together with the Newtonian parameters of Q3. Williams et al. report $(-0.8 \pm 1.3)\times 10^{-13}$ for this difference. |

Chain: Q1 → Q2 → Q3 → Q4.

Audit points: the bound is a fit parameter of a joint model, not a directly recorded quantity. When auditing such a bound, list the model ingredients in Q3 and check whether any of them could absorb or mimic the signal under test. The same separation applies to pulsar timing, where pulse arrival times are reduced with clock, dispersion, and solar-system corrections before a timing model yields masses or an orbital-period derivative.

Related check for baryon acoustic oscillations: DESI reports that BAO analyses usually assume a fiducial cosmology to convert tracer angular positions and redshifts to comoving coordinates, while stating that the resulting distance measurements remain independent of that choice at leading order, unless the assumed fiducial model differs significantly from the model to be tested or from the true one (DESI Collaboration, "DESI 2024 VI: Cosmological Constraints from the Measurements of Baryon Acoustic Oscillations," *JCAP* **02** (2025) 021, [arXiv:2404.03002](https://arxiv.org/abs/2404.03002)). The BAO observables are the transverse comoving distance and the Hubble distance relative to the sound horizon, $D_M(z)/r_d$ and $D_H(z)/r_d$, or their combination. Turning these ratios into physical distances or a value of $H_0$ needs a separate calibration of the sound horizon $r_d$, for example from Big Bang nucleosynthesis or the CMB; DESI notes that BAO alone constrains the product $H_0 r_d$. Record the fiducial choice and the $r_d$ calibration as separate assumptions, with the stated limit of each.
