"""Cohort FDE 03 RC2. Planning only. Python 3.10+ standard library."""
import csv,io,json,math,sys,hashlib
from datetime import datetime,timezone
from pathlib import Path
from statistics import NormalDist
from html import escape
Z=NormalDist()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def num(x):
    need(type(x) in (float,int) and math.isfinite(x),'参数须为有限数')
    return x
def prob(x):
    need(0<num(x)<1,'概率须在 0 和 1 之间')
    return x
def ratio(x):
    need(num(x)>0 and x!=1,'效应比须为正且不等于 1')
    return math.log(x)
def power(z,d):
    return Z.cdf(d-z)+Z.cdf(-d-z)
def rr_variance(a):
    # Fixed horizon modified Poisson, robust sandwich for intercept + one slope.
    b=ratio(a['rr']);unit=num(a['unit']);ref=num(a['reference']);p=prob(a['p_ref'])
    need(unit>0 and len(a['grid'])>=2,'单位和暴露分布需核对')
    rows=[]
    for x,w in a['grid']:
        t=(num(x)-ref)/unit
        mu=prob(p*math.exp(b*t))
        need(0<num(w)<=1,'权重须为正')
        rows.append((t,w,mu))
    need(abs(sum(w for t,w,m in rows)-1)<1e-9,'暴露权重和须为 1')
    avg=sum(w*m for t,w,m in rows)
    c=sum(t*w*m for t,w,m in rows)/avg
    den=sum(w*m*(t-c)**2 for t,w,m in rows)
    need(den>1e-14,'暴露变异不足')
    return sum(w*m*(1-m)*(t-c)**2 for t,w,m in rows)/den**2,avg
SPEC={'rr':['unit','reference','p_ref','rr','grid','loss','power'],
      'cox':['unit','hr','sd','r2','event_yield','power'],
      'groups':['p0','p1','loss','power'],'precision':['p','halfwidth','loss']}
