import json,math,scipy
from pathlib import Path
from scipy.stats.contingency import relative_risk
rows=json.loads((Path(__file__).parent/'examples/check.json').read_text())
print('SciPy',scipy.__version__)
for r in rows:
 est=relative_risk(*(r[k] for k in ('e1','n1','e0','n0')))
 ci=est.confidence_interval(confidence_level=.95)
 for k,v in zip(('rr','lo','hi'),(est.relative_risk,ci.low,ci.high)):
  assert math.isclose(v,r[k],rel_tol=1e-12),(r,k,v)
 print('PASS',est.relative_risk,ci)
