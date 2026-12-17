"""Local RC2 renderer. Deliberately no LLM, credentials or approval actions."""
import sys,json,re,hashlib
from pathlib import Path
from datetime import datetime,timezone
from html import escape
SECTIONS={
'一　研究问题':{'goal':'目的','target':'目标人群','exposure':'暴露或预测因子','contrast':'比较方式','outcome':'主要结局','time':'起点和期限','effect':'目标估计量'},
'二　纳排标准':{'include':'纳入标准','exclude':'排除标准','verify':'判定时点与依据','exit':'退出及分析排除'},
'三　研究范围':{'design':'设计与路径','source':'招募来源或原数据覆盖','space':'中心、地区及日历时间','measurement':'测量和随访边界','limits':'可解释范围与限制'},
'四　伦理准备':{'jurisdiction':'适用机构与审查路径','materials':'方案及申请材料','rights':'风险、同意和撤回','data':'数据保护和用途','special':'特殊情形核对'}}
LABELS={k:v for s in SECTIONS.values() for k,v in s.items()}
def require(ok):
    if not ok:raise ValueError('输入结构、来源或路径不符合约定')
def clean(v):
    require(type(v)==str and 0<len(v.strip())<=2500 and not re.search(r'病历号|身份证号|住院号|\S+@\S+\.\S+|(?<!\d)1[3-9]\d{9}(?!\d)|\d{17}[\dXx]',v))
    return re.sub(r'([\\|\[\]()*_#\x60!])',r'\\\1',escape(' '.join(v.split())))
def render(d):
    require(set(d)=={'story','code','summary','sources','items','priority','choices','change'})
    require(re.fullmatch('[a-z][a-z0-9-]{1,31}',d['code']))
    lines=['# 01　队列研究设计草案 ｜ '+d['code'],'','**仅供讨论 · 不构成研究许可或软件验收**','','研究者原述　'+clean(d['story']),'','当前问题　'+clean(d['summary']),'','版本说明　'+clean(d['change'])]
    src=d['sources'];require(type(src)==dict and type(d['items'])==list)
    for k in src:require(re.fullmatch('[A-Z][0-9]+',k))
    grouped={k:[] for k in LABELS}
    for key,status,value,refs in d['items']:
        require(key in grouped and status in ('已述','候选','待核','冲突','不适用') and type(refs)==list and refs and all(r in src for r in refs))
        grouped[key].append((status,clean(value),'、'.join(refs)))
    todo=[];conflict=[]
    for title,labels in SECTIONS.items():
        lines+=['','## '+title,'','|事项|状态|内容|依据|','|---|---|---|---|']
        for k,label in labels.items():
            rows=grouped[k] or [('待核','尚未涉及','—')]
            different=len(set(x[1] for x in rows))>1
            for tag,v,r in rows:
                if different:tag='冲突'
                lines.append('|'+label+'|'+tag+'|'+v+'|'+r+'|')
                if tag=='冲突':conflict.append(k)
                elif tag in ('候选','待核'):todo.append(k)
    require(type(d['priority'])==list and all(x in LABELS for x in d['priority']) and type(d['choices'])==dict)
    queue=list(dict.fromkeys(conflict+[k for k in d['priority'] if k in todo]+todo))
    lines+=['','## 优先讨论','']
    if queue:
        k=queue[0]
        lines+=['先核对 **'+LABELS[k]+'**。其余未决项保留在上表。','']
        if k in conflict:lines+=['发现不同口径，请研究者说明采用哪一版及理由。']
        elif k in d['choices']:
            require(k not in SECTIONS['四　伦理准备'])
            q=d['choices'][k]
            require(type(q)==list and 2<=len(q)<=4)
            lines+=['|选择|影响机制|选后的结论范围|适用条件和代价|','|---|---|---|---|']
            for row in q:
                require(type(row)==list and len(row)==4)
                lines+=['|'+'|'.join(map(clean,row))+'|']
            lines+=['','也可暂缓或自定义。研究者未明确选择前不替其决定。']
        else:lines+=['请补充非敏感说明或依据索引。暂无依据可保持待核。']
    else:lines+=['请核对原意及材料适用性。字段齐全不代表批准。']
    lines+=['','## 来源与用途','']+['- '+k+'　'+clean(v) for k,v in src.items()]
    lines+=['','## 交付后选择','','A　确认本版作为讨论基线，未决项保留。','','B　继续讨论，注明希望修改的内容。','','两项均不代表同意开展研究、采集数据或自动进入下一模块。']
    return '\n'.join(lines)+'\n'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(d,root):
    text=render(d)
    base=Path(root)/d['code']
    base.mkdir(parents=True,exist_ok=True)
    n=max([int(p.name[1:]) for p in base.glob('R*') if p.name[1:].isdigit()]+[0])+1
    prev=digest(base/f'R{n-1:03}'/'input.json') if n>1 else '无'
    p=base/f'R{n:03}';p.mkdir()
    (p/'input.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
    (p/'draft.md').write_text(text.replace('草案 ｜','草案 '+p.name+' ｜')+'\n上一版输入 SHA-256　'+prev+'\n',encoding='utf8')
    return p
def feedback(p,answer,note):
    require(answer in ('A','B'))
    entry={'choice':{'A':'确认讨论基线','B':'继续讨论'}[answer],'note':clean(note) if note else '未提供','utc':datetime.now(timezone.utc).isoformat(),'draft':digest(p/'draft.md'),'input':digest(p/'input.json')}
    with (p/'response.json').open('x',encoding='utf8') as f:json.dump(entry,f,ensure_ascii=False,indent=2)
def blank(code,story):
    return dict(code=code,story=story,summary='仅记录原意，等待语义整理',sources={'U1':'本次自由陈述'},items=[],priority=[],choices={},change='原始录入')
if __name__=='__main__':
    try:
        if len(sys.argv)>1:
            d=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
        else:
            story=input('请自由描述研究思路，仅限非敏感信息 > ')
            d=blank(input('本地项目英文代号 > '),story)
        root=Path.home()/'CohortFDE-Scope-RC2'
        p=save(d,root)
        print((p/'draft.md').read_text(encoding='utf8'),p)
        if d['items']:
            action=input('本人选择 A 确认讨论基线，B 继续讨论，回车暂不决定 > ').strip().upper()
            if action:feedback(p,action,input('可选填修改点或理由，不含敏感信息 > '))
    except (ValueError,TypeError,KeyError,OSError):
        sys.exit('请检查输入字段、来源、疑似标识及路径。未授权任何操作。')
