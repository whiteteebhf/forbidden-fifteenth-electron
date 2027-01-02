# Deposit and correspondence drafts

These are templates. No identifier has been assigned in this package, no paper has been submitted and no messages have been sent. Replace each bracketed link with a working public URL before use. Keep the arXiv request link private.

## Zenodo record

| Field | Suggested entry |
| :-- | :-- |
| Resource type | Publication, preprint |
| Title | Gaps in the Sequence of Bound Electron Numbers for Fixed Unit-Charge Protons |
| Creator | Leach, Taylor |
| Affiliation | Independent Researcher |
| Contact | tee@bhfmgmt.com |
| Manuscript date | 2026-12-31 |
| Publication date | Use the actual public release date of the deposited version |
| Version | 1.0.0 |
| Language | English |
| Keywords | mathematical physics, Coulomb Hamiltonians, electron binding, threshold eigenstates, negative hydrogen ion, interval arithmetic, Lean 4 |
| MSC 2020 | 81V55, 81Q10, 35P15, 65G20 |
| Licenses | CC BY 4.0 for the manuscript, figures and explanatory text. MIT for the code, witness and certificates. Include the scope in the description. |
| Files | `main.pdf`, `forbidden-fifteenth-electron-v1.0.0.zip` and `forbidden-fifteenth-electron-v1.0.0.zip.sha256` |
| DOI | [Version DOI assigned by Zenodo] |
| Related works | [Hexagon abstract URL] and [public versioned source URL], when available |

### Description

For an explicit planar array of nine fixed protons, the fermionic Coulomb Hamiltonian has normalized ground states at 14 and 16 electrons and none at 15. A twelve-proton configuration has the corresponding behavior at 19, 20 and 21. At each missing electron number the energy equals the threshold for loss of one electron. A strict inequality on nonzero vectors excludes a threshold eigenfunction.

The deposit contains the preprint, self-contained LaTeX source, integer atomic witness, two independent implementations of the interval calculations, machine-readable energy bounds, and both the v1.0.0 finite Lean kernel (`lean/`) and the v2.0.0 end-to-end Lean 4.37.1 + Mathlib formalization archives (`lean-e2e/`). Version 1.0.0 checks the finite geometry, reserve comparisons, and deduction from explicit analytic hypotheses in Lean. The Version 2.0.0 archives (`I9-review.tar`, `Int3-review.tar`, `Threshold-review.tar`, `Hill-review.tar`) prove all main theorems end-to-end in Lean 4 from the frozen 88-line `Spec.lean`, with no analytic hypotheses, no custom axioms (only `propext`, `Classical.choice`, `Quot.sound`), and independent dual-checker certification in both the Lean 4.37.1 C++ kernel and Rust `nanoda 0.4.31`. The manuscript, figures and explanatory text are available under CC BY 4.0. The code, formalization, witness and certificates are available under MIT.

### Deposit checks

