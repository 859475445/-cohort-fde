const fs=require('fs'),assert=require('node:assert/strict'),vm=require('vm');process.chdir(__dirname)
const html=fs.readFileSync('Skill09-Analysis-RC2.html','utf8'),scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]),ctx=vm.createContext({})
vm.runInContext(scripts[0],ctx)
const {read07,attach,example,verify,evaluate,edit,crude}=ctx
let n=0
function test(name,val){assert.ok(val,name);console.log(++n,name)}
const read=f=>JSON.parse(fs.readFileSync('examples/'+f+'.json'))
const linked=()=>{let x=read07(read('Upstream-R002'));attach(x,read('From07'));return x}
const pair=()=>{let x=example(2);x.ran=true;return x}
const check=f=>{let x=pair();f(x);return evaluate(x)}
for(let [name,x] of Object.entries({Blank:example(0),Fiber:example(1),TwoGroups:pair(),Linked:linked()})){
 let text=JSON.stringify(x,null,2);test('恢复 '+name,evaluate(verify(JSON.parse(text))).report===evaluate(x).report)
 fs.writeFileSync('examples/'+name+'.json',text);fs.writeFileSync('examples/'+name+'.txt',evaluate(x).report)
}
test('继承最新档案',linked().origin.id.includes('R002'))
test('关联 08',linked().assay.path==='暂缓判断')
test('保留版本冲突',evaluate(linked()).report.includes('04 方案 V1'))
for(let f of [x=>x.demo=false,x=>x.base.version='V3',x=>x.base.question='other',x=>x.base.project='other']){let y=read('From07');f(y);assert.throws(()=>attach(linked(),y));test('拦截错配',true)}
let z=pair(),t=evaluate(z)
test('RR',Math.abs(t.result.rr-2/3)<1e-12)
test('参照方向',Math.abs(check(x=>{x.summary.e1='30';x.summary.e0='20'}).result.rr-1.5)<1e-12)
test('单位保留',evaluate(example(1)).report.includes('5 克'))
test('连续暴露无粗估计',!check(x=>x.model.exposure='连续变量').result)
test('HR 拦截',!check(x=>x.model.measure='瞬时风险比 HR').result)
test('RD 拦截',!check(x=>x.model.measure='固定期限风险差 RD').result)
test('Cox 提示',check(x=>x.model.method='Cox 比例风险模型').report.includes('Cox 系数'))
for(let [g,k,v] of [['base','timing','已看结果后拟定'],['base','dataset','V2'],['population','window','2 年'],['quality','unresolved','存在分歧'],['approval','planref','SAP-2'],['summary','condition','不满足或不确定'],['summary','b','A'],['approval','branch','涉及新增检测']])test('不计算 '+k,!check(x=>x[g][k]=v).result)
for(let g of ['base','population','model','quality','approval','summary'])for(let k of Object.keys(z[g]))if(k!=='unresolved')test('缺少 '+k,!check(x=>x[g][k]='').result)
for(let e of ['0','4','200','201','-1','2.1','1e2','NaN','9999999999'])test('异常或稀疏 '+e,!check(x=>x.summary.e1=e).result)
test('阈值边界',!!check(x=>x.summary.e1='5').result)
test('非演练需 07',!check(x=>x.demo=false).result)
edit(z,'population','outcome','替代');test('事后修改留痕',z.history.join().includes('首次离职')&&z.history.join().includes('0.66667'))
test('清空旧复核',!z.approval.pi&&!z.approval.stat&&!z.ran)
edit(z,'base','timing','查看结果前拟定');test('不得追认预设',z.base.timing==='已看结果后拟定')
z=pair();edit(z,'summary','e1','21');edit(z,'base','hypothesis','新问题');test('先改计数仍保留时点',z.base.timing==='已看结果后拟定')
for(let f of [x=>x.name='a',x=>x.format='x',x=>x.base.day='2026-02-29',x=>x.model.method='x',x=>x.history=[{}]]){let x=pair();f(x);assert.throws(()=>verify(x));test('异常快照拒绝',true)}
class E{constructor(){this.children=[]}append(...a){this.children.push(...a)}add(a){this.append(a)}replaceChildren(){this.children=[]}click(){this.onclick?.()}}
let ids=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(x=>[x[1],new E()]))
Object.assign(ctx,{document:{getElementById:k=>ids[k],createElement:()=>new E()},Option:E,confirm:()=>true})
vm.runInContext(scripts[1],ctx)
ids.fiber.click();test('隐藏错误入口',ids.run.hidden)
ids.binary.click();test('不自动计算',!ids.run.hidden&&ids.answer.textContent.includes('尚未复算'))
ids.run.click();test('复算显示',ids.answer.textContent.includes('0.66667'))
ids.blank.click();test('无残留',!ids.out.textContent.includes('0.66667'))
let rows=[]
for(let [e1,n1,e0,n0] of [[20,200,30,200],[30,200,20,200],[5,10,5,10],[28,431,104,615],[510,800,690,910],[8,5000,990,1000]])rows.push({e1,n1,e0,n0,...crude({e1,n1,e0,n0})})
fs.writeFileSync('examples/check.json',JSON.stringify(rows,null,2))
z=pair();edit(z,'model','exposure','连续变量');test('变更暴露清理旧表',!z.summary.n1&&z.history.join().includes('200'))
test('手动演练不调用真实模型',!evaluate(example(1)).result)
{
const {analyze,synthetic,plots,modelText,fit}=ctx
let rows=synthetic()
test('可重现',JSON.stringify(rows)===JSON.stringify(synthetic()))
test('人数',rows.length===1200)
test('事件',rows.reduce((s,d)=>s+d.event,0)===271)
fs.writeFileSync('examples/simulated.csv','x,z,g,time,event\n'+rows.map(d=>Object.values(d).join(',')).join('\n'))
for(let method of ['logit','cox']){
 let z=analyze(method),alt=analyze(method,25)
 test(method+' 参考值不影响线性模型',z.forest[0].ci[0]===alt.forest[0].ci[0])
 test(method+' 非线性对比随参考变化',Math.abs(z.contrast[0]-alt.contrast[0])>.01)
 test(method+' 参考点为一',z.curve[20].slice(1).every(v=>v===1))
 test(method+' 区间',z.curve.every(([x,r,a,b])=>a>0&&a<=r&&r<=b))
 test(method+' 亚组分母',z.forest[1].n+z.forest[2].n===1200)
 test(method+' 仅固定期限标准化',!!z.standard===(method==='logit'))
 test(method+' 复杂模型拟合似然',z.models.interaction.log>=z.models.adjusted.log&&z.models.spline.log>=z.models.adjusted.log)
 test(method+' 图无异常值',!plots(z).match(/NaN|Infinity|undefined/))
 test(method+' 截尾分析集',z.forest[4].n===1078)
 for(let r of [10,35])test(method+' 端点 '+r,analyze(method,r).contrast.every(Number.isFinite))
 fs.writeFileSync('examples/'+method+'.json',JSON.stringify(z,null,2))
 fs.writeFileSync('examples/'+method+'.svg',plots(z))
 fs.writeFileSync('examples/'+method+'.txt',modelText(z))
}
for(let r of [9,36,NaN]){assert.throws(()=>analyze('logit',r));test('限制外推',true)}
assert.throws(()=>fit(rows.map(x=>({...x,z:1})),'logit','linear'));test('奇异模型停止',true)
ids.family.value='logit';ids.reference.value='20';ids.fit.click()
test('界面生成图表',ids.graph.innerHTML.includes('svg')&&ids.findings.textContent.includes('风险差'))
ids.reference.oninput();test('改变参考值清除旧图',!ids.graph.innerHTML&&ids.downloads.hidden)
ids.family.value='cox';ids.fit.click();test('界面 Cox 无标准化结果',!ids.findings.textContent.includes('风险差')&&ids.findings.textContent.includes('HR'))
test('演练不跨写项目',!ids.out.textContent.includes('271'))
}
