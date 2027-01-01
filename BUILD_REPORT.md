# Stage 1 build and verification report

**Gaps in the Sequence of Bound Electron Numbers for Fixed Unit-Charge Protons**  
Taylor Leach · Independent Researcher · December 31, 2026 · Version 1.0.0

The publication package builds locally. Both interval suites passed, every signed molecular reserve agrees with the earlier certified value, and Lean accepted all fourteen named proofs without axiom dependencies. The conclusions concern the nonrelativistic spin-$1/2$ problem with the nuclei held fixed. The manuscript supplies the continuum argument. The formal deduction takes its analytic assumptions as explicit parameters.

## Six referee items

| Item | Change and check |
| :-- | :-- |
| MINOR-1 | Appendix A.4, (A5), and [`check_trace_bin`](verifiers/arb/spectrum.py) use the same rational endpoint test. The affine minorant has one weak sign on 14,336 of 14,336 bins. The code also verifies that the factored Arb upper endpoint dominates the rational bound in every bin. Only `trace_on_square_upper` is serialized for this trace. |
| MINOR-2 | Section 2.4 and the end of Appendix A display the symmetric-singlet and antisymmetric-triplet decomposition. Spatial rank one gives a single spin state. |
| MINOR-3 | Section 2.2 proves the fixed-nuclei threshold directly. The literature comparison gives Lewin's Theorem 2.1, Remark 2.6 and Example 2.7, Teschl's Theorem 11.2 and Simon's Theorem 11.8. The Caltech host is corrected. The unverified Reed and Simon locator is absent. |
| MINOR-4 | Section 2.4 derives the count from Appendix A. Both Hill papers are credited by DOI. The text explains the implication for the prediction of Turbiner and coauthors at infinite nuclear mass. No mirror or unverified internal Hill reference is used. |
| MINOR-5 | Table 1 and scoped symbols distinguish the shell count, energy bounds, affinity, outer switch, residual weight, interaction multipliers and radial kernels. Appendix A uses a separate symbol for the spatial operator. |
| MINOR-6 | The caption of Table 3 in Section 3.5 states explicitly that Int3 uses only the second moment. The fourth moment and squared total dipole are used for I9 alone. |

