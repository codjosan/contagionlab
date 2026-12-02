import unittest
from pathlib import Path
from contagionlab.data import load_dataset
from contagionlab.reference import naive_payments,evaluate_scenario
ROOT=Path(__file__).resolve().parents[1]
class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.I,cls.C,cls.A,cls.H,cls.S=load_dataset(ROOT/'data')
    def test_no_liabilities(self):
        I={'A':object(),'B':object()};L={'A':{'A':0,'B':0},'B':{'A':0,'B':0}}
        p,it,conv=naive_payments(I,L,{'A':1,'B':2})
        self.assertEqual(p,{'A':0,'B':0});self.assertTrue(conv)
    def test_full_payment(self):
        I={'A':object(),'B':object()};L={'A':{'A':0,'B':20},'B':{'A':0,'B':0}}
        p,it,conv=naive_payments(I,L,{'A':30,'B':0})
        self.assertEqual(p['A'],20);self.assertTrue(conv)
    def test_insufficient_assets(self):
        I={'A':object(),'B':object()};L={'A':{'A':0,'B':20},'B':{'A':0,'B':0}}
        p,it,conv=naive_payments(I,L,{'A':7,'B':0})
        self.assertEqual(p['A'],7)
    def test_forced_default(self):
        I={'A':object(),'B':object()};L={'A':{'A':0,'B':20},'B':{'A':0,'B':0}}
        p,it,conv=naive_payments(I,L,{'A':100,'B':0},['A'])
        self.assertEqual(p['A'],0)
    def test_scenario_reproducible(self):
        a=evaluate_scenario(self.I,self.C,self.A,self.H,self.S[0]);b=evaluate_scenario(self.I,self.C,self.A,self.H,self.S[0])
        self.assertEqual(a.payments,b.payments)
    def test_all_scenario_basics(self):
        for s in self.S[::8]:
            with self.subTest(s=s.id):
                result=evaluate_scenario(self.I,self.C,self.A,self.H,s)
                self.assertEqual(result.invariant_errors,[])
                self.assertTrue(result.converged)
                self.assertGreaterEqual(result.total_shortfall,0)
    def test_single_row_no_negative(self):
        for s in self.S[:30]:
            result=evaluate_scenario(self.I,self.C,self.A,self.H,s)
            self.assertTrue(all(v>=0 for v in result.payments.values()))
    def test_scenario_name(self):
        result=evaluate_scenario(self.I,self.C,self.A,self.H,self.S[0])
        self.assertEqual(result.scenario_id,self.S[0].id)
