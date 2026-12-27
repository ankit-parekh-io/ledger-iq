import unittest
from planner import *
class Tests(unittest.TestCase):
    def setUp(self):
        self.s=json.loads(Path('household.json').read_text())
        self.events=self.s.pop('events')
    def test_budget(self):
        self.assertEqual(plan(self.s,self.events[0])['reserve'],20000)
    def test_carry(self):
        for e in self.events:
            self.s=plan(self.s,e)['after']
        self.assertEqual((self.s['reserve'],self.s['fund'],self.s['debt']),(62000,11000,37000))
    def test_shortfall(self):
        p=plan(self.s,dict(pay=0,cost=0,once=100000))
        self.assertEqual((p['gap'],p['after']['reserve']),(40000,0))
    def test_cap(self):
        self.assertEqual(goals(9000,2000),(2000,7000))
    def test_odd(self):
        self.assertEqual(goals(999,1000),(499,500))
    def test_paid(self):
        self.assertEqual(debt_minimum(dict(debt=0,minimum=8000)),0)
    def test_scenarios(self):
        for cost in range(0,145000,1000):
            p=plan(self.s,dict(cost=0,pay=0,once=cost))
            self.assertFalse(p['gap'] and p['study'])
