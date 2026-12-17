import sys,json,unittest,tempfile
from pathlib import Path
sys.path.insert(0,'cohort-biobank/scripts')
import bank
def read(x):return json.loads(Path('examples/'+x+'.json').read_bytes())
class Tests(unittest.TestCase):
 def setUp(self):
    self.d=read('inventory');self.s=self.d['stock'][0]
 def review(self):return bank.assess(self.d)
 def reject(self):self.assertRaises(ValueError,self.review)
 def test_none(self):self.assertEqual(bank.assess(read('records'))['balances'],[])
 def test_none_stock(self):self.d['mode']='none';self.reject()
 def test_pending(self):self.assertEqual(len(bank.assess(read('fiber'),read('scope'))['notes']),2)
 def test_conflict(self):self.assertRaises(ValueError,bank.assess,read('records'),read('scope'))
 def test_new(self):self.assertIn('新增采集的负担',bank.report(bank.assess(read('proposal'))))
 def test_new_stock(self):self.d['mode']='new';self.reject()
 def test_both(self):self.assertIn('新增采集的负担',bank.report(bank.assess(read('mixed'))))
 def test_delta(self):self.assertEqual(self.review()['balances'][0][2:],(108,105,'-3',8))
 def test_expiry(self):self.assertIn('已过登记',bank.report(self.review()))
 def test_version(self):self.assertIn('方案版本不一致',bank.report(self.review()))
 def test_withdrawn(self):self.assertIn('撤回记录',bank.report(self.review()))
 def test_covered(self):self.assertIn('未覆盖 EXT',bank.report(self.review()))
 def test_held(self):self.s['held']=106;self.assertIn('限制计数超过实盘',bank.report(self.review()))
 def test_date(self):self.s['asof']='2026-12-01';self.assertEqual(self.review()['balances'][0][4],'待核')
 def test_duplicate(self):self.d['stock'].append(self.s);self.reject()
 def test_negative(self):self.s['issued']=-1;self.reject()
 def test_extra(self):self.s['subject_id']='fake';self.reject()
 def test_never_authorize(self):
    self.d['stock']=self.d['stock'][1:]
    for c in self.d['checks'].values():c.update(version='V1',status='recorded',until='2027-12-12')
    r=self.review();self.assertFalse(r['notes']);self.assertEqual(r['authorization'],'NOT_EVALUATED')
 def test_save(self):
    with tempfile.TemporaryDirectory() as t:
        a,b=[bank.run('examples/fiber.json','examples/scope.json',t) for _ in range(2)]
        self.assertNotEqual(a,b)
        self.assertEqual(json.loads((a/'audit.json').read_bytes())['hashes'],json.loads((b/'audit.json').read_bytes())['hashes'])
 def test_human(self):
    import feedback
    with tempfile.TemporaryDirectory() as t:
        p=bank.run('examples/inventory.json',root=t)
        before=(p/'audit.json').read_bytes()
        f=feedback.record(p,'A','演练')
        self.assertEqual(json.loads(f.read_bytes())['pending'],6)
        self.assertEqual(before,(p/'audit.json').read_bytes())
        self.assertRaises(ValueError,feedback.record,p,'批准','')
