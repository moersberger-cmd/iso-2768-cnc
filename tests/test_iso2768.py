import unittest
from iso2768 import check_measurement, estimate_cnc_job_hours, linear_tolerance, radius_tolerance


class TestIso2768(unittest.TestCase):
    def test_linear_tolerance(self):
        res = linear_tolerance(85.0, "m")
        self.assertEqual(res["tolerance_mm"], 0.3)
        self.assertEqual(res["min_mm"], 84.7)
        self.assertEqual(res["max_mm"], 85.3)

    def test_check_measurement(self):
        self.assertTrue(check_measurement(85.0, 85.3, "m")["ok"])
        self.assertFalse(check_measurement(85.0, 85.35, "m")["ok"])

    def test_radius_and_job_hours(self):
        self.assertEqual(radius_tolerance(4.0, "c")["tolerance_mm"], 1.0)
        job = estimate_cnc_job_hours(45, 6.5, 40)
        self.assertEqual(job["raw_hours"], 5.08)
        self.assertEqual(job["planned_hours"], 5.98)


if __name__ == "__main__":
    unittest.main()
