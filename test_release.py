"""Read-only fault injection for the manuscript and certificate comparisons.

From the distribution root, run python -B test_release.py. No wrapper output,
source file or published certificate is modified.
"""

import json
from unittest import TestCase, main

import check_release as audit


class TestComparisons(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tex = (audit.ROOT / "paper/main.tex").read_text(encoding="utf-8")
        cls.atom, cls.i9, cls.i3 = (
            json.loads((audit.ARB / "data" / f"cert_{name}.json").read_bytes())
            for name in ("atom", "I9", "Int3")
        )
        cls.archive = audit.ROOT / "evidence" / "independent"
        cls.radial = json.loads((cls.archive / "appendix_a_check.json").read_bytes())
        cls.fab = json.loads((cls.archive / "independent_certificate.json").read_bytes())

    def changed(self, before, after):
        self.assertIn(before, self.tex)
        return self.tex.replace(before, after, 1)

    def test_coordinate(self):
        tex = self.changed("(-93,0,0)", "(-92,0,0)")
        with self.assertRaisesRegex(ValueError, "site order"):
            audit.geometry(tex, self.i9, self.i3)

    def test_illustrated_mask(self):
        tex = self.changed("/15/287/6/", "/15/252/6/")
        with self.assertRaisesRegex(ValueError, "Figure 1 panels"):
            audit.point_charge(tex, self.i9, self.i3, (0, 1))

    def test_tighter_trial_limit(self):
        tex = self.changed("0.000344", "0.000343")
        with self.assertRaisesRegex(ValueError, "past_19 trial bound"):
            audit.atom_tables(tex, self.atom)

    def test_nonconservative_moment_transfer(self):
        tex = self.changed("0.000423", "0.000422")
        with self.assertRaisesRegex(ValueError, "count_19 transferred limit"):
            audit.atom_tables(tex, self.atom)

    def test_one_unit_in_reserve(self):
        tex = self.changed(r"27\,147\,825", r"27\,147\,826")
        with self.assertRaisesRegex(ValueError, "I9 energy table"):
            audit.ledger_tables(tex, self.i9, self.i3)

    def test_rounded_exterior_cost(self):
        tex = self.changed("10869566,6,484226", "10869566,5,484226")
        with self.assertRaisesRegex(ValueError, "integer rounding tuple"):
            audit.rounding_checks(tex, self.i9, self.i3)

    def test_missing_sign(self):
        spectral = {**self.atom["spectral_complement"], "trace_sign_checks": 14335}
        with self.assertRaisesRegex(ValueError, "per-bin check count"):
            audit.hydride(self.tex, {**self.atom, "spectral_complement": spectral}, self.radial)

    def test_coarse_grid_only(self):
        coarse = {**self.radial, "method_S": self.radial["method_S"][:-1]}
        with self.assertRaisesRegex(ValueError, "independent grids"):
            audit.hydride(self.tex, self.atom, coarse)

    def test_nonminimal_case(self):
        # Make a row strictly less competitive. The recorded minima still agree.
        cases = self.i3["cases"].copy()
        index = max(range(len(cases)), key=lambda i: cases[i][-1])
        cases[index] = [*cases[index][:-1], cases[index][-1] + 1]
        with self.assertRaisesRegex(ValueError, "cases_sha256"):
            audit.compare(self.atom, self.i9, {**self.i3, "cases": cases}, self.fab, self.archive)


if __name__ == "__main__":
    main(verbosity=2)
