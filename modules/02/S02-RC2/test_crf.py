import json,sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,'cohort-baseline/scripts')
import crf
def data(x):return Path('examples/'+x).read_bytes()
class CRF(unittest.TestCase):
 def setUp(self):
    self.d=crf.dictionary(data('fiber.csv'))
    self.f=json.loads(data('fiber_form.json'))
    self.s=crf.audit(self.d,self.f,data('fiber_sim.csv'))['diet_days']
 def reject(self):self.assertRaises(ValueError,crf.check,self.d,self.f)
 def test_cover(self):self.f['items'].pop();self.reject()
 def test_duplicate(self):self.f['items']*=2;self.reject()
 def test_option(self):del self.f['items'][3]['options']['FFQ'];self.reject()
 def test_parent(self):self.f['items'][0]['show']=['diet_tool',['FFQ']];self.reject()
 def test_invalid_code(self):self.f['items'][4]['show'][1].append('X');self.reject()
 def test_skip(self):self.assertEqual(self.s['跳过'],2)
 def test_unexpected(self):self.assertEqual(self.s['误填'],1)
 def test_unknown(self):self.assertEqual(self.s['条件待核'],1)
 def test_integer(self):self.assertEqual(self.s['无效'],1)
 def test_reason(self):self.assertEqual(self.s['原因 NM'],1)
 def test_other(self):
    s=crf.audit(crf.dictionary(data('mock.csv')),json.loads(data('mock_form.json')),data('mock_sim.csv'))
    self.assertIn('50.0%',crf.report(s))
 def test_output(self):
    with tempfile.TemporaryDirectory() as t:
        dest=crf.build('examples/fiber.csv','examples/fiber_form.json',root=t)
        self.assertEqual(len(json.loads((dest/'mapping.json').read_bytes())),7)
        self.assertFalse((dest/'branches.md').exists())
 def test_refusal(self):
    s=crf.audit(crf.dictionary(data('mock.csv')),json.loads(data('mock_form.json')),data('mock_sim.csv'))['activity']
    self.assertEqual((s['原因 REF'],s['无效']),(1,0))
