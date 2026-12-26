import unittest
from run import score, read, components, assess
from datetime import datetime, timedelta

class StressTests(unittest.TestCase):
    def group(self,days):
        rows=read("testcases/applications.csv")[:len(days)]
        for i,a in enumerate(rows):
            a.update(name=str(i),device_id="shared",sim_hash=str(i),
                     payout_account_hash=str(i),pin_code=str(781001+i),
                     ts=(datetime(2026,7,1)+timedelta(days=days[i])).isoformat())
        return rows

    def test_device_gap(self):
        def risk(d):
            return next(score(self.group(d)))[2]
        self.assertLess(risk([0,11,22,33,44,55]),.5)
        self.assertGreaterEqual(risk([0,7,14,21,28,35]),.5)

    def test_two_anchored_groups(self):
        rows=self.group(range(6))
        for a in rows[3:]:
            a['device_id']='other'
        rows[0]['sim_hash']=rows[3]['sim_hash']='bridge'
        self.assertEqual(sorted(len(g) for g,e in components(rows)),[3,3])

    def test_relay_retained(self):
        rows=self.group(range(4))
        for i,a in enumerate(rows):
            a['device_id']=str(i//2)
        rows[1]['sim_hash']=rows[2]['sim_hash']='middle'
        self.assertEqual(len(list(components(rows))),1)
