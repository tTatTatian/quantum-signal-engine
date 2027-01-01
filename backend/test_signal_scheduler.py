import tempfile,unittest
from pathlib import Path
from datetime import datetime,timezone,timedelta
from signal_scheduler import Scheduler
class SchedulerTests(unittest.TestCase):
    def test_restart(self):
        t=datetime(2026,1,1,tzinfo=timezone.utc)
        def runner(scopes):
            return [{"market":m,"timeframe":f,"status":"UNAVAILABLE","signal":"WAIT","operational_authorized":False} for m,f in scopes]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"state.db";s=Scheduler(p,runner)
            self.assertEqual(s.tick(t),27);s.close()
            s=Scheduler(p,runner)
            self.assertEqual(len(s.latest()),27)
            self.assertEqual(s.tick(t+timedelta(seconds=30)),0)
            self.assertEqual(s.tick(t+timedelta(seconds=120)),27);s.close()