def calculate(method,a):
    need(method in SPEC,'方法需专项设计')
    need(set(a)==set(SPEC[method]+['alpha','capacity']),'缺少参数或含多余参数，勿重复扣损耗')
    alpha=prob(a['alpha']);cap=a['capacity']
    need(.000001<=alpha<=.2 and type(cap)==int and cap>=2,'检查双侧 α 或人数上限')
    u=Z.inv_cdf(1-alpha/2)
    if method!='precision':
        need(.5<prob(a['power'])<1,'检查目标效能')
        v=Z.inv_cdf(a['power'])
    if method!='cox':
        keep=1-num(a['loss']);need(0<keep<=1,'检查不可分析比例')
    result={}
    if method=='precision':
        p=prob(a['p']);h=prob(a['halfwidth'])
        n=math.ceil(u*u*p*(1-p)/h**2)
        need(n*min(p,1-p)>=10,'预期小格数过少，改用专门区间设计')
        result.update(可分析人数=n,招募人数=math.ceil(n/keep),容量下半宽=u*math.sqrt(p*(1-p)/(cap*keep)))
    elif method=='groups':
        x,y=prob(a['p0']),prob(a['p1']);p=(x+y)/2
        b=abs(y-x);need(b>0,'组间风险须不同')
        s0=math.sqrt(2*p*(1-p));s1=math.sqrt(x*(1-x)+y*(1-y))
        n=math.ceil(((u*s0+v*s1)/b)**2)
        need(n*min(x,y,1-x,1-y)>=10,'预期小格数过少，需专项设计')
        delta=b*math.sqrt((cap//2)*keep)
        result.update(每组可分析=n,招募人数=2*math.ceil(n/keep),容量下效能=Z.cdf((delta-u*s0)/s1)+Z.cdf((-delta-u*s0)/s1))
    elif method=='cox':
        b=ratio(a['hr']);e=prob(a['event_yield']);sd=num(a['sd']);step=num(a['unit']);r=num(a['r2'])
        need(0<=r<1 and sd>0 and step>0,'核对 SD、单位和 R²')
        k=abs(b)*sd/step*math.sqrt(1-r)
        d=math.ceil(((u+v)/k)**2)
        result.update(所需事件=d,招募人数=math.ceil(d/e),容量下效能=power(u,k*math.sqrt(cap*e)))
    else:
        var,p=rr_variance(a);k=abs(ratio(a['rr']))/math.sqrt(var)
        n=math.ceil(((u+v)/k)**2)
        result.update(可分析人数=n,招募人数=math.ceil(n/keep),预计可分析事件=n*p,容量下效能=power(u,k*math.sqrt(cap*keep)))
    result['容量差额']=cap-result['招募人数']
    return result
def safe(x):
    return escape(' '.join(str(x).split())).replace('|','／')
ROUTES={('continuous','RR'):'rr',('continuous','HR'):'cox',('two_groups','risk_difference'):'groups',('single','proportion'):'precision'}
AUDIT={'selection':'来源、招募及应答机制','measurement':'测量可比性和工具误差','confounding':'混杂、中介和碰撞变量','followup':'失访、竞争事件与结局缺失','timing':'时间顺序与反向因果','ascertainment':'结局判定与检出机会'}
def review(cfg,scope=None,fields=None):
    method=cfg['method'];rows=cfg['scenarios']
    need(cfg['mode'] in ('simulation','planning') and isinstance(rows,list),'模式或情景格式错误')
    need(cfg['question'].strip() and cfg['horizon'].strip(),'需说明研究问题与期限')
    label='模拟情景，不能用作实际招募依据' if cfg['mode']=='simulation' else '研究设计讨论稿，须统计师复核'
    lines=['# 03　研究设计与效能评估','','**'+label+'**','',safe(scope['summary'] if scope else cfg['question']),'','观察期　'+safe(cfg['horizon']),'','## 研究设计核查','']
    blockers=[]
    expected=ROUTES.get((cfg['exposure_shape'],cfg['estimand']))
    if expected!=method and method in SPEC:blockers.append('方法与暴露形式或目标量不一致，退回研究者核对。')
    if cfg['mode']=='planning':
        for key,title in AUDIT.items():
            status=cfg.get('checks',{}).get(key,'unknown')
            need(status in ('unknown','flag','reviewed'),'检查项状态错误')
            if status!='reviewed':lines.append('- '+title+(' · 已发现问题' if status=='flag' else ' · 待核实'))
            if status=='flag':blockers.append(title+'需先处理。')
        if any('模拟' in str(t['sources']) for t in rows):blockers.append('项目情景含模拟来源，分开演练。')

    if scope:
        need(scope['summary']==cfg['question'],'上游研究问题已变化，请重新核对设计')
        for f,s,v,src in scope['items']:
            if s in ('待核','冲突','候选'):
                lines.append('- '+safe(f)+' · '+safe(s)+' · '+safe(v))
                if s=='冲突':blockers.append('01 有未决冲突')
    missing=[]
    if fields is not None:
        for k in cfg.get('required_fields',[]):
            if k not in fields:missing.append(k)
        lines+=['','02 字典未覆盖的项目候选项　'+('、'.join(map(safe,missing)) or '本次映射无缺列；实际质量未核实。')]
    lines+=['','## 偏倚与变量复核','','|风险|为什么可能影响解释|核查与处理|回到|','|---|---|---|---|']
    for row in cfg['bias']:
        need(len(row)==4,'偏倚记录需四列')
        lines.append('|'+'|'.join(map(safe,row))+'|')
    lines+=['','## 计算与依据','']
    if method not in SPEC:blockers.append('尚未确定目标量或需专项方法，不能套用现有公式。')
    if cfg.get('complexities'):blockers+=list(cfg['complexities'])
    if not rows:blockers.append('未提供完整情景。')
    results=[]
    if not blockers:
        for row in rows:
            a=row['params'];refs=row['sources']
            blank=[k for k in SPEC[method]+['alpha','capacity'] if a.get(k) is None or not isinstance(refs.get(k),str) or not refs[k].strip()]
            if blank:
                lines.append('- 暂停计算，缺少数值或来源　'+', '.join(blank));continue
            out=calculate(method,a)
            results.append(dict(name=row['name'],method=method,params=a,sources=refs,result=out))
        if results:
            lines+=['方法　'+method+'。容量差额为可招募上限减估算所需人数。效能是给定设计假设的前瞻性近似。','','|情景|招募人数|可分析人数或事件|容量|容量下效能或半宽|容量差额|','|---|---:|---|---:|---:|---:|']
            for t in results:
                o=t['result'];q=next(k for k in o if k in ('所需事件','每组可分析','可分析人数'))
                val=f"{o['容量下效能']:.1%}" if '容量下效能' in o else f"半宽 {o['容量下半宽']:.4f}"
                lines.append(f"|{safe(t['name'])}|{o['招募人数']}|{q} {o[q]}|{t['params']['capacity']}|{val}|{o['容量差额']:+d}|")
            for t in results:
                lines+=['','### '+safe(t['name']),'']+['- '+k+' = '+safe(v)+' · '+safe(t['sources'][k]) for k,v in t['params'].items()]
    lines+=['- '+safe(b) for b in blockers]
    lines+=['','## 研究者决定','']+['- '+safe(x) for x in cfg['next']]
    lines+=['','本报告不批准招募、不裁决终点、不自动调整变量。方法假设及推导见 references/methods.md。']
    return '\n'.join(lines)+'\n',results
def run(config,scopefile=None,dictionary=None,root='outputs'):
    blobs={'config':Path(config).read_bytes()}
    scope=fields=None
    if scopefile:
        blobs['scope']=Path(scopefile).read_bytes();scope=json.loads(blobs['scope'])
    if dictionary:
        blobs['dictionary']=Path(dictionary).read_bytes()
        fields=[r['field'] for r in csv.DictReader(io.StringIO(blobs['dictionary'].decode('utf-8-sig')))]
        need(fields and len(fields)==len(set(fields)),'字典空白或重复')
    cfg=json.loads(blobs['config'])
    text,results=review(cfg,scope,fields)
    out=Path(root)/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out.mkdir(parents=True)
    (out/'report.md').write_text(text,encoding='utf8')
    record=dict(version='03-RC2',mode=cfg['mode'],results=results,hashes={k:hashlib.sha256(v).hexdigest() for k,v in blobs.items()})
    (out/'results.json').write_text(json.dumps(record,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    return out
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('config');p.add_argument('--scope');p.add_argument('--dictionary');a=p.parse_args()
    try:print(run(a.config,a.scope,a.dictionary))
    except (ValueError,OverflowError,KeyError,TypeError,OSError,ZeroDivisionError) as e:sys.exit('请核对输入与方法适用性。'+str(e))
