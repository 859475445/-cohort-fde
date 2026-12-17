from pathlib import Path
import sys,os
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,'cohort-baseline/scripts')
from qc import run
for mode,d,data,sc,order in [
 ('plan','fiber',None,'examples/scope.json',None),
 ('counts','fiber','examples/counts.csv',None,None),
 ('synthetic','mock','examples/mock_rows.csv',None,[['survey_day','start_day']])]:
    out=run(mode,'examples/'+d+'.csv',data,scope=sc,conditions=order)
    print(mode,out/'report.md')
from crf import build
for x in ('fiber','mock'):
    print(x,build('examples/'+x+'.csv','examples/'+x+'_form.json','examples/'+x+'_sim.csv'))
