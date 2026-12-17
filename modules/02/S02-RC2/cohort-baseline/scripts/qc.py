"""Baseline QC RC2. No networking or source changes. Python 3.10+."""
import csv,sys,re,hashlib,json,math,io
from collections import Counter
from pathlib import Path
from datetime import datetime,timezone,date
from html import escape
FIELDS='field,label,role,when,source,unit,kind,rule,missing,status,basis,owner'.split(',')
COUNTS='field,expected,observed,missing,na,invalid,unit'.split(',')
def need(ok,why):
    if not ok:raise ValueError(why)
def table(raw):
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),strict=True))
    need(len(rows)>1 and len(set(rows[0]))==len(rows[0]) and all(len(r)==len(rows[0]) for r in rows),'空表、重名列或列数不符')
    return rows[0],[dict(zip(rows[0],r)) for r in rows[1:]]
def number(x):
    n=float(x)
    need(math.isfinite(n),'非有限值')
    return n
def dictionary(raw):
    head,rows=table(raw)
    need(head==FIELDS,'字典表头不符')
    out={}
    for r in rows:
        k=r['field'];kind=r['kind'];rule=r['rule']
        need(re.fullmatch('[a-z][a-z0-9_]*',k) and k not in out and all(v.strip() and not re.match(r'^[=+@-]',v.lstrip()) for v in r.values()),'字典字段重复、空白或含公式')
        need(kind in ['number','date','enum','key'] and r['status'] in ['候选','模拟','待核','方案定义'],'类型或状态无效')
        if kind=='number':
            lo,hi=rule.split(':')
            if lo!='*':number(lo)
            if hi!='*':number(hi)
            if '*' not in (lo,hi):need(float(lo)<=float(hi),'边界倒置')
        if kind=='enum':need(not set(rule.split('|'))&set(r['missing'].split('|')) and '' not in rule.split('|'),'分类与缺失冲突')
        if kind=='date':need(rule=='YYYY-MM-DD','日期格式')
        if kind=='key':need(rule=='synthetic','仅模拟键')
        out[k]=r
    return out
def fmt(v):return escape(str(v)).replace('|','／').replace('\n',' ')
def validate(v,r):
    try:
        if r['kind']=='number':
            low,high=r['rule'].split(':')
            x=number(v)
            if (low!='*' and x<float(low)) or (high!='*' and x>float(high)):return '范围待核'
        if r['kind']=='enum' and v not in r['rule'].split('|'):return '分类越界'
        if r['kind']=='date' and date.fromisoformat(v).isoformat()!=v:return '日期无效'
        if r['kind']=='key' and not re.fullmatch(r'SIM[0-9]+',v):return '非模拟键'
    except (ValueError,OverflowError):return '格式无效'
    return ''
def calc(mode,D,raw=None,conditions=None):
    issues=[];summary=[]
    def flag(k,rule,n,action):
        if n:issues.append([k,rule,n,action,D.get(k,{}).get('owner','数据管理员')])
    if mode=='plan':
        need(raw is None,'计划模式不得附带数据')
        for k,r in D.items():
            if r['status']!='方案定义':flag(k,'设计待确认','—','核实采集必要性、来源和编码')
        return summary,issues
    head,rows=table(raw)
    if mode=='counts':
        need(head==COUNTS and len(rows)==len(set(r['field'] for r in rows)),'汇总表列名错误或变量重复')
        data={r['field']:r for r in rows}
        for k,r in D.items():
            if k not in data:flag(k,'缺少汇总','—','核对是否采集和导出');continue
            a=data[k]
            n,o,m,na,inv=[int(a[t]) for t in COUNTS[1:-1]]
            need(min(n,o,m,na,inv)>=0,'人数不能为负')
            denom=n-na
            if a['unit']!=r['unit']:flag(k,'单位不符','—','向数据源查证，禁止自动换算')
            if o+m+na+inv!=n:
                flag(k,'分母不平',abs(n-o-m-na-inv),'查重复、漏报与互斥分类')
                rate='暂停计算'
            else:rate=f'{m/denom:.1%}' if denom else '无适用记录'
            summary.append([k,n,o,m,na,inv,rate])
            flag(k,'缺失',m,'区分未测、拒答与记录遗漏')
            flag(k,'无效待核',inv,'回查汇总依据')
        if set(data)-set(D):flag('表级','字典外汇总',len(set(data)-set(D)),'查字段映射')
    elif mode=='synthetic':
        keys=[k for k in D if D[k]['kind']=='key']
        need(len(keys)==1 and keys[0] in head and all(re.fullmatch('SIM[0-9]+',r[keys[0]]) for r in rows),'仅限含 SIM 数字键的模拟表')
        need(set(head)<=set(D),'字典外列，拒绝读取')
        flag(keys[0],'重复键涉及行',sum(n for n in Counter(r[keys[0]] for r in rows).values() if n>1),'核对行粒度，不自动去重')
        for k,r in D.items():
            if k not in head:flag(k,'整列缺失','—','区分未采集和导出遗漏');continue
            errors=Counter();m=0
            for row in rows:
                v=row[k].strip()
                if not v or v in r['missing'].split('|'):m+=1
                else:
                    e=validate(v,r)
                    if e:errors[e]+=1
            bad=sum(errors.values())
            summary.append([k,len(rows),len(rows)-m-bad,m,0,bad,f'{m/len(rows):.1%}'])
            flag(k,'缺失',m,'回查原因，不填零')
            for e,n in errors.items():flag(k,e,n,'核对字典和来源，保留原值')
        for a,b in conditions or []:
            need(a in D and b in D and D[a]['kind']==D[b]['kind']=='date','日期规则不匹配')
            hits=skip=0
            for row in rows:
                x,y=row.get(a,''),row.get(b,'')
                if not x or not y or x in D[a]['missing'].split('|') or y in D[b]['missing'].split('|') or validate(x,D[a]) or validate(y,D[b]):skip+=1
                elif x>y:hits+=1
            flag(a,'日期晚于 '+b,hits,'复核时间顺序')
            flag(a,'日期对未检查 '+b,skip,'缺失或格式无效，暂缓比较')
    else:raise ValueError('模式不符')
    return summary,issues
