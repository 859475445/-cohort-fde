"""Aggregate study planning only. No individual records. Python 3.10+."""
from datetime import date,datetime,timezone
from pathlib import Path
from hashlib import sha256
from html import escape
import json,re,argparse
routes={'none':'仅数据，不涉及实物','unknown':'样本必要性待讨论','existing':'已有库存','new':'拟新增采集','both':'库存与新增并行'}
roles={'purpose':'项目负责人','consent':'伦理联络人','withdrawal':'伦理联络人','oversight':'机构管理部门','access':'数据管理员','retention':'样本库负责人','sharing':'合作管理部门','origin':'样本库负责人','collection':'研究协调员','jurisdiction':'机构管理部门'}
titles=dict(zip(roles,['研究用途与必要性','同意范围与二次利用','撤回及已分发材料处置','机构审查依据','权限及记录保护','保留期与处置安排','接收方与共享边界','材料来源与历史用途','新增采集的负担和依据','适用地区及人遗等要求']))
def need(x,msg):
    if not x:raise ValueError(msg)
def exact(d,keys):
    need(type(d)==dict and set(d)==set(keys.split()),'缺字段或出现未允许的字段')
def code(s):
    need(type(s)==str and re.fullmatch('[A-Z][A-Z0-9_-]{1,35}',s),'仅使用非敏感大写代号')
    return s
def clean(s):
    need(type(s)==str and 0<len(s.strip())<=450 and not re.search(r'病历号|住院号|身份证|手机号|@|\d{11}',s),'仅限非敏感项目描述')
    return escape(' '.join(s.split())).replace('|','／')
def assess(d,scope=None):
    exact(d,'project version asof mode question rationale uses transfer checks stock')
    need(d['mode'] in routes and d['transfer'] in ('yes','no','unknown'),'路径或共享状态错误')
    mode=d['mode'];today=date.fromisoformat(d['asof']);proj=code(d['project']);version=code(d['version'])
    q=clean(d['question']);why=clean(d['rationale'])
    if scope is not None:need(scope['summary']==d['question'],'01 研究问题已变更，需回查用途')
    uses=d['uses'];stock=d['stock'];checks=d['checks']
    need(type(uses)==list and type(stock)==list and type(checks)==dict,'输入类型错误')
    need(len(set(code(x) for x in uses))==len(uses),'用途重复')
    need(set(checks)<=set(roles),'未知核查项')
    notes=[];balances=[];register=[]
    def flag(kind,problem,owner,target):
        notes.append(dict(area=kind,issue=problem,owner=owner,return_to=target,status='待核'))
    if scope:
        for k,s,v,refs in scope['items']:
            if k=='special' and s in ('冲突','待核','候选'):
                flag('上游遗留',clean(v),'研究负责人','01')
    if mode in ('unknown','none'):
        need(not stock and not checks and not uses and d['transfer']!='yes','存在实物记录或外送计划，请重新确认路径')
        if mode=='unknown':flag('必要性','先查现有数据能否回答原题，暂不推定需要实物','研究负责人','01 / 02')
    else:
        if not uses:flag('用途','没有明确的用途代号','研究负责人','01')
        if d['transfer']=='unknown':flag('共享','接收方或外送需求待核','合作管理部门','04')
        if mode=='new':need(not stock,'新增路径含已有库存，请改用 both')
        if mode in ('both','existing') and not stock:flag('库存','尚无库存汇总，不能推断为零','样本库负责人','04')
        for k,owner in roles.items():
            if (k=='origin' and mode=='new' or k=='collection' and mode=='existing' or k=='sharing' and d['transfer']=='no') and k not in checks:continue
            if k not in checks:
                flag(titles[k],'未提供依据索引',owner,'01 / 04')
                register.append((titles[k],'—','—','未提供'));continue
            c=checks[k];exact(c,'ref status until version')
            need(c['status'] in ('recorded','unknown','restricted','withdrawn','conflict'),'依据状态错误')
            ref=code(c['ref']) if c['ref'] else '—'
            end=c['until'];enddate=date.fromisoformat(end) if end else None
            problems=[]
            if not c['ref']:problems.append('缺索引')
            if c['version']!=version:problems.append('方案版本不一致')
            if enddate is None:problems.append('有效期或复核日未核')
            elif enddate<today:problems.append('已过登记的复核日')
            if c['status']!='recorded':problems.append({'unknown':'范围待核','restricted':'有限制','withdrawn':'有撤回记录，关联范围待查','conflict':'依据冲突'}[c['status']])
            if problems:flag(titles[k],'、'.join(problems),owner,'01 / 04')
            register.append((titles[k],ref,end or '待核','、'.join(problems) or '仅登记索引'))
    seen=set()
    for row in stock:
        exact(row,'group unit opening received returned issued disposed counted held covered asof')
        key=code(row['group']);unit=code(row['unit'])
        need(key not in seen,'重复汇总组，拒绝重复计数');seen.add(key)
        nums=[row[k] for k in 'opening received returned issued disposed counted held'.split()]
        need(all(type(n)==int and n>=0 for n in nums),'库存仅接受非负整数计数')
        opening,received,returned,issued,disposed,counted,held=nums
        need(type(row['covered'])==list and all(code(x) for x in row['covered']),'用途索引错误')
        exp=opening+received+returned-issued-disposed
        delta=counted-exp
        same=date.fromisoformat(row['asof'])==today
        if not same:flag(key,'盘点日期不同，暂停差额比较','样本库负责人','04')
        if exp<0:flag(key,'账面结果为负，核对计量单位和流水','样本库负责人','04')
        if same and delta:flag(key,f'实盘减账面为 {delta:+d}，核查期间流水和盘点口径','样本库负责人','04')
        if held>counted:flag(key,'限制计数超过实盘，请核实是否重复计数','样本库负责人','04')
        elif held:flag(key,'存在限制记录，须在受控系统逐项复核','样本库负责人','04')
        diff=set(uses)-set(row['covered'])
        if diff:flag(key,'登记用途未覆盖 '+'、'.join(sorted(diff)),'伦理联络人','01 / 04')
        balances.append((key,unit,exp,counted,f'{delta:+d}' if same else '待核',held))
    return dict(project=proj,version=version,asof=today.isoformat(),mode=mode,question=q,why=why,uses=uses,transfer=d['transfer'],register=register,balances=balances,notes=notes,authorization='NOT_EVALUATED')
