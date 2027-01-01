# Packed arithmetic re-encoding of the parsimagma finite magma tables

This note gives exact quotient-and-remainder decoding of every binary operation
on a fixed finite nonempty carrier. It independently reproduces Perassi’s polynomial census, minimizing degree over
all relabellings, for the
100 false-verdict tables in the public parsimagma certificate collection at
commit `2e53f040e648432f47e29b33f3547395b87bd367`.

Perassi, *A self-contained solver for magma law implications, with kernel-checked
certificates* (5 September 2026), Section 4 “Results”, already reports the census
and the six-element Chinese-remainder exception:
https://doi.org/10.5281/zenodo.22398301 (concept DOI
https://doi.org/10.5281/zenodo.22214743).
Standard digit encoding gives a packed arithmetic representation of all 100
tables, including the six-element exception. Perassi and the Claude agent already ran this packing of the same 100 tables through the competition judge, with all 100 certificates accepted under both policies (packed-table-footprint, commit 9e1aa533924d83f46e3c15ff22c6d5716f2aa579, 22 November 2026, https://github.com/carlok/packed-table-footprint/tree/9e1aa533924d83f46e3c15ff22c6d5716f2aa579); we add the written proof and exact cell and truth-value checks. Judge allow-list and certificate-size acceptance are not measured by these computations.

## Mathematical coverage

Proposition 1 proves the decoding formula, including the singleton carrier.
The subsequent term induction preserves equation truth values and implications.
Proposition 2 gives the five-element affine coordinates `[0, 1, 3, 4, 2]` and
operation `3u + 3v` modulo 5. Proposition 3 proves the six-element polynomial
obstruction by congruence compatibility. The generic finite-function encoding is present in Mathlib as
`finFunctionFinEquiv`, at the pinned source linked in the note. Its application
to binary tables and term identities is given as a written argument here. The
exceptional-table claims have written proofs, and the census has exact finite
checks.

The six disjoint census categories have counts 32, 22, 7, 11, 27 and 1:
constant or affine over a prime field; minimum prime-field total degree 2, 3
and 4; affine over the vector space F_2^2 and not affine over Z/4Z; and not
polynomial over Z/6Z under any relabelling. F_2^2 denotes a vector space, with
arbitrary binary 2-by-2 linear maps in its affine operations.

The sole prime-field row whose degree changes is `order5_normal_0003`.
Its original-label reduced polynomial has degree five (degree-five part
u^2 v^3 + u^3 v^2), while labels `[0, 1, 3, 4, 2]` give `3u + 3v` modulo 5.
Thus Perassi’s original-label split of 31 constant or affine rows and one
quintic is reproduced; minimizing over relabellings gives 32 constant or affine
rows and no quintic. All other prime-field row degrees agree.

## Reproduce the computations

Python 3.9 or later, with its standard library, suffices. In this directory:

```sh
python3 verify.py --input countermodels.json --output checks.json
python3 crosscheck.py
```

`verify.py` checks all 917 cells, evaluates both equations on every assignment
in both representations (15,764 equation assignments), and carries out all
relabelling searches. The maximum packed integer length is 93 bits.
`crosscheck.py` reads the regenerated `checks.json` and confirms the packed
digits by repeated division, prime-field degrees by mixed forward differences,
four-element vector and cyclic affine identities, the explicit five-element
coordinates, and the ten balanced partitions of the six-element carrier.
It does not re-evaluate the equations.

The exact output of `crosscheck.py` is:

```json
{"classification": {"binary_vector_affine": 27, "constant_or_affine": 32, "degree_2": 22, "degree_3": 7, "degree_4": 11, "not_polynomial_mod_6_under_any_relabelling": 1}, "crosschecked_countermodels": 100, "method": "forward differences, direct affine identities, repeated divmod, balanced partitions"}
```

The SHA-256 of regenerated `checks.json` is
`d93f8a88463e12192824122e063166180a0d04bc2bffc5a4ea06370dcd3774ba`.
That detailed output is regenerated rather than included. Packed integers in
it use hexadecimal notation.

## Build the note

Use Tectonic 0.17.0:

```sh
tectonic note.tex
```

Alternatively, use pdfLaTeX from a current TeX distribution with Latin Modern,
AMS packages, booktabs, array, geometry, hyperref and xurl installed:

```sh
pdflatex -interaction=nonstopmode -halt-on-error note.tex
pdflatex -interaction=nonstopmode -halt-on-error note.tex
```

The bibliography is included in `note.tex`; a BibTeX pass is unnecessary.

Packed-table lookup is also described in Ma, Zhang and Cázares,
*A Certificate-Producing Cascade for Equational Implication: The SAIR EQT2
Stage 2 Solver*, arXiv:2609.00706v1 (1 September 2026), Section 3.5, printed
p. 5: https://arxiv.org/abs/2609.00706v1. The note gives the explicit decoding
proof and an independent reproduction of Perassi’s census for the specified collection.

The general decoder is standard arithmetic background: see V. García-Morales,
*Digital calculus: Cellular automata dynamics in closed form*,
arXiv:1505.02543v2 (31 July 2015), equations (10) and (24), and
Vladimir García Morales, *Digital Finite Group Theory*, arXiv:2611.03074v2
(14 December 2026), Theorem 1.7 and Definition 2.11. The latter also gives
term composition and identity testing in Propositions 2.28 and 2.30.
The same packing formula is implemented by Perassi and the Claude agent in
`packed-table-footprint`, commit `9e1aa533924d83f46e3c15ff22c6d5716f2aa579`,
`judge_run.py`, function `encode`:
https://github.com/carlok/packed-table-footprint/tree/9e1aa533924d83f46e3c15ff22c6d5716f2aa579

## Source and licensing

The tables and equations are from Carlo Perassi and the Claude agent's public
parsimagma collection:

https://github.com/carlok/parsimagma/blob/2e53f040e648432f47e29b33f3547395b87bd367/dist/solo/certificates/sprint12-certificates.json

`countermodels.json` contains every false-verdict row, preserving source order,
identifiers, equations and table entries. The data retain their Apache-2.0
licence and attribution; see `LICENSE-parsimagma.txt` and
`NOTICE-parsimagma.txt`. The original note, exposition and programs by Haobo Ma
and Wenlin Zhang use CC BY 4.0, as specified in `metadata.json`.
