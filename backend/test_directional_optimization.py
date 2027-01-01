import unittest
from datetime import datetime,timezone,timedelta
from directional_optimization import select
class DirectionTests(unittest.TestCase):
    def test_independence(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        r=dict(market="ETH/BTC",timeframe="MN",side="BUY",entry="EXTREME_PIVOT",exit="FIXED_TARGETS",config_id="a",available_at=t,expires_at=t+timedelta(days=1),validation_only=True,costs_included=True,purged_folds=True,point_in_time_verified=True,drift=False,samples=100,folds=5,validation_mean_net_r=.2,validation_drawdown_r=2,positive_fold_fraction=.8)
        out=select("ETH/BTC","MN",[r],t)
        self.assertEqual(out["strategies"]["BUY"]["EXTREME_PIVOT"]["selected"]["config_id"],"a")
        self.assertIsNone(out["strategies"]["SELL"]["EXTREME_PIVOT"]["selected"])
        self.assertFalse(out["promotion_allowed"])
