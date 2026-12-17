// Offline logic tests with a minimal DOM double. No browser rendering.
const fs=require('fs'),assert=require('node:assert/strict'),vm=require('node:vm')
process.chdir(__dirname)
let html=fs.readFileSync('Skill05-Pilot.html','utf8')
class Element {
 constructor(){this.children=[];this.dataset={};this.raw='';this.selectedIndex=0}
 set value(v){this.raw=String(v)}
 get value(){return this.options?this.options[this.selectedIndex]:this.raw}
 append(x){this.children.push(x)}
 replaceChildren(){this.children=[]}
 set innerHTML(v){this.firstChild=new Element;this.select=new Element;this.select.options=[...v.matchAll(/<option>(.*?)<\/option>/g)].map(a=>a[1]);this.output=new Element}
 querySelector(k){return this[k]||{}}
 querySelectorAll(){return [...this.firstChild.children.map(l=>l.children[0]),Object.assign(this.select,{dataset:{k:'timing'}})]}
}
let nodes={}
for(let [,k] of html.matchAll(/ id="(\w+)"/g))nodes[k]=new Element
for(let [,k,v] of html.matchAll(/<select id="(\w+)">(.*?)<\/select>/g))nodes[k].options=[...v.matchAll(/<option>(.*?)<\/option>/g)].map(a=>a[1])
const document={getElementById:k=>nodes[k],createElement:()=>new Element,addEventListener(){},querySelectorAll:q=>Object.values(nodes).filter(e=>q==='select'?e.options:!e.options)}
let ctx={document,confirm:()=>true}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],ctx)
function check(k,c){assert.ok(c,k);console.log('PASS',k)}
function report(){ctx.update();return nodes.report.textContent}
check('空白起步',report().includes('待补'))
for(let [i,f] of [[2,'Commute'],[1,'Fiber']]){
 ctx.loadCase(i);let s=report()
 check(f,s.includes('虚构教学示例')&&s.includes('达到登记目标')&&s.includes('尚未决定'))
 fs.writeFileSync('examples/'+f+'.txt',s)
}
check('两轮独立',['8/10','10/10','7/10'].every(x=>report().includes(x)))
for(let [m,g,r,w] of [[2,0,'',true],[3,2,'',true],[4,1,'REF',true],[1,0,'',false],[3,2,'REF',false]]){
 nodes.mode.selectedIndex=m;nodes.gate.selectedIndex=g;nodes.ref.value=r;check('提示 '+[m,g,r],report().includes('暂停涉及')===w)
}
let d={name:'A',base:'B',success:'C',target:'90',timing:'观察前约定',basis:'D'}
for(let [n,x,t,w] of [['0','0','90','分母为零'],['1','2','90','计数无效'],['10','-1','90','计数无效'],['10','1.5','90','计数无效'],['','2','90','分子或分母缺失'],['10','9','90','达到登记目标'],['3','2','66.6667','低于登记目标'],['10','9','101','目标待核'],['10','0','90','低于登记目标'],['10','8','','目标待核'],['','','','未录入']])check([n,x,t],ctx.score({...d,target:t},n,x,'SIM').includes(w))
for(let key of ['name','success','base','basis','timing'])check(key,!ctx.score({...d,[key]:''},'10','10','SIM').includes('达到登记目标'))
check('缺来源',ctx.score(d,'10','10','').includes('待补'))
check('事后目标',ctx.score({...d,timing:'观察后提出'},'10','10','SIM').includes('仅描述'))
ctx.add({});check('增项',report().includes('未命名'))
let rows=fs.readFileSync('examples/scenarios.csv','utf8').trim().split('\n').slice(1).map(x=>x.split(','))
check('演练总量',rows.length===10)
check('回顾期首轮',rows.filter(x=>x[1]==='1').length===8)
check('回顾期复测',rows.filter(x=>x[2]==='1').length===10)
check('基线分流',rows.filter(x=>x[3]===x[4]).length===7)
check('通勤分流',rows.filter(x=>x[5]===x[6]).length===9)
