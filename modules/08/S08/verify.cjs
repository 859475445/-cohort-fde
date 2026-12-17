const fs=require('fs'),assert=require('node:assert/strict'),vm=require('vm');process.chdir(__dirname)
const html=fs.readFileSync('Skill08-Assay.html','utf8'),scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]),ctx=vm.createContext({})
vm.runInContext(scripts[0],ctx)
const {from07,trial,verify,evaluate,revise,removeGroup}=ctx
let n=0
function test(name,val){assert.ok(val,name);console.log(++n,name)}
const archive=()=>JSON.parse(fs.readFileSync('examples/Upstream-R002.json'))
function act(f){let x=trial(2);f(x);return evaluate(x)}
function flag(f,s){return act(f).flags.some(v=>v.includes(s))}
for(let [i,name] of ['Blank','Records','Balanced','Confounded','From07'].entries()){
 let x=i===4?from07(archive()):trial(i),json=JSON.stringify(x,null,2),t=evaluate(x)
 test('恢复 '+name,evaluate(verify(JSON.parse(json))).report===t.report)
 fs.writeFileSync('examples/'+name+'.json',json);fs.writeFileSync('examples/'+name+'.txt',t.report)
}
let up=from07(archive())
test('最新修订',up.origin.id.includes('R002')&&up.base.version==='V2')
test('不自动选择',up.base.path==='暂缓判断')
test('来源问题',evaluate(up).report.includes('04 方案 V1'))
test('保留演练',up.demo)
up.base.path='拟新增检测'
test('实物冲突',evaluate(up).flags.some(v=>v.includes('实物检测路径')))
for(let f of [b=>b.versions.reverse(),b=>b.versions[1].data.demo=false,b=>b.id='X',b=>b.versions[1].parent='X']){
 let b=archive();f(b);assert.throws(()=>from07(b));test('拒绝错误档案',true)
}
test('仅复用',evaluate(trial(1)).price===null)
test('暂缓',evaluate(trial(0)).total===null)
test('切换路径隐藏旧计算',act(x=>x.base.path='仅复用已有结果').price===null)
test('总数',act(()=>{}).total===80)
test('容量',act(()=>{}).cards[1][1]==='80 位')
test('预算',act(()=>{}).price===9000)
test('小数',act(x=>x.cost.unit='100.01').price===9000.8)
test('低预算',flag(x=>x.cost.budget='8000','超预算'))
test('单价负值',act(x=>x.cost.unit='-1').price===null)
test('单价精度',act(x=>x.cost.unit='1.001').price===null)
test('单价缺失',act(x=>x.cost.unit='').price===null)
test('容量不足',flag(x=>x.lots[0].capacity='39','超容量'))
test('预留未填',flag(x=>x.lots[0].reserve='','补全批次'))
test('零质控',flag(x=>x.lots[0].qc='0','质控或预留'))
test('批次重名',flag(x=>x.lots[0].label='L2','补全批次'))
test('分组重名',flag(x=>x.groups[0].label='B','唯一代号'))
test('分配不一致',flag(x=>x.lots[0].allocation[0]='2','分配合计'))
test('全体设计',flag(x=>x.design.strategy='全体符合条件者','全体设计不一致'))
test('分层抽样',act(()=>{}).report.includes('40.00%'))
test('复杂设计不算比例',!act(x=>x.design.strategy='复杂抽样或其他').report.includes('40.00%'))
test('平衡',act(()=>{}).report.includes('相对分布一致'))
test('完全混杂',evaluate(trial(3)).report.includes('完全重合'))
test('局部不平衡',flag(x=>{x.lots[0].allocation=['25','15'];x.lots[1].allocation=['15','25']},'分布不一致'))
test('外部合作',flag(()=>{},'协议版本'))
test('内部跳过',!flag(x=>x.quality.partner='机构内部','协议版本'))
for(let v of ['-1','0.5','101','','3e2'])test('不合规人数 '+v,act(x=>x.groups[0].planned=v).total===null)
for(let f of [x=>x.id=1,x=>x.lots[0].allocation.pop(),x=>x.base.path='bad',x=>x.demo='true',x=>x.review.due='2026-02-29']){
 let x=trial(2);f(x);assert.throws(()=>verify(x));test('拒绝异常快照',true)}
let x=trial(2);x.review.platform='SIM';revise(x,'调整分组');test('变更重审',!x.review.platform&&x.history[0].includes('SIM'))
removeGroup(x,0);test('分配同步',x.lots.every(t=>t.allocation.length===1))
class E{constructor(){this.children=[]}append(...a){this.children.push(...a)}add(a){this.append(a)}replaceChildren(){this.children=[]}click(){this.onclick?.()}}
let ids=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(x=>[x[1],new E()]))
Object.assign(ctx,{document:{getElementById:k=>ids[k],createElement:()=>new E()},Option:E,confirm:()=>true})
vm.runInContext(scripts[1],ctx)
test('始于空白',ids.additional.hidden)
ids.mixed.click();test('开启新增路径',!ids.additional.hidden&&ids.groups.children.length===2)
ids.addgroup.click();test('增加组',ids.groups.children.length===3)
ids.addlot.click();test('增加批次',ids.lots.children.length===3)
ids.bad.click();test('混杂提示',ids.flags.textContent.includes('完全重合'))
ids.existing.click();test('跳过样本',ids.additional.hidden)
ids.blank.click();test('清空',!ids.out.textContent.includes('DEMO'))
test('仅一批有分配',!act(x=>{x.lots[0].allocation=['40','40'];x.lots[0].capacity='100';x.lots[1].allocation=['0','0']}).report.includes('相对分布一致'))
test('仅记录路径与实物范围差异',(()=>{let v=from07(archive());v.origin.material='涉及实物样本';v.base.path='仅复用已有结果';return evaluate(v).flags.some(y=>y.includes('实物范围不同'))})())
