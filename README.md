# Exact 1/3–2/3: reproducibility and Lean regressions

## GitHub replay

Pinned commit: `c7340912f59fb6aca072f763a61dbf4a05d02a4f`.

A clean checkout stops before any mathematics:

    ValueError: SHA-256 mismatch for README.txt

Of 101 entries in the public SHA-256 manifest, only `README.txt` does not match. The patch updates the README's root commands and recomputes that one entry. No checker, score, or certificate data is changed. To apply this locally at the pinned commit:

    git apply --check README_replay_fix.patch
    git apply README_replay_fix.patch
    sha256sum -c SHA256SUMS.txt
    python3 replay.py

Quick mode passed after the patch, restoring 99 files and producing all four expected row sets. Quick mode does not run the polynomial inequalities.

The optional exact path-sum test agreed with the production polynomial at 10,923 deadline assignments.

## Lean 4.24.0, core only

    export LEAN_PATH=.
    lean -o Neighbor.olean Neighbor.lean
    lean SignedDeadline.lean

Both compile without `sorry`, custom axioms, or `native_decide`.

`Neighbor.lean` verifies the integer inequality used to pay for negative Newton coefficients, including both adjacent-binomial identities, and checks that the two integer payment budgets imply domination pointwise. It also proves the Pascal split and a terminal positivity check for a polynomial slice. It does not need to model the C++ heuristic that chooses the payments.

`SignedDeadline.lean` is for the §13.4 worked row, in the family with deadline zero for every named label except 10 and deadline z for label 10. It uses a finite enumeration with `decide` and proves positivity for every nonnegative integer z. Its signed binomial polynomial is

    4886964160 - 963504160 z + 8909280000 choose(z,2).

At offset zero all 520 named orders are possible. At any positive offset, label 10 must be last; there are 230 orders on the first nine labels. The latter signed score is affine in the offset. Lean verifies the polynomial identity and proves positivity both by first differences and by an explicit neighbor payment. This regression is standalone: connecting it to the existing poset fiber theorem, all mixed deadlines, row coverage, and the analytic estimates remains to be done.