def writecsv(p,head,rows):
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(rows)
def run(mode,dfile,extra=None,root='outputs',scope=None,conditions=None):
    blobs={'dictionary':Path(dfile).read_bytes()}
    if extra:blobs['input']=Path(extra).read_bytes()
    D=dictionary(blobs['dictionary'])
    summary,issues=calc(mode,D,blobs.get('input'),conditions)
    lines=['# 02　基线采集与质量核对','',{'plan':'设计草案 · 尚无数据，不计算任何缺失率。','counts':'模拟或获准的非敏感汇总 · 无法判断个体重复或跨字段关系。','synthetic':'虚构明细 · 按行计数，含重复行，不能当作人数。'}[mode],'']
    if scope:
        blobs['scope']=Path(scope).read_bytes();s=json.loads(blobs['scope'])
        lines+=['研究问题　'+fmt(s['summary']),'','01 遗留事项（仍需人工核对）　'+ '、'.join(fmt(a[0]) for a in s['items'] if a[1] in ('候选','待核','冲突')),'']
    lines+=['## 变量与采集依据','','|变量|定义|角色|时间|来源|单位|状态|依据|','|---|---|---|---|---|---|---|---|']
    for k,r in D.items():lines+=['|'+'|'.join(fmt(r[x]) for x in ['field','label','role','when','source','unit','status','basis'])+'|']
    if summary:
        lines+=['','## 字段核对','','|变量|总计|合格式|缺失|不适用|无效待查|缺失率|','|---|---|---|---|---|---|---|']
        lines+=['|'+'|'.join(map(str,x))+'|' for x in summary]
        lines+=['','分母为总计扣除不适用。无效单列。问题可重叠，不得相加推算受影响人数。合格式不代表真实准确。']
    lines+=['','## 待办与回查','','|字段|事项|数量|建议|责任角色|','|---|---|---|---|---|']
    lines+=['|'+'|'.join(map(fmt,x))+'|' for x in issues] or ['|—|本次规则未触发，仍需人工复核|—|核查覆盖范围|数据管理员|']
    lines+=['','仅供讨论。未改写源表、推断缺失机制、插补、排除或授权。请选择确认本版讨论基线或继续讨论。']
    out=Path(root)/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out.mkdir(parents=True)
    (out/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    (out/'dictionary.csv').write_bytes(blobs['dictionary'])
    writecsv(out/'issues.csv',['变量','问题','数量','建议','角色','处理状态','处理依据','复核版本'],[r+['待核','',''] for r in issues])
    writecsv(out/'summary.csv',['变量','总数','合格式','缺失','不适用','无效','缺失率'],summary)
    manifest=dict(version='02-RC2',mode=mode,conditions=conditions,sha256={k:hashlib.sha256(v).hexdigest() for k,v in blobs.items()})
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    return out
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['plan','counts','synthetic'])
    p.add_argument('dictionary');p.add_argument('data',nargs='?')
    p.add_argument('--scope');p.add_argument('--order',action='append',nargs=2)
    a=p.parse_args()
    if (a.mode=='plan') != (a.data is None) or (a.order and a.mode!='synthetic'):p.error('检查数据路径和模式')
    try:print(run(a.mode,a.dictionary,a.data,scope=a.scope,conditions=a.order))
    except (ValueError,OSError,KeyError,TypeError,csv.Error):sys.exit('未完成，请检查文件、字典、分母和模式。')
