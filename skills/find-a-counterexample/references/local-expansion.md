# Local expansion

## Claim and conventions

With mass $m>0$, Euclidean momentum magnitude $p=|\mathbf p|$, and measure $d^3k/(2\pi)^3$, define the absolutely convergent integral

$$
B(p,m)=\int_{\mathbb R^3}\frac{d^3k}{(2\pi)^3}\,
\frac{1}{(k^2+m^2)((k+\mathbf p)^2+m^2)}.
$$

The dimensionless function $F(q)=mB(p,m)$, where $q=p/m$, is

$$
F(q)=\frac{\arctan(q/2)}{4\pi q}\quad(q>0),
\qquad F(0)=\frac{1}{8\pi}.
$$

This is a Euclidean identity in $d=3$ with real $m>0$; no massless, Lorentzian, or dimensional-continuation claim is made.

## Feynman-parameter route

Use $1/(AB)=\int_0^1 [xA+(1-x)B]^{-2}\,dx$ and shift the loop momentum. For $M^2=m^2+x(1-x)p^2$, the shifted radial integral is

$$
\frac{1}{2\pi^2}\int_0^\infty \frac{k^2\,dk}{(k^2+M^2)^2}
=\frac{1}{8\pi M}.
$$

The equality follows from $k=M\tan\theta$ and $\int_0^{\pi/2}\sin^2\theta\,d\theta=\pi/4$. Thus

$$
B(p,m)=\frac{1}{8\pi}\int_0^1\frac{dx}{\sqrt{m^2+x(1-x)p^2}}
=\frac{1}{4\pi p}\arctan\!\left(\frac{p}{2m}\right).
$$

For the last step, $u=2x-1$ reduces the parameter integral to $\int_0^1 du/[m^2+(p^2/4)(1-u^2)]^{1/2}$. For $m>0$ the resulting principal arcsine equals $\arctan(p/2m)$.

## Zero-momentum limit

Set $p=0$ in the original momentum integral. The denominators coincide. The radial integral above with $M=m$ gives $B(0,m)=1/(8\pi m)$, matching the $p\to 0$ limit of the claimed closed form.

## Normalization and expansion

Dividing by $B(0,m)$ gives $R(q)=\arctan(q/2)/(q/2)$ for $q>0$, with $R(0)=1$.

Expanding $\arctan z=z-z^3/3+O(z^5)$ near $z=0$ gives $R(q)=1-q^2/12+O(q^4)$. The expansion is controlled by $p/m\ll1$, equivalently by large mass at fixed momentum.

## Separated-point kernel

For a source coupled to the square of a Gaussian heavy scalar, the induced quadratic source term is proportional to the bubble. Here $K$ denotes the loop kernel with the overall source prefactor stripped off, not the full quadratic source term.

Interpret $K(x)=\int d^3p\,e^{i\mathbf p\cdot\mathbf x}B(p,m)/(2\pi)^3$ as a distributional inverse Fourier transform, or insert $e^{-\epsilon p}$ and take $\epsilon\downarrow0$. A sharp radial cutoff leaves an oscillatory term for $r>0$ because $pB(p,m)\to1/8$.

The bubble is the convolution of two massive propagators in momentum space. Its position-space transform is the square of the Euclidean Yukawa propagator $G_m(r)=e^{-mr}/(4\pi r)$:

$$
K(r)=G_m(r)^2=\frac{e^{-2mr}}{16\pi^2r^2},\qquad r=|\mathbf x|>0.
$$

In contrast, $(p^2)^n$ maps to $(-\nabla^2)^n\delta^{(3)}(x)$, so every finite truncation is supported only at contact. For two nonnegative, nonzero smooth sources of disjoint compact support, the bilinear defined by $K$ is positive and the contact terms give no cross term.

At fixed $r>0$ the heavy mass suppresses the exact tail as $e^{-2mr}$, beyond any finite power in $1/m$. The finite truncation omits this tail altogether. It remains a low-momentum approximation, not a pointwise approximation to the exact separated-point kernel.

## Check a candidate

The checker tests exact equality with a finite local truncation, not an approximation error bound. From the skill directory, run `python3 scripts/bubble_probe.py check --mr="$MR"` with the candidate's finite rational $mr$. It checks $mr>0$ and an optional inclusive nonnegative lower bound (`--min-mr="$MIN_MR"`), then gives the exact exponent for an admissible candidate. Verify any other domain conditions separately.

To write the worked witness as Markdown and JSON, run `python3 scripts/bubble_probe.py demo --out "$OUT"` with a new directory outside the checkout. Without shell access, verify candidates using the derivation above and do not claim a script run.

To test the checker, run `python3 -m unittest discover -s tests` from the skill directory.
