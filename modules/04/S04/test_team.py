import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,'cohort-biobank/scripts')
import team
class Team(unittest.TestCase):
 def setUp(self):
    self.a=team.load('outputs/inventory/audit.json')
    self.p=team.load('examples/team.json')
    self.e=team.load('examples/events.json')['events']
 def calc(self,t='2026-12-17'):return team.replay(self.a,self.p,self.e,t)
 def reject(self):self.assertRaises(ValueError,self.calc)
 def test_import(self):self.assertEqual(len(self.calc()['tasks']),7)
 def test_pending(self):self.assertEqual(self.calc()['tasks']['QC-04']['owner'],'BANK-A')
 def test_accept(self):self.assertEqual(self.calc()['tasks']['QC-05']['owner'],'BANK-B')
 def test_keep_date(self):self.assertEqual(self.calc()['tasks']['QC-05']['due'],'2026-12-22')
 def test_wrong_person(self):self.e[8]['actor']='BANK-R';self.reject()
 def test_no_self_review(self):self.e[-1]['actor']='EXT-A';self.reject()
 def test_need_proof(self):self.e[-1]['ref']='';self.reject()
 def test_no_resolve(self):self.e.pop(-2);self.reject()
 def test_block_pending(self):self.e.append(dict(self.e[-2],key='QC-04',actor='BANK-A'));self.reject()
 def test_role(self):self.p['roles'][0]['reviewer']='ETH-A';self.reject()
 def test_today(self):self.assertEqual(self.calc('2026-12-22')['schedules']['POOL-B']['status'],'今日到期')
 def test_late(self):self.assertEqual(self.calc()['schedules']['POOL-A']['status'],'逾期 2 天')
 def test_no_roll(self):self.assertEqual(self.calc('2027-01-15')['schedules']['POOL-A']['due'],'2026-12-15')
 def test_count(self):
    self.e.append(dict(op='count',actor='BANK-B',key='POOL-A',ref='COUNT-01',date='2026-12-17'))
    r=self.calc()
    self.assertEqual(r['schedules']['POOL-A']['due'],'2027-01-16')
    self.assertIn('QC-04',r['pending'])
 def test_private(self):
    v=team.calendar(self.calc());self.assertNotIn('POOL',v);self.assertNotIn('REGISTRY',v);self.assertEqual(v.count('BEGIN:VEVENT'),1)
 def test_mismatch(self):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'p';p.write_bytes(Path('examples/team.json').read_bytes()+b' ')
        self.assertRaises(ValueError,team.run,'outputs/inventory/audit.json',p,'examples/events.json','2026-12-17',tmp)
 def test_unplanned(self):
    self.p['schedules'].pop();self.assertEqual(self.calc()['unscheduled'],['POOL-B'])
 def test_context(self):self.a['mode']='none';self.reject()
 def test_remains(self):self.assertEqual(self.calc()['authorization'],'NOT_EVALUATED')
