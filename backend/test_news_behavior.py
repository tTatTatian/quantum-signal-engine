import unittest
from datetime import datetime,timezone
from news_behavior import context
class BehaviorTests(unittest.TestCase):
    def test_future_and_unknown(self):
        now=datetime(2026,1,1,12,tzinfo=timezone.utc)
        e={"id":"1","headline":"ECB rate cut","sources":[{"source":"test","published_at":"2026-01-01T11:55:00+00:00","observed_at":"2026-01-01T12:05:00+00:00"}]}
        self.assertEqual(context([e],"EUR/USD","M1",[],now)["events"],[])
        e["sources"][0]["observed_at"]="2026-01-01T11:59:00+00:00"
        result=context([e],"EUR/USD","M1",[],now)["events"][0]
        self.assertIsNone(result["investor_intent"])
        self.assertEqual(result["observed_reaction"]["status"],"UNAVAILABLE")
