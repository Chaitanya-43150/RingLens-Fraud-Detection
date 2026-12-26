import unittest
from run import read, score, components
from replay import replay
from benchmark import cases
from generate import generate

class Tests(unittest.TestCase):
    def setUp(self):
        self.rows=read('testcases/applications.csv')
    def test_reproduction(self):
        pairs=generate(26)
        self.assertEqual([(a['application_id'],r) for a,r in pairs],
                         [(a['application_id'],r) for a,r in cases('testcases')])
        self.assertEqual([{k:str(v) for k,v in a.items()} for a,r in pairs],self.rows)
    def test_order(self):
        def predictions(rows):
            return {a['application_id']:s for g,e,s,r in score(rows) for a in g}
        self.assertEqual(predictions(self.rows),predictions(self.rows[::-1]))
    def test_no_future(self):
        rows=sorted(self.rows,key=lambda a:(a['ts'],a['application_id']))
        def run(data):
            return [v[:3] for v in replay(data)]
        self.assertEqual(run(rows[:650]),run(rows)[:650])
    def test_transitive_link(self):
        a,b,c=[v.copy() for v in self.rows[:3]]
        b['device_id']=a['device_id']
        c['sim_hash']=b['sim_hash']
        self.assertEqual(len(list(components([a,b,c]))),1)
    def test_namespaces(self):
        a,b=[v.copy() for v in self.rows[:2]]
        b['device_id']=a['sim_hash']
        self.assertEqual(len(list(components([a,b]))),2)
    def test_retry(self):
        a=self.rows[0]
        b=dict(a,application_id='retry')
        self.assertLess(next(score([a,b]))[2],.5)

if __name__=='__main__':
    unittest.main()
