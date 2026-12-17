const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');process.chdir(__dirname);
const html=fs.readFileSync('Skill07-Readiness-RC3.html','utf8'),scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1])
const ctx=vm.createContext({});vm.runInContext(scripts[0],ctx)
let {example,assess,modify,validate}=ctx,n=0
function test(s,x){assert.ok(x,s);console.log(++n,s)}
function run(fn){let x=example(2);fn(x);return assess(x)}
for(let [i,file] of ['Blank','Fiber','Commute'].entries()){
 let x=example(i),v=JSON.stringify(x,null,2),t=assess(x);
 test(file+' 快照往返',assess(validate(JSON.parse(v))).report===t.report)
 fs.writeFileSync('examples/'+file+'.json',v);fs.writeFileSync('examples/'+file+'.txt',t.report)
}
test('缺失不自动补齐',assess(example(0)).queue.length===6)
test('模拟分歧优先',assess(example(1)).queue[0].startsWith('数据'))
test('仅数据可登记',assess(example(2)).queue.length===0)
test('齐备仍需人审',assess(example(2)).summary.includes('复核'))
for(let i=0;i<6;i++){
 for(let [k,v] of Object.entries({ref:'',owner:'',scope:'V2',when:'2026-12-18',issued:'2026-12-20',until:'2026-12-16',review:'',gap:'异议',state:'受限或撤回',fact:''})){
 test(i+' 缺口 '+k,run(x=>x.rows[i][k]=v).queue.length===1)
 }}
test('仅样本可不适用',run(x=>x.h.material='涉及实物样本').queue.length===1)
test('无样本与检测冲突',run(x=>x.h.purpose='专项检测准备').top.length)
test('到期日包含当天',!run(x=>x.rows[2].until=x.h.asof).queue.length)
test('闰日无效',run(x=>x.rows[2].when='2026-02-29').queue.length===1)
test('确认意见不能消除问题',run(x=>{x.o.choice='确认当前工作单';x.rows[5].state='存在冲突'}).queue.length===1)
let x=example(2);modify(x,-1,'version','V2')
test('变更版本后全部重审',assess(x).queue.length===6&&x.rows.every(r=>!r.review))
test('原依据保留',x.hist.join().includes('SIM-R2'))
modify(x,-1,'version','V1');test('回改不复活旧意见',assess(x).queue.length===6)
x=example(2);modify(x,2,'gap','基线待核');modify(x,2,'gap','');test('清空异议仍需重审',assess(x).queue.length===1&&x.hist.join().includes('基线待核'))
test('快照保留记录',validate(JSON.parse(JSON.stringify(x))).hist.length===x.hist.length)
test('复核日期超前',run(y=>modify(y,-1,'asof','2026-11-20')).queue.length===6)
test('逾期跟踪',run(y=>{y.rows[2].gap='争议';y.rows[2].action='核实';y.rows[2].due='2026-12-16'}).rows[2].problems.includes('整改已逾期'))
for(let f of [x=>x.rows.pop(),x=>x.rows[2].state='不适用（仅数据）',x=>x.h.asof='2026-02-29',x=>x.extra=1,x=>x.hist=[{}],x=>x.format='x']){
 x=example(1);f(x);assert.throws(()=>validate(x));test('拒绝异常快照',true)
}
class E{constructor(){this.children=[]}append(...a){this.children.push(...a)}add(a){this.append(a)}replaceChildren(){this.children=[]}click(){this.onclick?.()}scrollIntoView(){}}
let ids=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(x=>[x[1],new E()]))
Object.assign(ctx,{document:{getElementById:k=>ids[k],createElement:()=>new E()},Option:E,confirm:()=>true})
vm.runInContext(scripts[1],ctx);test('六个面板',ids.tiles.children.length===6)
ids.fiber.click();test('载入缺口',ids.out.textContent.includes('模拟待核'))
ids.tiles.children[2].click();test('展开维度',ids.panels.children[2].open)
ids.commute.click();test('仅数据演练',ids.status.textContent.includes('齐备'))
ids.blank.click();test('重置无残留',!ids.out.textContent.includes('SIM-'))
test('上游未决拦截',run(y=>y.h.open='仍有未决事项').summary.includes('草案'))
test('缺上游核查索引',run(y=>y.h.trace='').summary.includes('草案'))
test('更换用途清除旧索引',run(y=>modify(y,-1,'purpose','方案预审')).top.length)
test('未决冲突并列索引',run(y=>y.rows[0].state='存在冲突').rows[0].problems.includes('补记相反口径及来源'))
const {parseFile,inspect,combine,applyDocs}=ctx,crypto=require('node:crypto');
function parseBuffer(b){return parseFile(b.toString(),crypto.createHash('sha256').update(b).digest('hex'))}
let files=fs.readdirSync('fixtures').map(f=>parseBuffer(fs.readFileSync('fixtures/'+f)));
const all=combine([],files),linkCase=()=>{let m=example(1);m.h.project='FIBER';applyDocs(m,all);return m}
test('识别真实交付格式',all.map(d=>d.slot).join()==='01,02,02Q,03,04,05,06');
let linked=linkCase(),audit=inspect(linked)
test('四组摘要匹配',audit.pass.length===4)
test('识别旧版标记',audit.report.includes('03-RC1')&&audit.report.includes('版本差异'))
test('基线问题表',audit.report.includes('待核或缺依据 7'))
test('统计待计算',audit.report.includes('未输出正式'))
test('试运行复测缺失',audit.report.includes('复测 未录入'))
test('终点争议逾期',audit.report.includes('4 条')&&audit.report.includes('已逾期'))
test('演练摘要可重建',JSON.stringify(all)===JSON.stringify(vm.runInContext('fixtureDocs',ctx)))
test('联动快照往返',assess(validate(JSON.parse(JSON.stringify(linked)))).report===assess(linked).report)
test('保留已有旧版',validate(JSON.parse(fs.readFileSync('examples/Legacy.json','utf8'))).docs.length===0)
for(let f of [()=>combine([],files.concat(files)),()=>parseBuffer(Buffer.from('{}')),()=>parseBuffer(Buffer.from('乱文')),()=>validate({...linked,docs:[{}]}),()=>validate({...linked,tracking:{}})]){
 assert.throws(f);test('拒绝重复或损坏资料',true)}
