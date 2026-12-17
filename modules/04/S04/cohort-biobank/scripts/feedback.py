"""Local human feedback. No authorization or updates to external systems."""
from bank import Path,datetime,timezone,sha256,json,clean,need
def record(folder,choice,reason):
    folder=Path(folder)
    need(choice in ('A','B'),'只接受 A 或 B')
    r=json.loads((folder/'audit.json').read_bytes())
    need(r.get('authorization')=='NOT_EVALUATED','文件类型不符')
    entry={'choice':{'A':'确认讨论稿','B':'继续讨论'}[choice],'note':clean(reason) if reason else '未提供','pending':len(r['notes']),'authorization':'NOT_EVALUATED','sha256':{k:sha256((folder/k).read_bytes()).hexdigest() for k in ['review.md','audit.json']}}
    dest=folder/datetime.now(timezone.utc).strftime('decision-%Y%m%dT%H%M%S%fZ.json')
    with dest.open('x',encoding='utf8') as f:json.dump(entry,f,ensure_ascii=False,indent=2)
    return dest
if __name__=='__main__':
    import sys
    p=Path(sys.argv[1]);print((p/'review.md').read_text(encoding='utf8'))
    a=input('仅登记本人意见。A 确认讨论稿，B 继续讨论，回车暂缓 > ').strip().upper()
    if a in ('A','B'):print(record(p,a,input('非敏感修改意见或理由 > ')))
