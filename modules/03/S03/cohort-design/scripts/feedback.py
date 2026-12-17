"""Human-operated candidate review. Does not modify design inputs."""
from pathlib import Path
import json,sys,hashlib
from datetime import datetime,timezone
def save(folder,notes):
    path=Path(folder);blob=(path/'audit.json').read_bytes()
    report=(path/'Evidence-Review.md').read_bytes()
    decisions={r['id']:r['status'] for r in json.loads(blob)['comparisons']}
    if set(notes)!=set(decisions):raise ValueError('遗漏来源')
    for k,(choice,note) in notes.items():
        if choice not in ['待补证','仅参考','不使用','列入候选'] or (choice=='列入候选' and decisions[k]!='候选待人工核实') or not note.strip():raise ValueError('需说明依据，口径不同不得列为直接候选')
    t=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    record=dict(utc=t,review=notes,audit_hash=hashlib.sha256(blob).hexdigest(),report_hash=hashlib.sha256(report).hexdigest())
    out=path/('review-'+t+'.json')
    with out.open('x',encoding='utf8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
    return out
if __name__=='__main__':
    p=Path(sys.argv[1]);print((p/'Evidence-Review.md').read_text(encoding='utf8'))
    notes={}
    for r in json.loads((p/'audit.json').read_bytes())['comparisons']:
        options=['待补证','仅参考','不使用']
        if r['status']=='候选待人工核实':options+=['列入候选']
        print(r['id'],options)
        notes[r['id']]=[input('输入选项原文 > '),input('参数、理由及依据索引（非敏感） > ')]
    print(save(p,notes))