function changedLink(fn){let m=JSON.parse(JSON.stringify(linked));fn(m);return inspect(m)}
test('范围不符',changedLink(m=>m.docs[0].digest='0'.repeat(64)).stop.length===3)
test('字典不符',changedLink(m=>m.docs[1].dict='0'.repeat(64)).stop.some(x=>x.includes('字典')))
test('计划版本差异',changedLink(m=>m.h.version='V2').stop.some(x=>x.includes('04 方案')))
test('项目差异',changedLink(m=>m.h.project='OTHER').stop.some(x=>x.includes('项目代号')))
test('缺材料',changedLink(m=>m.docs.pop()).stop.some(x=>x.includes('06 缺少')))
test('禁止混用示例',changedLink(m=>m.demo=false).stop.some(x=>x.includes('模拟数据')))
test('截至日不符',changedLink(m=>m.h.asof='2026-11-01').stop.length===2)
test('问题不一致',changedLink(m=>m.docs[4].question='其他问题').stop.length===1)
let rev=example(2);applyDocs(rev,all);test('导入触发全部重审',rev.rows.every(x=>!x.review)&&rev.hist.length>0)
rev.tracking['01'].record='处理索引';applyDocs(rev,all);test('相同文件不重置',!!rev.tracking['01'].record)
modify(rev,-1,'version','V3');test('变更清理联动处理',!rev.tracking['01'].record&&rev.hist.join().includes('处理索引'))
ids.demoLink.click();test('七类联动明细可展开',ids.tasklist.children.length===7)
test('工作单带来源',ids.out.textContent.includes('SHA-256')&&ids.out.textContent.includes('03-RC1'))
ids.blank.click();test('新项目重置联动',!ids.tasklist.children.length)
fs.writeFileSync('examples/Linked.json',JSON.stringify(linked,null,2));fs.writeFileSync('examples/Linked.txt',assess(linked).report)
let alt={...all[1],digest:'1'.repeat(64)};
test('替换 02 后移除旧问题表',!combine(all,[alt]).some(d=>d.slot==='02Q'))
test('替换 02 同批新问题表可保留',combine(all,[alt,all[2]]).some(d=>d.slot==='02Q'))
ctx.crypto=crypto.webcrypto;ctx.TextDecoder=TextDecoder;
(async()=>{
 let ff=fs.readdirSync('fixtures').map(f=>{let b=fs.readFileSync('fixtures/'+f);return {size:b.length,arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}});
 let imported=combine([],await ctx.readDocs(ff));
 test('文件字节和浏览器摘要接口',JSON.stringify(imported)===JSON.stringify(all));
 await assert.rejects(ctx.readDocs([{size:17000000}]));test('超限拒绝',true)
})().catch(e=>{console.error(e);process.exitCode=1})
const {commit,validateBook,reopen,diff,overview,propose,guardProject,roleSuggestions,demoArchive}=ctx
let bk=demoArchive(),copy=x=>JSON.parse(JSON.stringify(x)),latest=()=>copy(bk.versions[1].data);
test('归档两版',bk.versions.length===2&&bk.versions[0].data.h.version==='V1'&&bk.versions[1].data.h.version==='V2')
test('版本关联',bk.versions[1].parent===bk.versions[0].uid)
test('保存还原',JSON.stringify(validateBook(copy(bk)))===JSON.stringify(bk))
test('重复下载不增版',commit(bk,latest(),'')===bk)
test('差异展示方案',diff(bk.versions[0].data,latest()).some(s=>s.includes('V1 → V2')))
test('单轮汇总不改版本',!overview(latest(),bk).dirty)
test('总览逾期',overview(latest(),bk).todo.some(s=>s.includes('2026-12-16')))
test('七类材料展示',overview(latest(),bk).steps.length===7)
test('保留原标记',overview(latest(),bk).report.includes('03-RC1'))
test('编号含档案与修订',overview(latest(),bk).id.includes('FIBER / R002'))
const now='2026-12-17T09:00:00Z'
let a3=latest();modify(a3,3,'gap','核对精度');let b3=commit(bk,a3,'核对精度','A00000000003',now)
test('新版本不改变旧记录',bk.versions.length===2&&b3.versions.length===3)
a3.rows[3].gap='后续更改'
test('保存副本独立',b3.versions.at(-1).data.rows[3].gap==='核对精度')
test('草稿状态',overview(a3,b3).dirty)
for(let [key,fn] of [['代号',b=>b.versions[0].data.h.project='other'],['演练',b=>b.versions[1].data.demo=false],['顺序',b=>b.versions.reverse()],['缺父版',b=>b.versions[1].parent=''],['重复序号',b=>b.versions[1].seq=1],['重复标识',b=>b.versions[1].uid=b.versions[0].uid],['缺说明',b=>b.versions[0].reason=''],['缺材料结构',b=>b.versions[0].data.rows=[]]]){
 let z=copy(bk);fn(z);assert.throws(()=>validateBook(z));test('拒绝异常档案 '+key,true)
}
assert.throws(()=>commit(bk,a3,'','A00000000003',now));test('变更说明必填',true)
assert.throws(()=>guardProject(bk,latest(),[{slot:'04',code:'OTHER'}]));test('拒绝跨项目 04',true)
assert.throws(()=>commit(null,{...latest(),demo:false},'初次','A00000000004',now));test('演练不归入实际项目',true)
let pre=propose(example(0),all)
test('带入范围与版本',pre.project==='FIBER'&&pre.version==='V1'&&pre.question===all[0].question)
test('不覆盖已有值',!Object.keys(propose(latest(),all)).length)
let comm=example(2),real=commit(null,comm,'外部登记','ABCD00000001',now),retry=reopen(real,1)
test('恢复后重审六维',retry.rows.every(r=>!r.review&&!r.when)&&!retry.h.trace&&assess(retry).queue.length===6)
test('恢复不覆盖原审批索引',real.versions[0].data.rows.every(r=>r.review))
let assign=latest();assign.tracking['01'].owner='复核组';assign.tracking['01'].record='SIM-1';
let source=commit(null,assign,'初次','ABCD00000002',now),target=reopen(source,1)
test('同摘要仅带角色',roleSuggestions(target,source)[0][1]==='复核组'&&!target.tracking['01'].record)
target.docs[0].digest='1'.repeat(64)
test('摘要变化不复用',!roleSuggestions(target,source).length)
ids.compareDemo.click();test('演练总览及历史',ids.past.children.length===2&&ids.projectID.textContent.includes('R002'))
ids.past.children[1].click();test('选择旧版对照',ids.changes.textContent.includes('V1 → V2'))
ids.rewind.click();test('旧版生成草稿',ids.projectID.textContent.includes('草稿')&&ids.past.children.length===2)
ids.blank.click();test('不同项目无历史残留',!ids.past.children.length&&!ids.out.textContent.includes('FIBER'))
fs.writeFileSync('examples/Project-R002.json',JSON.stringify(bk,null,2));fs.writeFileSync('examples/Overview.txt',overview(latest(),bk).report)
