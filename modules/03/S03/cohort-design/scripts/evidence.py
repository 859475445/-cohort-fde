"""Extracted evidence -> compatibility review -> optional isolated scenario exercise."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,itertools,json,sys,re
from design import need,num,calculate,safe
dims=dict(population='人群',exposure='暴露',unit='单位',endpoint='结局',years='固定期限',measure='效应量',tool='工具',adjustment='调整集')
def compare(t,r):
    need(re.fullmatch('[A-Za-z0-9_-]+',r['id']) and r['url'].startswith('https://') and r['location'].strip() and r['family'],'缺来源或定位')
    e,l,h=map(num,r['effect'])
    need(0<l<=e<=h and r['measure'] in ('HR','RR','OR'),'核对比值及区间')
    need(type(r['n'])==int and type(r['cases'])==int and 0<=r['cases']<=r['n'] and r['n']>0,'核对人数')
    issues=[]
    if 'parts' in r:
        need(all(type(n)==int and n>=0 for n in r['parts']),'分层人数有误')
        if sum(r['parts'])!=r['n']:issues.append(f"分组和 {sum(r['parts'])}，与正文差 {sum(r['parts'])-r['n']:+d}")
    for k,label in dims.items():
        if t[k] is None or r[k] is None:issues.append(label+'待核')
        elif r[k]!=t[k]:issues.append(label+'不同')
    scale=None
    if r['step'] is None:issues.append('分组对比不能换算斜率')
    elif all(r[k]==t[k] for k in ('exposure','unit','measure')):
        need(num(r['step'])>0 and num(t['step'])>0,'步长错误')
        if r['step']==t['step'] or r['linear'] is True:
            scale=[x**(t['step']/r['step']) for x in (e,l,h)]
        else:issues.append('缺少对数线性依据')
    return dict(id=r['id'],issues=issues,scale=scale,status='仅供讨论' if issues else '候选待人工核实')
def analyze(data):
    rows=data['studies'];t=data['target']
    need(len(rows)>=2 and len(set(r['id'] for r in rows))==len(rows),'需要至少两条独立编号的摘录')
    res=[compare(t,r) for r in rows]
    pairs=[a['id']+' / '+b['id'] for a,b in itertools.combinations(rows,2) if set(a['family'])&set(b['family'])]
    return res,pairs
def scenarios(data,base,source):
    res,_=analyze(data)
    ref=next((x for x in res if x['id']==source),None)
    need(ref and ref['scale'] and data['target']['measure']=='RR','缺可演练的相同尺度 RR')
    need(base['mode']=='simulation' and base['method']=='rr' and base['exposure_shape']=='continuous' and base['estimand']=='RR','禁止直接生成项目参数')
    a=base['scenarios'][0]['params']
    need(a['unit']==data['target']['step'],'比较单位不一致')
    results=[]
    for name,v in zip(['文献点估计','区间下限','区间上限'],ref['scale']):
        out=calculate('rr',dict(a,rr=v)) if abs(v-1)>1e-12 else None
        results.append(dict(label=name,rr=v,simulation=out))
    return results
def run(file,base=None,source=None,root='outputs'):
    raw=Path(file).read_bytes();data=json.loads(raw);res,pairs=analyze(data)
    info=dict(sha256=hashlib.sha256(raw).hexdigest(),comparisons=res,overlap=pairs,confirmed=False)
    lines=['# 03　多文献参数核对与情景演练','',safe(data['question']),'','**未确定正式样本量。** 研究者尚未选择效应量。此处只展示连续 RR 的候选路径，所有参数均待人工核实。' if data.get('pending') else '**供人工核对。** 此表不会确认研究参数。','','## 原始结果与适用性','','|研究|分析人数 / 事件|随访|比较|估计值（95% CI）|','|---|---|---|---|---|']
    for r in data['studies']:
        e,l,h=r['effect']
        lines.append(f"|{safe(r['name'])}|{r['n']} / {r['cases']} {safe(r.get('size_note',''))}|{safe(r['follow'])}|{safe(r['contrast'])}|{r['measure']} {e:.2f}（{l:.2f}–{h:.2f}）|")
    lines+=['','可能重复的数据来源　'+('、'.join(pairs) or '已标注的来源未重合，仍需核实')+'。未合并任何效应。']
    for r,z in zip(data['studies'],res):
        lines+=['','### '+r['id']+'　'+safe(r['name'])+' · '+z['status'],'',f"[核对原文]({r['url']})　"+safe(r['location']),'',safe('；'.join(str(r[k]) for k in ('population','design','tool','unit','distribution','endpoint','ascertain','adjustment'))),'','差异与缺口　'+('、'.join(z['issues']) or '编码一致，仍需核对原文。'),'',safe(r['use'])]
        if z['scale']:
            e,l,h=z['scale'];lines+=['',f"每 {data['target']['step']} {safe(r['unit'])} 换算值 {e:.5f}（{l:.5f}–{h:.5f}），仅调整步长，不改变结局或随访窗。"]
    if base:
        raw2=Path(base).read_bytes();b=json.loads(raw2);s=scenarios(data,b,source)
        info.update(simulation=s,base_hash=hashlib.sha256(raw2).hexdigest(),base=b['scenarios'][0]['params'],source=source)
        a=info['base']
        lines+=['','## 文献效应尺度演练 · 其余全部为模拟假设','',f"仅借用 {source} 的尺度进行压力测试。假定对数线性，原比值及区间端点分别取目标步长与原步长之比次幂。区间端点不能解释为目标人群的上下界，也不是建议招募范围。",'','其他假设　'+f"双侧 α {a['alpha']}，目标效能 {a['power']:.0%}，可招募 {a['capacity']} 人，不可分析比例 {a['loss']:.0%}。参考值 {a['reference']} 对应风险 {a['p_ref']:.0%}。暴露取值及权重为 "+'、'.join(f"{x}（{w:.0%}）" for x,w in a['grid']),'','|情景|RR|模拟招募人数|容量下效能|','|---|---:|---:|---:|']
        for item in s:
            o=item['simulation'];lines.append(f"|{item['label']}|{item['rr']:.5f}|"+(f"{o['招募人数']}|{o['容量下效能']:.1%}|" if o else '无差异|不可用|'))
    lines+=['','## 人工复核','','分别记录拟采纳或不采纳的参数、出处、同口径理由及所需补证。未确认项不回写。请保留当前版本，另建修订稿。']
    p=Path(root)/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');p.mkdir(parents=True)
    (p/'Evidence-Review.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    (p/'audit.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    return p
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('file');p.add_argument('--exercise',nargs=2)
    args=p.parse_args()
    print(run(args.file,*(args.exercise or [])))
