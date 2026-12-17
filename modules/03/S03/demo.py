import sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,'cohort-design/scripts')
from design import run
for name in ('fiber-review','rr','cox','groups','precision'):
    args=('examples/scope.json','examples/fiber.csv') if name=='fiber-review' else ()
    path=run('examples/'+name+'.json',*args)
    print(name,path/'report.md')
from evidence import run as evidence_run
print(evidence_run('examples/evidence.json','examples/rr.json','META')/'Evidence-Review.md')
