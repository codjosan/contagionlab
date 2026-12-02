import unittest
from pathlib import Path
from contagionlab.data import load_dataset
from contagionlab.diagnostics import degree_centrality,weighted_exposure,hhi,quantile,audit_hash,audit_events
ROOT=Path(__file__).resolve().parents[1]
class DiagnosticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.I,cls.C,cls.A,cls.H,cls.S=load_dataset(ROOT/'data')
    def test_hhi_zero(self):self.assertEqual(hhi([]),0)
    def test_hhi_single(self):self.assertEqual(hhi([1]),1)
    def test_hhi_equal(self):self.assertAlmostEqual(hhi([1,1]),.5)
    def test_quantile_empty(self):self.assertEqual(quantile([],.9),0)
    def test_quantile_median(self):self.assertEqual(quantile([1,2,3],.5),2)
    def test_quantile_interpolation(self):self.assertEqual(quantile([1,3],.25),1.5)
    def test_degree_keys(self):self.assertEqual(set(degree_centrality(self.I,self.C)),set(self.I))
    def test_weighted_keys(self):self.assertEqual(set(weighted_exposure(self.I,self.C)),set(self.I))
    def test_weighted_conservation(self):
        out=weighted_exposure(self.I,self.C)
        self.assertAlmostEqual(sum(x['net'] for x in out.values())/1e9,0,places=6)
    def test_audit_hash_determinism(self):self.assertEqual(audit_hash('x',0,{'v':1}),audit_hash('x',0,{'v':1}))
    def test_audit_hash_changes(self):self.assertNotEqual(audit_hash('x',0,{'v':1}),audit_hash('x',0,{'v':2}))
    def test_empty_audit_valid(self):self.assertTrue(audit_events([])[0])
    def test_valid_audit(self):
        v={'sequence':0,'payload':{'v':1},'hash':audit_hash('GENESIS',0,{'v':1})}
        self.assertTrue(audit_events([v])[0])
    def test_tampered_audit(self):
        v={'sequence':0,'payload':{'v':2},'hash':audit_hash('GENESIS',0,{'v':1})}
        self.assertFalse(audit_events([v])[0])
    def test_misordered_audit(self):
        v={'sequence':3,'payload':{},'hash':audit_hash('GENESIS',3,{})}
        self.assertFalse(audit_events([v])[0])
