import unittest
from parameter_stability import assess
class StabilityTests(unittest.TestCase):
    def test_degradation(self):
        rows=[{"test":(i*5,i*5+5),"validation_score":2,"test_score":-1,"config":{"x":i%2}} for i in range(5)]
        x=assess(rows)
        self.assertTrue(x["degradation_flag"])
        self.assertEqual(x["config_switch_fraction"],1)
        self.assertEqual(x["dominant_config_fraction"],.6)
        self.assertEqual(assess(rows[:2])["status"],"UNAVAILABLE")
        with self.assertRaises(ValueError):assess(rows+rows)
