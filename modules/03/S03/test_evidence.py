from test_design import read
import unittest,tempfile,json
import evidence,feedback,search
from unittest.mock import patch
class Tests(unittest.TestCase):
 def setUp(self):self.d=read('evidence')
 def test_counts(self):self.assertIn('+20',evidence.analyze(self.d)[0][0]['issues'][0])
 def test_overlap(self):self.assertIn('EU / META',evidence.analyze(self.d)[1])
 def test_not_direct(self):self.assertTrue(all(r['issues'] for r in evidence.analyze(self.d)[0]))
 def test_scale(self):self.assertAlmostEqual(evidence.analyze(self.d)[0][-1]['scale'][0],.91**.5)
 def test_no_linear(self):
    self.d['studies'][-1]['linear']=False
    self.assertIsNone(evidence.analyze(self.d)[0][-1]['scale'])
 def test_no_hr(self):
    self.assertRaises(ValueError,evidence.scenarios,self.d,read('rr'),'EU')
 def test_density(self):
    self.d['studies'][-1]['unit']='g/1000 kcal'
    self.assertIsNone(evidence.analyze(self.d)[0][-1]['scale'])
 def test_interval(self):
    self.d['studies'][1]['effect']=[2,1,1.5]
    self.assertRaises(ValueError,evidence.analyze,self.d)
 def test_no_writeback(self):
    base=read('rr');base['mode']='planning'
    self.assertRaises(ValueError,evidence.scenarios,self.d,base,'META')
 def test_reviewer(self):
    with tempfile.TemporaryDirectory() as t:
        d=evidence.run('examples/evidence.json',root=t)
        notes={r['id']:['仅参考','试验'] for r in self.d['studies']}
        self.assertTrue(feedback.save(d,notes).exists())
        notes['JP'][0]='列入候选'
        self.assertRaises(ValueError,feedback.save,d,notes)
 def test_snapshot(self):
    xml=b'<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>1</PMID><Article><ArticleTitle>Mock</ArticleTitle><Abstract><AbstractText>Cases 10. Test.</AbstractText></Abstract></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>'
    with patch.object(search,'fetch',side_effect=[b'{"esearchresult":{"count":"1","idlist":["1"]}}',xml]):
        self.assertEqual(search.search('test',1)['records']['1']['numeric_context'],['Cases 10.'])
 def test_scenario(self):
    self.assertEqual(evidence.scenarios(self.d,read('rr'),'META')[0]['simulation']['招募人数'],37546)
