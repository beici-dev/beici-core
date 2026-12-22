"""beici-core 的核心行为测试。"""
from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from beici_core import (
    Measurement, Provenance, Sample, UnitError,
    figure_hash, propagate, to_csv, to_json, to_latex, unit,
)


def make_measurement(**kw) -> Measurement:
    defaults = dict(
        sample=Sample(id="S-001", kind="sediment"),
        analyte="Li",
        quantity=unit("ppm").quantity(42.0),
        provenance=Provenance(instrument="ICP-MS", standard="NIST 610",
                              calibration_batch="B1", commit="abc1234"),
        uncertainty=1.2,
        lod=0.5,
    )
    defaults.update(kw)
    return Measurement(**defaults)


class UnitTest(unittest.TestCase):
    def test_ppm_to_wt_percent(self):
        q = unit("ppm").quantity(1000.0).to("wt%")
        self.assertAlmostEqual(q.value, 0.1)
        self.assertEqual(q.unit.symbol, "wt%")

    def test_round_trip(self):
        q = unit("wt%").quantity(0.25).to("ppm").to("wt%")
        self.assertAlmostEqual(q.value, 0.25)

    def test_dimension_mismatch(self):
        with self.assertRaises(UnitError):
            unit("ppm").quantity(1.0).to("km")

    def test_unknown_unit(self):
        with self.assertRaises(UnitError):
            unit("furlong")

    def test_temperature_same_unit_only(self):
        self.assertEqual(unit("degC").convert(25.0, unit("degC")), 25.0)
        with self.assertRaises(UnitError):
            unit("degC").convert(25.0, unit("K"))


class ProvenanceTest(unittest.TestCase):
    def test_empty_fields_are_dropped(self):
        d = Provenance(instrument="ICP-MS", commit="abc").to_dict()
        self.assertEqual(d, {"instrument": "ICP-MS", "commit": "abc"})


class ExportTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_csv_round_trip(self):
        m = make_measurement()
        p = to_csv([m], self.tmp / "out.csv")
        with p.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["sample_id"], "S-001")
        self.assertEqual(rows[0]["unit"], "ppm")
        self.assertEqual(rows[0]["instrument"], "ICP-MS")

    def test_json_export(self):
        p = to_json([make_measurement()], self.tmp / "out.json")
        data = json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(data[0]["analyte"], "Li")
        self.assertEqual(data[0]["value"], 42.0)

    def test_latex_escapes(self):
        m = make_measurement(sample=Sample(id="S_1"), analyte="Fe%")
        tex = to_latex([m], caption="a_b", label="tab:1")
        self.assertIn(r"S\_1", tex)
        self.assertIn(r"Fe\%", tex)
        self.assertIn(r"\caption{a\_b}", tex)
        self.assertIn(r"\label{tab:1}", tex)
        self.assertIn(r"S\textasciitilde{}1", to_latex([make_measurement(sample=Sample(id="S~1"))]))

    def test_figure_hash_changes_with_content(self):
        a = self.tmp / "a.png"
        a.write_bytes(b"one")
        h1 = figure_hash(a)
        a.write_bytes(b"two")
        self.assertNotEqual(h1, figure_hash(a))
        self.assertEqual(len(h1), 64)


class UncertaintyTest(unittest.TestCase):
    def test_linear_propagation(self):
        # f = a + 2b，独立正态：σ_f = sqrt(σ_a² + 4σ_b²)
        out = propagate(lambda a, b: a + 2 * b,
                        {"a": 1.0, "b": 2.0}, {"a": 0.1, "b": 0.2},
                        n=20000, seed=0)
        self.assertAlmostEqual(out.p50, 5.0, delta=0.02)
        self.assertAlmostEqual(out.sigma, (0.01 + 0.16) ** 0.5, delta=0.02)

    def test_zero_sigma_is_exact(self):
        out = propagate(lambda a: a * 2, {"a": 3.0}, n=100)
        self.assertEqual(out.p50, 6.0)
        self.assertEqual(out.p16, 6.0)
        self.assertEqual(out.p84, 6.0)
        self.assertEqual(out.n_dropped, 0)

    def test_seeded_reproducible(self):
        f = lambda a: a ** 2
        self.assertEqual(propagate(f, {"a": 1.0}, {"a": 0.5}, n=100, seed=7),
                         propagate(f, {"a": 1.0}, {"a": 0.5}, n=100, seed=7))

    def test_non_finite_outputs_are_counted(self):
        out = propagate(lambda a: float(np.log(a)), {"a": 0.0}, {"a": 1.0}, n=2000, seed=0)
        self.assertGreater(out.n_dropped, 0)
        self.assertEqual(out.n + out.n_dropped, 2000)

    def test_all_non_finite_raises(self):
        with self.assertRaises(ValueError):
            propagate(lambda a: float("nan"), {"a": 1.0}, n=10)

    def test_bad_arguments(self):
        with self.assertRaises(ValueError):
            propagate(lambda a: a, {"a": 1.0}, n=0)
        with self.assertRaises(ValueError):
            propagate(lambda a: a, {"a": 1.0}, {"a": -0.1}, n=10)
        with self.assertRaises(ValueError):
            propagate(lambda a: a, {"a": 1.0}, {"b": 0.1}, n=10)


if __name__ == "__main__":
    unittest.main()
