import unittest
from robustness import stress
class RobustnessTests(unittest.TestCase):
    def test_stress(self):
        x=stress([1.]*30,trials=20)
        self.assertEqual(x["cumulative_r"]["50"],30)
        self.assertEqual(x["drawdown_r"]["95"],0)
        y=stress([1.]*30,trials=20,extra_cost_r=2)
        self.assertEqual(y["negative_path_fraction"],1)
        self.assertEqual(y["losing_streak"]["95"],30)
        self.assertEqual(y["drawdown_r"]["95"],30)
        self.assertEqual(stress([1,-1]*20,trials=20),stress([1,-1]*20,trials=20))
        self.assertEqual(stress([1])["status"],"UNAVAILABLE")
