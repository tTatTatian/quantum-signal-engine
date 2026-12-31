import unittest
from datetime import datetime,timedelta,timezone
from walk_forward import evaluate,folds
class WalkForwardTests(unittest.TestCase):
    def test_purge(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        rows=[{"origin":t+timedelta(days=i),"outcome_available_at":t+timedelta(days=i+2)} for i in range(20)]
        def fit(c,rs):
            self.assertEqual(len(rs),3)
            return c
        x=evaluate(rows,[1,2],fit,lambda model,rs:model,5,5,5)
        self.assertEqual(x["folds"][0]["counts"],[3,3,3])
        self.assertEqual(x["folds"][0]["config"],2)
        self.assertEqual(len(x["folds"]),2)
        self.assertEqual(list(folds(15,5,5,5)),[((0,5),(5,10),(10,15))])
