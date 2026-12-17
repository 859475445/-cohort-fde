"""Local aggregate governance notebook. Append-only by convention; no network."""
from bank import code,need,exact,clean
from datetime import date,datetime,timedelta,timezone
from pathlib import Path
import json,hashlib,argparse
def digest(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(Path(p).read_bytes())
def day(x):return date.fromisoformat(x)
def replay(a,plan,log,asof):
    exact(plan,'project version roles schedules')
    need((a['project'],a['version'])==(plan['project'],plan['version']),'项目或版本不符')
    need(a['authorization']=='NOT_EVALUATED' and a['mode'] in ['existing','both','new'],'仅对涉及实物的计划生成团队记录')
    now=day(asof);start=day(a['asof'])
    need(now>=start,'早于工作单日期')
    roles={};sched={};tasks={};moves={};used=set()
    for row in plan['roles']:
        exact(row,'role owner backup reviewer')
        k=clean(row['role'])
        ids=[code(row[x]) for x in ('owner','backup','reviewer')]
        need(k not in roles and len(set(ids))==3,'重复职责或角色代号冲突')
        roles[k]=ids
    for j,item in enumerate(a['notes'],1):
        role=item['owner']
        owner=roles[role][0] if role in roles else '待分工'
        tasks['QC-%02d'%j]=dict(role=role,owner=owner,title=item['area']+' · '+item['issue'],stage='待处理',due=None,ref=None)
    groups={r[0] for r in a['balances']}
    for row in plan['schedules']:
        exact(row,'group last interval lead role')
        k=code(row['group']);last=day(row['last'])
        need(k in groups and k not in sched and row['role'] in roles and last<=start,'盘点范围、日期或角色错误')
        need(type(row['interval'])==type(row['lead'])==int and 0<=row['lead']<row['interval']<=3650,'请检查周期和提前天数')
        sched[k]=dict(row)
    prev=start
    for e in log:
        op=e['op'];key=code(e['key']);actor=code(e['actor']);dt=day(e['date'])
        need(prev<=dt<=now,'事件日期不在审阅区间或顺序错误')
        prev=dt
        ref=code(e['ref'])
        common='op key actor date ref'
        if op=='count':
            exact(e,common)
            need(key in sched and actor in roles[sched[key]['role']][:2] and dt>day(sched[key]['last']),'盘点登记有误')
            sched[key].update(last=e['date'],ref=ref)
            continue
        if op=='new':
            exact(e,common+' role title due')
            need(key not in tasks and e['role'] in roles and key.startswith('EX-') and day(e['due'])>=dt,'异常编号或期限不符')
            tasks[key]=dict(title=clean(e['title']),role=e['role'],owner=roles[e['role']][0],stage='待处理',due=e['due'],ref=ref)
            continue
        need(key in tasks,'未找到事项')
        t=tasks[key];role=t['role']
        need(role in roles and t['stage']!='已登记复核','缺分工或事项已终结')
        reviewer=roles[role][2]
        if op=='accept':
            exact(e,common)
            need(key in moves and moves[key]['to']==actor,'接收人代号不一致')
            t['owner']=actor;del moves[key]
            continue
        need(key not in moves,'交接未确认，保留原负责人')
        if op=='review':
            exact(e,common)
            need(t['stage']=='待复核' and actor==reviewer and actor!=t['owner'],'缺处理记录或复核角色不符')
            t.update(stage='已登记复核',review=ref)
            continue
        need(t['owner']==actor,'当前责任代号不符')
        if op=='assign':
            exact(e,common+' due')
            need(day(e['due'])>=dt and t['due'] is None,'期限不符或已指定')
            t['due']=e['due']
        elif op=='handover':
            exact(e,common+' to')
            need(e['to'] in roles[role][:2] and e['to']!=actor,'接收人须为另一位已登记经办角色')
            moves[key]=dict(sender=actor,to=e['to'],ref=ref,date=e['date'])
        elif op=='resolve':
            exact(e,common)
            need(t['stage']=='待处理','已有处理记录')
            t.update(stage='待复核',ref=ref)
        else:raise ValueError('不支持的事件')
    for k,t in tasks.items():
        t['timing']='已登记' if t['stage']=='已登记复核' else ('未定期限' if not t['due'] else label((day(t['due'])-now).days,0))
    for k,r in sched.items():
        due=day(r['last'])+timedelta(days=r['interval'])
        r.update(due=due.isoformat(),status=label((due-now).days,r['lead']))
    return dict(project=a['project'],version=a['version'],asof=asof,roles=roles,tasks=tasks,pending=moves,schedules=sched,
        unscheduled=sorted(groups-set(sched)),authorization='NOT_EVALUATED')
def label(delta,lead):
    if delta<0:return '逾期 %d 天'%(-delta)
    if delta==0:return '今日到期'
    return ('临近 · ' if delta<=lead else '')+'剩余 %d 天'%delta
def report(r):
    lines=['# 04　团队交接与盘点工作单','',f"{r['project']} · {r['version']} · 基准日 {r['asof']}",'','仅记录人工提供的管理状态。复核记录不表示库存已纠正或用途获准。','','## 职责分工','','|职责|经办|替补|复核|','|---|---|---|---|']
    for role,ids in r['roles'].items():lines+=['|'+'|'.join([role]+ids)+'|']
    lines+=['','## 异常及待办','','|编号|事项|当前经办|状态|期限|提醒|','|---|---|---|---|---|---|']
    for k,t in r['tasks'].items():
        lines+=['|'+'|'.join([k,t['title'],t['owner'],t['stage'],t['due'] or '待定',t['timing']])+'|']
    lines+=['','## 待确认交接','']
    lines+=['- '+k+'　'+m['sender']+' → '+m['to']+'　原负责人继续负责，保留原期限。' for k,m in r['pending'].items()] or ['无待确认交接。']
    lines+=['','## 盘点日历','','|组别|上次登记|周期（天）|下次应核|提醒|经办|','|---|---|---|---|---|---|']
    for k,s in r['schedules'].items():lines+=['|'+ '|'.join([k,s['last'],str(s['interval']),s['due'],s['status'],r['roles'][s['role']][0]])+'|']
    if r['unscheduled']:lines+=['','尚未安排盘点　'+'、'.join(r['unscheduled'])]
    return '\n'.join(lines+['','重跑时刷新日期。盘点登记只更新计划，不清除库存差异或其他未结事项。',''])
def calendar(r):
    lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Cohort FDE//RC2//ZH','CALSCALE:GREGORIAN']
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    for idx,(k,s) in enumerate(sorted(r['schedules'].items()),1):
        due=day(s['due'])
        if due<day(r['asof']):continue
        uid=digest((r['project']+'|'+r['version']+'|'+k+'|'+s['due']).encode())[:26]
        lines+=['BEGIN:VEVENT','UID:'+uid+'@cohort.invalid','DTSTAMP:'+stamp,'DTSTART:'+due.strftime('%Y%m%dT090000'),'DTEND:'+due.strftime('%Y%m%dT093000'),'SUMMARY:Inventory review '+str(idx),'CLASS:PRIVATE','BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:Inventory review','TRIGGER:'+('-P%dD'%s['lead'] if s['lead'] else 'PT0S'),'END:VALARM','END:VEVENT']
    return '\r\n'.join(lines+['END:VCALENDAR',''])
def run(audit,plan,events,asof,root='outputs'):
    blobs={k:Path(x).read_bytes() for k,x in [('audit',audit),('plan',plan),('events',events)]}
    a,p,e=[json.loads(b) for b in blobs.values()]
    exact(e,'audit_hash plan_hash events')
    need(e['audit_hash']==digest(blobs['audit']) and e['plan_hash']==digest(blobs['plan']),'原工作单或分工已变化，不可按旧序号直接重放')
    r=replay(a,p,e['events'],asof)
    r.update(hashes={k:digest(b) for k,b in blobs.items()},events=e['events'])
    out=Path(root)/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out.mkdir(parents=True)
    (out/'Team-Review.md').write_text(report(r),encoding='utf8')
    (out/'team.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
    cal=calendar(r)
    if 'BEGIN:VEVENT' in cal:(out/'next.ics').write_bytes(cal.encode())
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('audit');p.add_argument('plan');p.add_argument('events');p.add_argument('--asof',default=date.today().isoformat());p.add_argument('--init',action='store_true')
    a=p.parse_args()
    try:
        if a.init:
            h=[digest(Path(f).read_bytes()) for f in [a.audit,a.plan]]
            with Path(a.events).open('x',encoding='utf8') as f:json.dump(dict(audit_hash=h[0],plan_hash=h[1],events=[]),f,indent=2)
        else:print(run(a.audit,a.plan,a.events,a.asof))
    except (ValueError,TypeError,KeyError,OSError,OverflowError):sys.exit('未完成。请核查文件版本、时间顺序、角色、状态及索引。初始化不能覆盖已有日志。')
