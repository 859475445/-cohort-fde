import sys,json,tempfile,unittest
from pathlib import Path
sys.path.insert(0,'cohort-scope/scripts')
import scope as s
class Test(unittest.TestCase):
 def setUp(self):
    self.d=json.loads(Path('examples/fiber.json').read_text(encoding='utf8'))
 def test_sections(self):
    for title in s.SECTIONS:self.assertIn(title,s.render(self.d))
 def test_topic(self):
    for v in ['5 克','3 年','任何类型糖尿病','A 社区']:self.assertIn(v,s.render(self.d))
 def test_idea(self):
    self.assertIn('尚未涉及',s.render(s.blank('new-a','研究慢病风险')))
 def test_conflict(self):
    self.d['items'].append(['time','已述','5 年',['U3']])
    self.assertIn('不同口径',s.render(self.d))
 def test_no_reask(self):
    for r in self.d['items']:r[1]='已述'
    self.assertNotIn('A 社区',s.render(self.d))
    self.assertIn('字段齐全不代表批准',s.render(self.d))
 def test_unknown_source(self):
    del self.d['sources']['U1']
    self.assertRaises(ValueError,s.render,self.d)
 def test_existing(self):
    d=s.blank('registry','登记库二次研究')
    d['items']=[['design','已述','既有队列',['U1']],['contrast','不适用','仅描述发生率',['U1']]]
    d['priority']=['source']
    r=s.render(d)
    self.assertNotIn('膳食',r)
    self.assertIn('仅描述发生率',r)
 def test_no_ethics_vote(self):
    self.d['priority']=['rights']
    self.d['choices']['rights']=self.d['choices']['source']
    self.assertRaises(ValueError,s.render,self.d)
 def test_versions(self):
    with tempfile.TemporaryDirectory() as t:
        a=s.save(self.d,t)
        s.feedback(a,'B','修订范围')
        self.assertRaises(FileExistsError,s.feedback,a,'A','')
        self.d['change']='修订'
        b=s.save(self.d,t)
        s.feedback(b,'A','保留待核')
        self.assertIn(s.digest(a/'input.json'),(b/'draft.md').read_text(encoding='utf8'))
        self.assertIn('继续讨论',(a/'response.json').read_text(encoding='utf8'))
        self.assertIn('确认讨论基线',(b/'response.json').read_text(encoding='utf8'))
 def test_no_path(self):
    self.d['code']='../z'
    self.assertRaises(ValueError,s.render,self.d)
 def test_no_id(self):
    self.d['story']='病历号 ABC'
    self.assertRaises(ValueError,s.render,self.d)