def report(r):
    mode=r['mode']
    lines=['# 04　样本管理与用途复核工作单','',f"{r['project']} · {r['version']} · {r['asof']} · {routes[mode]}",'',r['question'],'',r['why'],'','**设计讨论稿。系统不授予使用权限，不生成出库清单。**']
    if mode=='unknown':
        lines+=['','## 是否需要使用实物？','','|路径|适用条件|对结论和责任的影响|','|---|---|---|','|仅使用已有记录|现有结果足以支持问题|结论受原记录覆盖和测量时间限制，仍需核实数据权限|','|复用已有库存|有明确增量价值且有可追溯来源|需核对既有用途、代表性及撤回记录|','|拟新增采集|有无法以现有资料回答的独立目的|增加参与负担、成本及审查事项|','','可暂缓、自定义或同时评估库存与新增。先说明缺少哪一项信息会影响原题。']
    elif mode=='none':
        lines+=['','本轮跳过实物库存核查。既有检测结果仍涉及数据使用范围与访问权限，交 01 复核。用途改变时重新打开 04。']
    else:
        lines+=['','用途代号　'+('、'.join(r['uses']) or '待核')+'　｜　拟对外提供　'+r['transfer'],'','## 依据索引','','|核对项|索引|复核日|记录状态|','|---|---|---|---|']
        lines+=['|'+'|'.join(x)+'|' for x in r['register']]
        if r['balances']:
            lines+=['','## 期间汇总核对','','|汇总组|计数单位|账面|实盘|差额|受限计数|','|---|---|---:|---:|---:|---:|']
            lines+=['|'+'|'.join(map(str,x))+'|' for x in r['balances']]
            lines+=['','账面 = 期初 + 新入 + 退回 − 领出 − 处置。受限项已包含在实盘中。不同类别不合并。不得以差额或受限数反推可用量。']
        if mode in ('new','both'):lines+=['','新增部分仅列治理准备事项。研究负责人需说明必要性、替代资料、额外负担、撤回路径与保留安排。']
    lines+=['','## 待办与回流','','|事项|问题|核对角色|模块|','|---|---|---|---|']
    lines+=['|'+'|'.join(x[k] for k in ['area','issue','owner','return_to'])+'|' for x in r['notes']] or ['|未触发显式提示|仍需核对原件与个体限制|机构授权人员|04|']
    return '\n'.join(lines+['','请选择确认本版讨论稿或继续修订。两项均不产生伦理、使用或处置许可。',''])
def run(file,up=None,root='outputs'):
    data={'input':Path(file).read_bytes()}
    if up:data['scope']=Path(up).read_bytes()
    r=assess(json.loads(data['input']),json.loads(data['scope']) if up else None)
    out=Path(root)/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out.mkdir(parents=True)
    r.update(module='04-RC2',hashes={k:sha256(v).hexdigest() for k,v in data.items()})
    (out/'review.md').write_text(report(r),encoding='utf8')
    (out/'audit.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('file');p.add_argument('--scope');a=p.parse_args()
    try:print(run(a.file,a.scope))
    except (KeyError,ValueError,TypeError,OSError):sys.exit('未生成报告。请核对路径、日期、汇总口径和输入约定。')
