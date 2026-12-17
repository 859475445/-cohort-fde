import os,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,'cohort-biobank/scripts')
import bank
for x in ['fiber','records','inventory','proposal','mixed']:
    print(x,bank.run('examples/'+x+'.json','examples/scope.json' if x=='fiber' else None)/'review.md')
import team
print('team',team.run('outputs/inventory/audit.json','examples/team.json','examples/events.json','2026-12-17')/'Team-Review.md')
