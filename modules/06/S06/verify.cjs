const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');process.chdir(__dirname);
const html=fs.readFileSync('Skill06-Followup-RC2.html','utf8')
const scripts=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(x=>x[1])
const ctx=vm.createContext({})
vm.runInContext(scripts[0],ctx)
let {assess,sample,validate}=ctx;
let count=0
function test(name,v){assert.ok(v,name);console.log(++count,name)}
const d=sample(1),evalCase=o=>assess({...d,...o}),warn=(o,t)=>evalCase(o).flags.some(f=>f.includes(t))
for(let [i,name] of [[0,'Blank'],[1,'Fiber'],[2,'Commute']]){
 let x=sample(i),json=JSON.stringify(x,null,2)
 test('可恢复 '+name,JSON.stringify(validate(JSON.parse(json)))===JSON.stringify(x))
 fs.writeFileSync('examples/'+name+'.json',json)
 fs.writeFileSync('examples/'+name+'.txt',assess(x).report)
}
test('空白无比例',!assess(sample(0)).cards.length)
test('完成及待核与失访',evalCase({}).cards.map(x=>x[1].split('/')[0]).join()==='85,80,8,2')
test('开窗不报失访',assess(sample(2)).cards.length===3)
for(let [date,stage] of [['2026-10-31','尚未开窗'],['2026-11-01','窗口内'],['2026-11-30','窗口内'],['2026-12-01','已关窗'],['2026-02-29','日期待核']])test(date,evalCase({asof:date}).stage===stage)
for(let o of [{total:'99'},{total:'101'},{inside:''},{other:'-1'},{outside:'5.0'},{pending:'1e2'},{start:'2026-12-01'},{asof:'2026-10-10'},{rule:''},{source:''},{project:''}])test(JSON.stringify(o),evalCase(o).cards.length===0)
test('零分母',warn(Object.fromEntries(Object.keys(d).filter(k=>/^\d+$/.test(d[k])).map(k=>[k,'0'])),'零'))
test('缺失访依据',evalCase({lossref:''}).cards.length===3)
for(let s of ['权限' ,'退出','死亡','已逾期','未决项'])test(s,warn({},s==='权限'?'机构':s))
test('争议未留依据',warn({issues:[{...d.issues[0],status:'已登记人工结论'}]},'缺少人工'))
test('争议与随访互不相加',evalCase({issues:[]}).cards[3][1]===evalCase({}).cards[3][1])
for(let o of [{format:'RC0'},{name:'unknown'},{issues:[{}]},{mode:'other'},{demo:1}]){assert.throws(()=>validate({...d,...o}));test('拒绝异常快照 '+Object.keys(o)[0],true)}
class E{constructor(){this.children=[];this.style={}}append(...xs){this.children.push(...xs)}add(x){this.append(x)}replaceChildren(...xs){this.children=xs}click(){this.onclick?.()}}
const els=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(x=>[x[1],new E()]))
Object.assign(ctx,{document:{getElementById:k=>els[k],createElement:()=>new E()},Option:E,confirm:()=>true})
vm.runInContext(scripts[1],ctx)
els.fiber.click();test('示例渲染',els.cards.children.length===4)
els.add.click();test('新增争议',els.issues.children.length===2)
els.issues.children[1].children[1].click();test('删除争议',els.issues.children.length===1)
els.work.click();test('切换批次不带入争议',els.issues.children.length===0)
els.blank.click();test('重置',els.cards.children.length===0)
test('拒绝与退出分列',warn({},'本轮拒绝')&&warn({},'退出范围'))
test('逾期待办',warn({due:'2026-12-16'},'待办复核已逾期'))
test('缺责任人',warn({owner:''},'补充待办'))
const {build,checkM,compute,calendar,match}=ctx;const shift=vm.runInContext('shift',ctx)
const demo=build(true),t=compute(demo)
test('三个批次两轮',t.rows.length===6)
test('按日期排序',t.rows.every((x,i)=>!i||x.target>=t.rows[i-1].target))
test('A批次匹配旧版快照',match(demo,t.rows[0],d))
test('B批次窗口内',t.rows[1].stage==='窗口内')
test('C批次未开窗',t.rows.find(x=>x.b.id==='C').stage==='待开窗')
test('闰年',shift('2024-02-28',1)==='2024-02-29')
test('跨年',shift('2026-12-31',1)==='2027-01-01')
test('示例汇总',t.stats[0].includes('2/100')&&t.stats[1].includes('1/100')&&t.why.length===2)
test('任务含争议',t.cal.some(x=>x.includes('逾期')&&x.includes('争议')))
test('任务含待办',t.cal.some(x=>x.includes('2026-12-20')))
test('快照往返',compute(checkM(JSON.parse(JSON.stringify(demo)))).stats.join()===t.stats.join())
function change(f){let m=build(true);f(m);return compute(m)}
for(let [k,v] of [['den','0'],['den','101'],['den','99'],['ever','1'],['now','3'],['ever','101'],['definition',''],['proof',''],['date','2026-12-16'],['now','-1']])test('阻断 '+k+v,!change(m=>m.a[k]=v).stats.length)
test('仅有旧轮次不自动累计',!change(m=>m.a=build().a).stats.length)
test('零失访',change(m=>{m.links=[];m.a.now=m.a.ever='0';m.c=[]}).why[0].includes('无曾失访'))
test('原因不平衡',!change(m=>m.c[1].num='2').why.length)
test('原因重复',!change(m=>m.c[1].label=m.c[0].label).why.length)
test('重复批次',!change(m=>m.b[1].id='A').rows.length)
test('重复轮次',!change(m=>m.r[1].id='W1').rows.length)
test('批次基线改变停用关联',change(m=>m.b[0].base='2026-08-02').stale===1)
test('更改截止日停用关联',change(m=>m.h.cut='2026-12-18').stale===1)
test('无到期批次',!change(m=>{m.h.cut=m.a.date='2026-11-30'}).stats.length)
test('不能将模拟工作单带入自建',!match({...demo,demo:false},t.rows[0],d))
test('拒绝无效天数',!change(m=>m.r[0].early='120').rows.length)
test('计划入组',change(m=>m.b[2].base='2027-01-01').rows.some(x=>x.stage==='计划入组'))
for(let o of [{type:'bad'},{demo:false},{extra:'bad'},{links:demo.links.concat(demo.links)}]){assert.throws(()=>checkM({...demo,...o}));test('拒绝异常多轮快照 '+Object.keys(o)[0],true)}
const ics=calendar(demo)
test('不导出逾期任务',!ics.includes('20261215')&&ics.includes('20261220'))
test('日历不含项目原文或角色',!ics.includes('膳食')&&!ics.includes('协调组')&&!ics.includes('DEMO'))
test('日历事件数',ics.split('BEGIN:VEVENT').length-1===t.tasks.filter(x=>x.date>=demo.h.cut).length)
test('无任务不导出',calendar(build())==='')
vm.runInContext(scripts[2],ctx)
els.demoM.click();test('多轮渲染',els.timeline.children.length===6)
els.sb.click();test('切到单轮',els.multi.hidden&&!els.single.hidden)
els.fiber.click();els.mb.click();test('切回保留内容',els.timeline.children.length===6)
els.newM.click();els.plusB.click();els.plusR.click();els.plusC.click();test('添加批次、轮次及原因',els.batches.children.length===1&&els.rounds.children.length===1&&els.causes.children.length===1)
fs.writeFileSync('examples/Rounds.json',JSON.stringify(demo,null,2));fs.writeFileSync('examples/Rounds.txt',t.report);fs.writeFileSync('examples/Tasks.ics',ics)
const legacy=JSON.parse(fs.readFileSync('examples/Legacy-RC1.json'))
test('真实旧包样例兼容',match(demo,t.rows[0],validate(legacy)))
function lower(separate){
 let m=build(true);m.b=m.b.slice(0,separate?2:1);m.r=m.r.slice(0,separate?1:2);m.links=[];
 m.h.cut=m.a.date='2027-03-20';
 if(!separate)m.a.definition='模拟同批两轮各登记 2 人，已由机构汇总确认是同两人，当前仍失访 1 人。';if(separate)m.b[1].size='100';
 for(let x of compute(m).rows){
 let s={...sample(1),project:x.tag,start:x.start,end:x.end,asof:m.h.cut};
 m.links.push(ctx.bind(m,x.b,x.r,s))
 }
 return m
}
let two=lower(true),repeat=lower(false);
test('同批不同轮不累加',compute(repeat).minDen===100&&compute(repeat).minEver===2&&compute(repeat).stats.length>0)
test('不同批次下限相加',compute(two).minDen===200&&compute(two).minEver===4&&!compute(two).stats.length)
two.a.den='200';test('跨批曾失访低于下限',!compute(two).stats.length)
two.a.ever='4';test('跨批去重汇总复算',compute(two).stats[0].includes('4/200'))
fs.writeFileSync('examples/Repeat.json',JSON.stringify(repeat,null,2))
fs.writeFileSync('examples/Repeat.txt',compute(repeat).report)
