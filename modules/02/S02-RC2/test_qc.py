import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,'cohort-baseline/scripts')
import qc
def read(x):return Path('examples/'+x+'.csv').read_bytes()
D=qc.dictionary(read('fiber'))
C=read('counts')
M=qc.dictionary(read('mock'))
R=read('mock_rows')
class Test(unittest.TestCase):
 def setUp(self):
    self.s,self.i=qc.calc('counts',D,C)
    self.t,self.j=qc.calc('synthetic',M,R,[['survey_day','start_day']])
 def test_plan(self):self.assertEqual(qc.calc('plan',D)[0],[])
 def test_diff(self):self.assertEqual(self.s[3][-1],'暂停计算')
 def test_denominator(self):self.assertEqual(self.s[5][-1],'10.0%')
 def test_na(self):self.assertEqual(qc.calc('counts',D,C.replace(b'90,10,400',b'0,0,500'))[0][5][-1],'无适用记录')
 def test_unit(self):self.assertIn('单位不符',[r[1] for r in self.i])
 def test_neg(self):self.assertRaises(ValueError,qc.calc,'counts',D,C.replace(b'455',b'-455'))
 def test_repeat(self):self.assertEqual(self.j[0][2],2)
 def test_column(self):self.assertIn('整列缺失',[r[1] for r in self.j])
 def test_time(self):self.assertEqual([r[2] for r in self.j[-2:]],[1,1])
 def test_zero(self):self.assertEqual(self.t[-1][2:6],[3,1,0,2])
 def test_key(self):self.assertRaises(ValueError,qc.calc,'synthetic',M,R.replace(b'SIM01',b'other'))
 def test_class(self):self.assertIn('分类越界',[r[1] for r in self.j])
 def test_scope(self):
    with tempfile.TemporaryDirectory() as t:
        p=qc.run('plan','examples/fiber.csv',root=t,scope='examples/scope.json')
        self.assertIn('任何类型糖尿病',(p/'report.md').read_text(encoding='utf8'))
        self.assertEqual((p/'dictionary.csv').read_bytes(),read('fiber'))
