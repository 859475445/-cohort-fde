const fs=require('fs'),assert=require('node:assert/strict'),vm=require('vm'),crypto=require('node:crypto');process.chdir(__dirname)
const html=fs.readFileSync('Skill10-Delivery.html','utf8'),scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]),ctx=vm.createContext({})
vm.runInContext(scripts[0],ctx)
const {assess,example,fresh,change,validate,importSet,cents}=ctx
let n=0
function test(name,v){assert.ok(v,name);console.log(++n,name)}
function rejects(name,f){assert.throws(f);test(name,true)}
const files=()=>['07','08','09'].map(k=>{let buf=fs.readFileSync('examples/'+k+'.json');return {data:JSON.parse(buf),hash:crypto.createHash('sha256').update(buf).digest('hex')}})
const act=f=>{let x=example();f(x);return assess(x)}
const flag=(f,s)=>act(f).flags.some(v=>v.includes(s))
for(let [k,x] of Object.entries({Blank:fresh(),Linked:example(),Over:example(true)})){
 let a=JSON.stringify(x,null,2),t=assess(x);
 test(k+' 快照恢复',assess(validate(JSON.parse(a))).report===t.report);
 fs.writeFileSync('examples/'+k+'.json',a);fs.writeFileSync('examples/'+k+'.txt',t.report)
}
let m=importSet(files().reverse())
test('实际三文件与内置演练一致',JSON.stringify(m.source)===JSON.stringify(example().source))
test('三摘要',m.source.refs.filter(s=>s.includes('SHA-256')).length===3)
test('只带上游不代填支出',assess(m).total===null)
test('07 最新版',m.project.version==='V2'&&m.source.refs.some(s=>s.includes('R002')))
test('07 遗留',m.source.gaps.some(s=>s.includes('04 方案 V1')))
test('03 原始标记',m.source.refs.some(s=>s.includes('03-RC1')))
test('09 复核缺口',m.source.gaps.some(s=>s.includes('09 结果位置')))
test('08 缺件待核',importSet(files().filter((_,i)=>i!==1)).source.gaps.some(s=>s.includes('08 依据缺失')))
for(let [k,f] of Object.entries({demo:v=>v[2].data.demo=false,project:v=>v[1].data.base.project='X',version:v=>v[2].data.base.version='V4',question:v=>v[2].data.base.question='X',sequence:v=>v[0].data.versions.reverse(),extra:v=>v.push(v[0]),missing:v=>v.pop(),digest:v=>v[0].hash='bad'})){
 let v=files();f(v);rejects('拦截 '+k,()=>importSet(v))
}
let v=files();v[2].data.origin.id='OLDER';test('修订不一致',importSet(v).source.gaps.some(s=>s.includes('来源修订')))
test('净可用额',assess(example()).total===620000)
test('总超支',assess(example(true)).total===-130000)
test('分项超额',flag(x=>x.costs[0].paid='11000','科目超额'))
test('总额不平',flag(x=>x.project.budget='31000','不平'))
test('未付提示',flag(()=>{},'未付承诺'))
test('分币',cents('0.1')+cents('0.20')===30)
test('明确零值',cents('0')===0)
for(let s of ['','-1','1.001','NaN','1e2',' ','0.','1,000','99999999999'])test('异常金额 '+s,act(x=>x.costs[0].paid=s).total===null)
test('无科目',act(x=>x.costs=[]).total===null)
test('科目重复',act(x=>x.costs[1].name=x.costs[0].name).total===null)
test('币种',act(x=>x.project.currency='?').total===null)
test('目录十二项',m.items.length===12)
test('归档无回执',flag(x=>x.project.purpose='机构归档','无接收回执'))
test('外部须复核',flag(x=>x.project.purpose='对外共享准备','外部共享'))
test('逾期',flag(x=>x.items[0].due='2026-12-16','逾期'))
test('确认不能消除问题',flag(x=>x.handover.choice='确认本轮工作单','上游仍有'))
test('核心不适用',flag(x=>x.items[0].status='不适用','核心范围'))
let x=example();x.handover.review='SIM-R1';x.handover.receipt='SIM-A';change(x,'更新')
test('修改后旧回执移入历史',!x.handover.review&&!x.handover.receipt&&x.history.join().includes('SIM-A'))
for(let f of [x=>x.code=1,x=>x.items.pop(),x=>x.demo=1,x=>x.project.id='DIFF',x=>x.project.date='2026-02-29',x=>x.history=[1],x=>x.costs[0].paid=1,x=>x.items[2].status='无条件通过']){
 let a=example();f(a);rejects('拒绝异常快照',()=>validate(a))
}
class E{constructor(){this.children=[]}append(...a){this.children.push(...a)}add(a){this.append(a)}replaceChildren(){this.children=[]}click(){this.onclick?.()}}
let ids=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(x=>[x[1],new E()]))
Object.assign(ctx,{document:{getElementById:k=>ids[k],createElement:()=>new E()},Option:E,confirm:()=>true,TextDecoder,crypto:crypto.webcrypto})
vm.runInContext(scripts[1],ctx)
ids.case.click();test('显示四项预算',ids.numbers.children.length===4)
ids.more.click();test('添加空行暂停统计',ids.costs.children.length===4&&!ids.numbers.children.length)
ids.over.click();test('超支演练',ids.flags.textContent.includes('1300.00'))
ids.blank.click();test('新建不带旧项目',!ids.out.textContent.includes('FIBER'))
;(async()=>{
 let arr=['07','08','09'].map(k=>{let b=fs.readFileSync('examples/'+k+'.json');return {size:b.length,arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}})
 test('真实字节解析',JSON.stringify((await ctx.read(arr,false)).source)===JSON.stringify(m.source));
 await assert.rejects(ctx.read([{size:33000000}],true));test('文件上限',true)
})().catch(e=>{console.error(e);process.exitCode=1})