The primary texts locate the comparison results in [Lewin](https://arxiv.org/pdf/1009.2836), [Teschl](https://www.mat.univie.ac.at/~gerald/ftp/book-schroe/schroe.pdf) and [Simon](https://math.caltech.edu/SimonPapers/R62.pdf). The [Turbiner, Lopez Vieyra and Olivares Pilón preprint](https://arxiv.org/pdf/1506.07403) describes the second singlet as a prediction. The Hill citations identify the [short paper](https://doi.org/10.1103/PhysRevLett.38.643) and [full paper](https://doi.org/10.1063/1.523241) by DOI. No step requires access to the bodies of those two articles.

## Paper

The [source](paper/main.tex) includes the two TikZ figures and the bibliography. Tectonic 0.17.0 compiled it with `SOURCE_DATE_EPOCH=1798718400` in two clean directories. The PDF and LaTeX log matched byte for byte in this environment. PDF reproducibility on another machine also depends on the engine and TeX bundle.

| Inspection | Result |
| :-- | :-- |
| PDF | 34 US Letter pages, 307,011 bytes |
| Tectonic | 0 errors, 0 warnings, 0 overfull and 0 underfull boxes |
| Cross-references | 106 unique labels, 0 undefined or multiply defined references, 0 missing characters |
| Navigation | 55 bookmarks and 124 internal links with valid targets |
| References | 11 entries, all cited. Embedded links include 9 DOI targets and 4 arXiv identifiers. |
| Graphics and fonts | Two vector figures, seven numbered tables, no raster images, 30 embedded font subsets, no Type 3 fonts |
| Transcription | Extracted signed bounds and displayed reserves match the certificate integers and decimal displays. |
| Visual inspection | All pages rendered and inspected. The figures, table alignment, Appendix A sign condition and final reference page received a second inspection. |

The [first Tectonic transcript](evidence/tectonic.log), [repeat transcript](evidence/tectonic-rebuild.log), [full LaTeX log](evidence/main.log) and [PDF audit](evidence/pdfqa.log) record the checks. The optional [PDF checker](paper/check_pdf.py) reads the emitted PDF and compares it to both molecular certificates.

## Interval verification

Tests used arm64 macOS, CPython 3.12.13, python-flint 0.9.0 with FLINT 3.6.0, and mpmath 1.4.1. Wall times include concurrent work. The estimates use no empirical quadrature error or finite-box extrapolation.

| Run | Result | Time |
| :-- | :-- | --: |
| [Arb regeneration](evidence/arb-build.log) | Started without the three generated JSON files. The retained reference manifest matched all 12 entries. | 61.65 s |
| [Arb replay](evidence/arb-replay.log) | All 12 entries and three pre-existing certificates matched byte for byte. | 64.44 s |
| [Independent atomic and molecular verification](evidence/independent/independent_certificate.json) | 58 of 58 scalar tests passed in each arithmetic engine. Both ledgers passed. | 104.5 s |
| [Independent spectral verification](evidence/independent/appendix_a_check.json) | 20 of 20 tests passed, including the fine grid, direct kernels and a wider window. | 1,306.3 s |
| [Independent wrapper](evidence/independent.log) | Both original clean-room programs completed with exit code 0. | 1,411.25 s |
| [Verifier rejection tests](evidence/controls.log) | All twelve faulty runs stopped as expected. Failed replays preserved the supplied outputs. | 108.65 s |

Arb times above are the verifier's internal elapsed times. The shell recorded 61.82 and 64.71 seconds. Direct imports of all five calculation modules also require assertions. The failure tests include an affine minorant that changes sign and a proposed upper endpoint strictly below the rational bound. Only the witness, verifier sources, dependency pin and certificates enter the Arb manifest. Timings have no role in any decision.

The [second full independent replay](evidence/independent315.log) used a clean CPython 3.15.3 environment with only mpmath 1.4.1. It passed the same 58 and 20 tests in 473.29 seconds overall. The [portability check](evidence/portability.log) found byte-identical CSV files and identical JSON values after omitting only the Python version, platform and timings. Differences in concurrent load preclude any inference about the relative speed of these Python versions.

The [third independent run](evidence/independent-extracted.log) used the unmodified public independent programs, wrapper and witness extracted from a release candidate into a fresh CPython 3.12.13 environment. It took 558.28 seconds, including 95.0 seconds for the 58 scalar tests and molecular ledgers and 463.0 seconds for the 20 Appendix A tests. The [four output comparisons](evidence/independent-comparison.log) again matched the archived mathematical data.

**What changed from the prior certificates.** The witness, both molecular JSON files and both independent Python programs are identical byte for byte to their Gate 2 sources. In the atomic JSON, replacing the old two-sided trace field with its upper endpoint and adding the sign-test count accounts for the entire difference. The old upper endpoint is unchanged.

**Atomic bounds.** The 810-term witness has ten blocks after exchange. The two Arb constructions check 55 unordered pairs and twelve integrals per pair. The independent calculation verifies 109,633 weighted table entries and 96,376 exact sum rules. The certified affinity interval is $(0.0277510165,0.027751071)$ Hartree.

| Appendix A method | Domain count | Upper bound for the sum, rounded upward |
| :-- | --: | --: |
| Arb, separated | 14,336 bins | 0.901779 |
| Arb, direct | 1,606,528 ordered bin pairs | 0.921369 |
| Independent, separated | 458,752 bins | 0.847152 |
| Independent, direct | 1,606,528 ordered bin pairs | 0.919347 |
| Independent, wider window | 38,912 bins | 0.858121 |

Every sum is strictly below one. The separated and direct enclosures need not agree digit for digit. They are upper bounds obtained with different partitions and different treatment of diagonal triangles.

**Cross-comparisons.** The [release audit](evidence/cross-check.log) found 41 overlapping scalar enclosures, 64 exact comparisons and 16 successful directed transfer checks. It compared every I9 row, reconstructed the independent digest of all Int3 cases, and compared every Int3 empty-site row and all group keys, counts, minimizers and minima. The two molecular ledgers have 280,784 rows in all. The 155 group summaries are additional checks.

| Geometry | No empty site | Empty-site bounds | Inner numerator | Pair numerator | Singleton numerator | Multiple numerator |
| :-- | --: | --: | --: | --: | --: | --: |
| I9, $S=10^{12}$ | 10,659 | 27 | 27,147,825 | 46,891,293 | 344,360,554,309 | 3,966,675,471 |
| Int3, $S=10^9$ | 270,062 | 36 | 90,891 | 91,445 | 564,415,097 | 1,720,473 |

The prior numerators are 9,901,791,494 and 8,698,971, respectively. Divide by $S$ for Hartree and by $T$ as well for the singleton term. The positive inner reserve applies only to the inner component. The spectral gap at the missing count is zero.

For Figure 1, the audit used exact integer square-root bounds, Arb and mpmath.iv. All three calculations isolated the five-, six- and seven-hydride masks 31, 287 and 508. The six-hydride point-charge energy lies above the five-hydride value, which in turn lies above the seven-hydride value. The minimizing I9 inner lower bound uses mask 252. The tests also recovered both Int3 trial masks. The [nine fault tests](evidence/release-tests.log) include a one-unit error in an energy difference and a change to a nonminimal occupation row.

## Formal verification

Lean 4.37.1, Lake 5.0.0, no Mathlib or external Lean dependencies. The [complete build transcript](lean/build_verify.log) records the commands, versions and axiom reports. The following times come from a separate clean directory.

| Command in `lean/` | Result | Wall time |
| :-- | :-- | --: |
| [`lake build`](evidence/lean-build.log) | 11 jobs, 14 named results with no axiom dependencies | 4.75 s |
| [`lake env lean --run CheckInputs.lean`](evidence/lean-inputs.log) | Both JSON ledgers, site order, counts, minima, switches and reserves passed | 6.24 s |
| [`sh replay.sh`](evidence/lean-replay.log) | Six bundled checkers accepted the export of 394 declarations | 2.28 s |

The kernel checks all 36 and 66 unordered squared distances, both attained minima, all 21 radii, both pairs of ball separations, the fractions, affinity order, signed reserve comparisons and outer rounding from the supplied kinetic ceilings. No proof uses `sorry`, a global axiom declaration or a native decision procedure. Given [the analytic hypotheses](lean/ForbiddenFifteenth/Bridge.lean), Lean derives both strict energy drops, threshold equality, strict form positivity on nonzero vectors, the trivial threshold kernel and neighboring ground-state existence. The hypotheses include the non-strict localization estimate and the variational and threshold principles. The runtime JSON reader supplies no proof terms.

In seven [negative controls](evidence/lean-controls.log) the proof checker rejected an undersized I9 spacing, an Int3 trial diameter equal to the spacing bound, a zero inner reserve and an overstated singleton floor. The runtime reader rejected a duplicate row, a row below its declared minimum and an altered reserve. The restored sources rebuilt with the same fourteen axiom reports.

## Review and release

Claude Fable 5.2 audited the analytic argument line by line in Gate 2 and developed the clean-room numerical checks. A second-family review of the typeset argument found no blocking error or numerical transcription error. That review independently classified 8,715 trace bins with a nonnegative affine minorant and 5,621 with a nonpositive one. No bin changed sign. The review also checked the direct projection in Proposition 2.2, the point-charge illustration and the stated scope of the Lean deduction.

The revised text explains why the projection preserves the symmetries of the trial and cannot annihilate it. Section 7.1 spells out which corner properties the bound requires. Appendix B.1 distinguishes the certified differences and outer estimates from their rounded conversions. Other edits separate the pair loss, exterior deficit, radial cutoff, Lieb weight, boundary integrals and trace minorant. The two curves for the trial cutoff and the escaping electron now have different line styles.

For the final TeX source listed below, Claude Fable 5.2 compared the edits with the reviewed version and confirmed all three requested corrections, the notation changes and the unchanged reserves. It found no new error. This follow-up was a source review. The replay logs record the execution tests separately. The only subsequent edit to the spectral calculation file aligned a comment with the bin notation. The shared arithmetic module now rejects imports with disabled assertions, as tested on all five modules.

The manuscript identifies the roles of the AI systems. Independent review by another model family and the computer checks do not constitute human peer review.

The [citation record](CITATION.cff) passed [CFF 1.2.0 validation](evidence/cff.log). The [launch kit](LAUNCH_KIT.md) contains draft metadata, two five-sentence emails and five short posts. No public submission, identifier registration, outreach or claim of human peer review is part of this build.

## SHA-256

The complete [file manifest](SHA256SUMS) covers the source, PDF, programs, certificates, transcripts, metadata and this report. It excludes itself and the outer ZIP and its detached checksum. An extraction test installed only the pinned verifier dependencies in a fresh environment. The archived comparison, PDF rebuild, Lean build, JSON reader, proof replays and [Arb replay from the extracted files](evidence/arb-extracted.log) passed. The extracted Arb verifier matched all twelve entries in 53.41 seconds. Checksums verified again after the run. The [repacking utility](repack.py) reproduced the distributed ZIP byte for byte with CPython 3.12.13 and zlib 1.2.12. It refused to package altered content. The distribution includes no virtual environment, package cache or local Lean build tree. Verification commands are in the [README](README.md).

```text
6627e39a1c8ea4274f0f054d5ed59be1e314c9cba2ed21a4725b2aaaaffbcd42  paper/main.tex
c61f3eb4b297b8ce86e79d9eebb838ab23ad2d68ea86f59673a653bc70a0bd5a  paper/main.pdf
9caf03a96d23214344f2fa84ba8c614b10e2a94363096c55c065243d648a6dfd  verifiers/arb/data/trial.json
d6d08930f9491f611eb00e1ffbad52fe0948e136713d33a3d882c4423d70a6c8  verifiers/arb/data/cert_atom.json
080dc036d15c3143acdcb440beaf59b9510d717dd5496da778bd7dd091939e2d  verifiers/arb/data/cert_I9.json
5e46ed29d6f880356c1cbac4187154c558451b81057a984c61a1016e217f0087  verifiers/arb/data/cert_Int3.json
755ff23269a4d4483be0ae2c39efc2f1816e058b1afb52a95882a16b9fdb2357  verifiers/arb/MANIFEST.sha256
65dd50a6da94a696a4b135b6b9946f92adeab0e4462b18aee2f563a3a32e5f86  verifiers/independent/verify_independent.py
c127935956c0e5fe98908e150499a6e572ec26c9339cba10414b59e6affd5fb8  verifiers/independent/check_appendix_a.py
4445e7bbc2fe96347b20511baff89e7da23631642314e672a42797acf98db27e  lean/build_verify.log
```
