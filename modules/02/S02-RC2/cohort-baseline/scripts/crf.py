"""Offline CRF design and synthetic branch review. No collection or approval."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import re,json,hashlib,sys
from qc import need,table,dictionary,validate,fmt
def check(D,F):
    need(set(F)=={'title','note','version','items','codes'},'表单结构')
    seen=set()
    for i in F['items']:
        k=i['field']
        need(k in D and k not in seen,'重复或未知字段')
        r=D[k]
        need(set(i)<={'field','group','mode','prompt','hint','show','integer','options'} and all(i[x].strip() for x in ['group','prompt','hint']),'缺少说明或未知参数')
        need(i['mode'] in ('询问','核录','派生'),'模式不明')
        need(set(r['missing'].split('|'))<=set(F['codes']),'缺失码无解释')
        if r['kind']=='enum':
            need(set(i['options'])==set(r['rule'].split('|')),'选项不匹配')
        else:need('options' not in i,'非分类字段不能带选项')
        if 'integer' in i:need(type(i['integer'])==bool and r['kind']=='number','整数约束')
        if 'show' in i:
            p,values=i['show']
            need(p in seen and D[p]['kind']=='enum' and type(values)==list and values and set(values)<=set(D[p]['rule'].split('|')),'跳题引用不合法')
        seen.add(k)
    need(seen==set(D),'有字典字段未映射')
def condition(i):
    return '全部' if 'show' not in i else i['show'][0]+' 为 '+' 或 '.join(i['show'][1])
def answer(i,r):
    if 'options' in i:return '　'.join('□ '+v+' ('+k+')' for k,v in i['options'].items())
    return '__________ '+(r['rule'] if r['kind']=='date' else r['unit'])
def form(D,F):
    check(D,F)
    lines=['# '+F['title'],F['version']+' · 模拟草案 · 不填真实资料',F['note'],'询问项由调查员提问，核录项按资料核对，派生项仅供研究者按已审阅的方法记录。','缺失码　'+' / '.join(k+' '+v for k,v in F['codes'].items())+'。跳过留空，条件未知先待核。']
    group=None
    for n,i in enumerate(F['items'],1):
        k=i['field'];r=D[k]
        if group!=i['group']:group=i['group'];lines+=['## '+group]
        lines+=[f"### {n:02}　{i['prompt']}",f"{k} · {i['mode']} · {r['status']} · {r['owner']}",'适用　'+condition(i),'记录　'+answer(i,r),'允许的缺失码　'+fmt(r['missing']),i['hint']]
    return '\n\n'.join(lines)+'\n'
def audit(D,F,raw):
    check(D,F)
    head,rows=table(raw)
    need(head==['sim_id']+list(D) and all(re.fullmatch('SIM[0-9]+',r['sim_id']) for r in rows),'只接受规定的虚构演练表')
    need(len(set(r['sim_id'] for r in rows))==len(rows),'演练键重复')
    counts={k:Counter() for k in D}
    for row in rows:
        state={}
        for i in F['items']:
            k=i['field'];r=D[k];v=row[k].strip();t=''
            if 'show' in i:
                p,values=i['show']
                if state[p]=='跳过':t='跳过'
                elif state[p]!='有效':t='条件待核'
                elif row[p].strip() not in values:t='跳过'
            if not t:
                if not v or v in r['missing'].split('|'):
                    t='缺失';counts[k]['原因 '+(v or '空白')]+=1
                elif validate(v,r) or (i.get('integer') and not float(v).is_integer()):t='无效'
                else:t='有效'
            if t=='跳过' and v:counts[k]['误填']+=1
            state[k]=t;counts[k][t]+=1
    return counts
def report(stats):
    cols=['有效','缺失','无效','跳过','条件待核','误填']
    lines=['# 跳题与缺失核对 · 仅虚构数据','','|字段|'+'|'.join(cols)+'|缺失率|原因|','|---|'+'---|'*8]
    for k,s in stats.items():
        den=sum(s[v] for v in cols[:3])
        rate='待核' if s['条件待核'] else (f"{s['缺失']/den:.1%}" if den else '不适用')
        lines+=['|'+k+'|'+'|'.join(str(s[x]) for x in cols)+'|'+rate+'|'+'、'.join(a+' '+str(n) for a,n in s.items() if a.startswith('原因'))+'|']
    return '\n'.join(lines+['','误填属于跳过的子集。前置题缺失或无效时暂停该字段缺失率，先核对适用范围。未修改原值。'])
def build(dfile,ffile,sample=None,root='outputs'):
    blobs={'dictionary':Path(dfile).read_bytes(),'form':Path(ffile).read_bytes()}
    D=dictionary(blobs['dictionary']);F=json.loads(blobs['form'].decode('utf-8-sig'))
    body=form(D,F)
    if sample:
        blobs['exercise']=Path(sample).read_bytes()
        notes=report(audit(D,F,blobs['exercise']))
    dest=Path(root)/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');dest.mkdir(parents=True)
    (dest/'CRF.md').write_text(body,encoding='utf8')
    if sample:(dest/'branches.md').write_text(notes,encoding='utf8')
    (dest/'mapping.json').write_text(json.dumps([dict(item=i,definition=D[i['field']]) for i in F['items']],ensure_ascii=False,indent=2),encoding='utf8')
    (dest/'manifest.json').write_text(json.dumps(dict(version=F['version'],sha256={k:hashlib.sha256(b).hexdigest() for k,b in blobs.items()}),indent=2),encoding='utf8')
    return dest
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('dictionary');p.add_argument('form');p.add_argument('--synthetic')
    a=p.parse_args()
    try:print(build(a.dictionary,a.form,a.synthetic))
    except (ValueError,KeyError,TypeError,OSError):sys.exit('请检查字典、表单映射及模拟输入。')
