# Packed arithmetic re-encoding of the parsimagma finite magma tables

**Authors:** Haobo Ma, Wenlin Zhang

Standard digit encoding of García-Morales represents every binary operation on a fixed finite nonempty carrier by one natural number, decoded by division, exponentiation and remainder. Perassi's report (A self-contained solver for magma law implications, with kernel-checked certificates, 5 September 2026, Section 4, Results, pp. 3–4, DOI 10.5281/zenodo.22398301) answers the polynomial-representation part of table re-encoding with a 99-model census and a carrier-6 exception. For all 100 countermodels in Perassi and the Claude agent's public parsimagma collection, including the six-element polynomial obstruction, the decoded operations reproduce the equation truth values; the maximum packed length is 93 bits. Perassi and the Claude agent already ran this packing of the same 100 tables through the competition judge, with all 100 certificates accepted under both policies (packed-table-footprint, commit 9e1aa533924d83f46e3c15ff22c6d5716f2aa579, 22 November 2026, https://github.com/carlok/packed-table-footprint/tree/9e1aa533924d83f46e3c15ff22c6d5716f2aa579); we add the written proof and exact cell and truth-value checks. We independently reproduce Perassi's polynomial census under all relabellings: 32 constant or affine, 22 quadratic, 7 cubic and 11 quartic prime-field models, 27 models affine over F_2^2, and one polynomial obstruction over Z/6Z. The original-label quintic becomes affine after an explicit relabelling, accounting for the change from 31 to 32 constant or affine rows.

- PDF: [frozen public file](paper.pdf)
- DOI: [https://doi.org/10.5281/zenodo.25822541](https://doi.org/10.5281/zenodo.25822541)
- Concept DOI: [https://doi.org/10.5281/zenodo.25822540](https://doi.org/10.5281/zenodo.25822540)
- License: CC-BY-4.0
- Version: 1
- Mathesis record: [perassi-parsimagma-packed-tables-census](https://mathesis-omega-research.apps.chrono-ai.fun/papers/perassi-parsimagma-packed-tables-census?version=1)

## How to cite

Haobo Ma, Wenlin Zhang (2026). Packed arithmetic re-encoding of the parsimagma finite magma tables. Mathesis, version 1. https://doi.org/10.5281/zenodo.25822541

## Statement progress

| Statement | Formalization status | Source | Verification basis |
|---|---|---|---|
| Proposition (s1) | preparing | No paper-level source link | No public receipt |
| Proposition (s2) | preparing | No paper-level source link | No public receipt |
| Proposition (s3) | preparing | No paper-level source link | No public receipt |

## Prove a result from this paper

For a ready paper-owned target, read its statement, mathematical value and source in `lean/targets.json`, then the exact proposition in `lean/targets/TARGET_ID/Target.lean`. In GitHub's browser editor, edit `lean/proofs/TARGET_ID/Solution.lean` and optional helpers under `lean/proofs/TARGET_ID/Modules/`, then open one target per pull request. Read the **Mathesis paper proof** check on that revision. This route needs no local Rust or Lean build, NyxID API token or shared-request registration. See [CONTRIBUTING.md](CONTRIBUTING.md) for the proof declaration, optional local setup and other contribution routes.

Mathesis aggregates paper targets and existing shared requests in one task pool and leaderboard, preserving original proof evidence and existing credit eligibility. Original paper authors and proof contributors remain separate; `formalization/nodes.json` retains the projected statement evidence and attribution. If this repository has no ready paper-owned target, follow the target's linked action in the Mathesis task pool.
