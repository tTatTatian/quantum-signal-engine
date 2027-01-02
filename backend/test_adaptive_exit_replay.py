import unittest
from datetime import datetime,timezone
from adaptive_exit_replay import compare
class ExitReplayTests(unittest.TestCase):
    def test_empty(self):
        with self.assertRaises(ValueError):compare([],0,"BUY",1,2,datetime.now(timezone.utc))
