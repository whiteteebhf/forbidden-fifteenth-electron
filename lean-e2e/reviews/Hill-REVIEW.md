# H⁻ proof review

**The result is one normalized spin singlet below −1/2 Ha and no second state there.** The theorem [Coulomb.hill](smoke/HillTheorem.lean#L60) has the closed type [Coulomb.Hill](smoke/Spec.lean#L64). It has no parameters or assumptions. This is the first milestone. Lines 71 to 86 in the same file define separate open molecular goals.

## Read the statement

Review [lines 14 to 69](smoke/Spec.lean#L14). They define the space, weak derivatives, energy form, associated operator, singlet and theorem.

1. Each of the four spin strings has a complex L² wavefunction on two copies of Euclidean three-space. The inner product adds the four contributions. A simultaneous swap of positions and spin changes the sign.
2. The test identity defines each weak Cartesian derivative. All derivatives and the Coulomb multiplier times the state lie in L². [Hardy and its domain consequence](smoke/FormBounds.lean) show that the multiplier condition is automatic. [The core theorem](smoke/ClosedForm.lean) justifies smooth approximation.
3. There is one stationary proton at the origin. Kinetic energy has coefficient 1/2. Pair repulsion occurs once. Each electron feels the full attraction. The output of the Hamiltonian is an antisymmetric L² vector representing the form against every test in its domain. [The adjoint identity](smoke/Hamiltonian.lean#L74) and [the spectral infimum theorem](smoke/SpectralBottom.lean#L80) justify this interpretation.
4. The theorem requires binding, attainment, the singlet relations, and the form lower bound on the full orthogonal complement. Every nonzero eigenvector below threshold has the ground energy and is proportional to that one vector. [A separate consequence](smoke/HillSpectrum.lean) excludes all other spectrum below threshold. It uses the definition of bounded inverse in [Resolvent](smoke/Resolvent.lean#L11).

## Check on Apple Silicon

Run from the directory containing this file. The setup uses a private compiler and binary Mathlib imports. On the original machine it has already run. The compressed proof is in the review archive and the working directory.

```bash
bash setup.sh
bash definition-recheck.sh --compressed
bash rebuild-hill.sh
```

[The first check](definition-recheck.sh) compiles the specification alone. It exports the definition and all its dependencies, then compares those 186,371,306 bytes with the beginning of the supplied proof. It checks the full uncompressed proof hash and asks a fresh Lean kernel to check the whole proof. [This run](logs/definition-recheck.log) took 84.22 s for kernel replay.

[The second check](rebuild-hill.sh) starts with an empty local object directory. It compiles [105 source modules](audit/hill-modules.txt), checks the exact theorem type, prints its axioms and exports just the root with its dependencies. It checks the same full proof hash and reruns the kernel. Neither check calls Python, Arb, a project executable or a numerical oracle. Both use Lean 4.37.1. The second check also works without the compressed proof.

The expected uncompressed SHA-256 is `823de853a913272691b06e56eb9529f7fa9a98e256bf6b380de98fd655ff62d6`. The [axioms](logs/verified/Hill.roots.log) are exactly `propext`, `Classical.choice` and `Quot.sound`. The proof hash is for identity. Mathematical validity comes from checking the terms and reviewing the definitions. This procedure uses the standard Lean kernel twice. It is not an independent implementation of type theory.

For a quick countercheck, see [the rejection log](logs/hill-negative.log). Removing the threshold argument changes the type to an implication. The kernel caught the missing hypothesis at the final declaration.
