import unittest
from pathlib import Path
from contagionlab.data import load_dataset,audit_dataset
from contagionlab.reference import bilateral_matrix
ROOT=Path(__file__).resolve().parents[1]
class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.I,cls.C,cls.A,cls.H,cls.S=load_dataset(ROOT/'data')
    def test_dataset_audit(self):self.assertEqual(audit_dataset(ROOT/'data')['errors'],[])
    def test_entities(self):self.assertEqual(len(self.I),72)
    def test_contracts(self):self.assertEqual(len(self.C),760)
    def test_assets(self):self.assertEqual(len(self.A),35)
    def test_scenarios(self):self.assertEqual(len(self.S),192)
    def test_scenario_ids_unique(self):self.assertEqual(len(set(s.id for s in self.S)),len(self.S))
    def test_contract_ids_unique(self):self.assertEqual(len(set(c.id for c in self.C)),len(self.C))
    def test_no_self_contract(self):self.assertTrue(all(c.payer!=c.receiver for c in self.C))
    def test_positive_resources(self):self.assertTrue(all(i.cash>=0 and i.capital>=0 for i in self.I.values()))
    def test_bilateral_nonnegative(self):
        matrix=bilateral_matrix(self.I,self.C)
        self.assertTrue(all(v>=0 for x in matrix.values() for v in x.values()))
    def test_zero_diagonal(self):
        matrix=bilateral_matrix(self.I,self.C)
        self.assertTrue(all(row[i]==0 for i,row in matrix.items()))
    def test_haircut_increases_unsecured(self):
        zero=bilateral_matrix(self.I,self.C)
        high=bilateral_matrix(self.I,self.C,{a:.9 for a in self.A})
        self.assertGreaterEqual(sum(sum(x.values()) for x in high.values()),sum(sum(x.values()) for x in zero.values()))
    def test_groups(self):self.assertEqual(len(set(s.group for s in self.S)),8)
    def test_seed_defaults_present(self):self.assertTrue(any(s.seed_default for s in self.S))
    def test_all_price_moves_bounded(self):self.assertTrue(all(-.95<=v<=0 for s in self.S for v in s.price_moves.values()))
    def test_holdings_positive(self):self.assertTrue(all(h.notional>0 for h in self.H))