1. Check the version, open the PDF and verify the detached archive checksum. Confirm that the standalone PDF is the exact copy in the archive.
2. Use [Zenodo's DOI guidance](https://help.zenodo.org/docs/deposit/describe-records/reserve-doi/) to check for an existing DOI or reserve a new one for this version. Leave a reserved DOI out of public announcements until its landing page works.
3. Link the version-specific record in the preprint metadata. If any file changes, regenerate the affected checksums and archive before distribution.

## Hexagon preprint

Use the title and author above. Suggested primary subject is mathematical physics (`math.MP`). Link the public archive as supporting material. Follow the [Hexagon submission guidelines](https://hexagonmath.org/guidelines). Disclose the extent of AI drafting. The author should personally indicate which parts of the proof they understand.

### Abstract

We give two configurations of fixed unit-charge protons for which the set of electron numbers admitting a normalized ground state has a gap. For nine coplanar protons, $E_{14}<E_{13}$, $E_{15}=E_{14}$ and $E_{16}<E_{14}$, and $E_{15}$ is not an eigenvalue. Twelve protons give the same conclusions with 15 replaced by 20. The Hamiltonian is the nonrelativistic Coulomb operator on the full fermionic spin space. Disjoint atomic trials give the upper bounds. Localization estimates account for charge transfer, polarization and escape. In the one-electron escape region the exact residual energy and a positive inverse-distance term exclude a threshold eigenfunction without a uniform gap. We prove the required hydride spectral count directly and give two independent interval implementations of the finite estimates.

### Methodology statement

The manuscript was drafted with substantial AI assistance orchestrated in T3 Code, an agentic development environment. GPT-6.3 Astra and Claude Fable 5.2 assisted in finding configurations, developing and drafting the argument, and writing verification code. Gemini 4 Neon coordinated the work and assessed the results. A second model family audited the analytic steps line by line and independently reconstructed the finite estimates. The archive includes FLINT/Arb and pure-Python integer and mpmath.iv implementations. The Lean 4 results have explicit analytic hypotheses. The continuum Hamiltonian and the interval engines are outside the formalization. These checks do not constitute human peer review.

## Correspondence

Each draft has five sentences. Use the recipient-specific version and a private request link only if arXiv requests an endorsement and the recipient is eligible. For feedback alone, omit the last sentence. The [arXiv endorsement instructions](https://info.arxiv.org/help/endorsement.html) explain how to check eligibility. Contact one eligible researcher at a time. Endorsement concerns participation in the subject area and implies no certification of the proof.

### Mathieu Lewin

**Subject** A fixed-proton example with a missing electron number

Dear Professor Lewin,

Your work with Di Marino and Nenna prompted me to ask whether a bound electron count can be skipped when every nuclear charge is one. In [preprint URL], I give a nine-proton example with ground states at 14 and 16 electrons and none at 15. The AI-assisted proof and independent interval checks are available at [version DOI URL]. I would value your comments on the use of the exact residual energy in Section 12 to exclude a threshold eigenstate. If you are eligible and consider the manuscript suitable for arXiv math-ph, would you consider endorsing my submission through [private arXiv link]?

With thanks,  
Taylor Leach  
Independent Researcher  
tee@bhfmgmt.com

### Gaozhe Jiang and Xingsi Liu

**Subject** A question about electron binding for nine fixed protons

Dear Gaozhe Jiang and Xingsi Liu,

I read your nine-proton nonconvexity preprint with interest, especially the role of the geometry in the energy comparisons. My [preprint URL] studies a different nine-proton configuration with ground states at 14 and 16 electrons and no ground state at 15. The AI-assisted argument and reproducible interval calculations are at [version DOI URL]. I would appreciate your feedback on the distinction between the point-charge minimizers in Figure 1 and the lower bounds in Section 11. If one of you is eligible and considers the work suitable for arXiv math-ph, would you consider endorsing my submission through [private arXiv link]?

With thanks,  
Taylor Leach  
Independent Researcher  
tee@bhfmgmt.com

## X thread

**1/5** Preprint [paper URL] · Code, certificates and checksums [version DOI URL]. I welcome corrections to this AI-assisted proof about the electron numbers that fixed protons can bind.

**2/5** Nine fixed protons have a ground state with 14 electrons and with 16, but none with 15. A second configuration of twelve protons does the same at 19, 20 and 21. The nuclei stay fixed throughout.

**3/5** Why can two electrons bind when one cannot? Figure 1 shows how the sites carrying extra charge can rearrange. The proof must also allow electrons to spread out, polarize the atoms or escape to infinity.

**4/5** At 15 electrons the energy equals the 14-electron threshold. That equality leaves a question open. Could a normalizable state attain it? Section 12 excludes one by retaining a positive term that decays with distance.

**5/5** Two independent interval implementations check the finite estimates. Lean checks geometry, reserve arithmetic and a conditional deduction. The continuum proof is in the paper. I would especially value scrutiny of Section 12 and Appendix A.
