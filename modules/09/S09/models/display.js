const fixed=(v,m=3)=>v.toFixed(m),interval=(v,fac=1)=>v.map((z,i)=>(i===0?'':i===1?'（':' 至 ')+fixed(z*fac)).join('')+'）';
const labels=['全体 · 调整','亚组 G0','亚组 G1','全体 · 未调整','限制范围 · 调整'];
function modelText(r){
 const unit=r.type==='logit'?'OR':'HR';
 let s=['虚构队列　N = 1,200　事件 271　随访 3 年','线性模型每高 5 克/日　'+unit+'（95% CI）',...r.forest.map((v,i)=>labels[i]+'　'+v.events+'/'+v.n+'　'+interval(v.ci)),
 '线性交互检验 P = '+fixed(r.interaction,4)+'　样条非线性检验 P = '+fixed(r.nonlinear,4),
 '样条对比　'+(r.ref+5)+' 相对 '+r.ref+' 克/日　'+unit+' '+interval(r.contrast)];
 if(r.standard){let z=r.standard;s.push('按模拟人群的 Z、G 分布标准化，三年风险从 '+fixed(100*z.from,2)+'% 至 '+fixed(100*z.to,2)+'%','风险差 '+interval(z.rd,100)+' 个百分点　风险比 '+interval(z.rr))}
 else s.push('HR 表示瞬时发生率之比，须结合比例风险诊断。网页未实现该诊断。');
 s.push('以上为合成数据的关联演练。两项检验均为探索性，未校正多重性。图为点态区间。');
 return s.join('\n')
}
function plots(r){
 let unit=r.type==='logit'?'OR':'HR',f=r.forest,cv=r.curve;
 let out='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 795" width="840" height="795" style="max-width:100%;height:auto;font-family:Arial,Microsoft YaHei,sans-serif;background:white" role="img" aria-label="虚构数据的森林图和限制性立方样条曲线"><rect width="840" height="795" fill="white"/>';
 const text=(x,y,t,size=16,color='#16374a',anchor='start')=>out+='<text x="'+x+'" y="'+y+'" font-size="'+size+'" text-anchor="'+anchor+'" fill="'+color+'">'+t+'</text>';
 const line=(x,y,a,b,c='#d7e3e2',w=1,dash='')=>out+='<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+c+'" stroke-width="'+w+'" stroke-dasharray="'+dash+'"/>';
 text(28,38,'01   每高 5 克/日的线性关联',22);text(810,38,'模拟数据   /   '+unit,16,'#087568','end');
 text(28,79,'模型与人群');text(174,79,'事件 / 人数');text(640,79,unit+' 和 95% CI');
 let X=v=>318+285*Math.log(v/.7)/Math.log(1.25/.7);
 for(let tick of [.7,.8,1,1.2]){line(X(tick),91,X(tick),313,tick===1?'#aa6440':'#d7e3e2',1,'4 3');text(X(tick),336,tick,15,'#476575','middle')}
 f.forEach((a,i)=>{let y=114+i*44;let [p,l,h]=a.ci;text(28,y+5,labels[i]);text(174,y+5,a.events+' / '+a.n);line(X(l),y,X(h),y,'#02796d',3);
 out+='<circle cx="'+X(p)+'" cy="'+y+'" r="6" fill="#123548"/>';text(635,y+5,interval(a.ci),15)});
 text(28,368,'交互检验 P = '+fixed(r.interaction,4)+'     ·     横轴为对数尺度，竖线表示比值 1。',16,'#456575');
 line(28,391,812,391);text(28,430,'02   限制性立方样条',22);
 text(810,430,'参照 '+r.ref+' 克/日   ·   非线性 P = '+fixed(r.nonlinear,4),16,'#087568','end');
 let low=Math.floor(Math.min(...cv.map(v=>v[2]))*10)/10,high=Math.ceil(Math.max(...cv.map(v=>v[3]))*10)/10;
 const xx=v=>82+(v-10)*23.5,yy=v=>693-(v-low)/(high-low)*215;
 for(let i=0;i<5;i++){let v=low+(high-low)*i/4;line(82,yy(v),787,yy(v));text(69,yy(v)+5,v.toFixed(2),14,'#456575','end')}
 text(28,462,unit,16);
 let poly=(rows,k)=>rows.map(v=>xx(v[0])+','+yy(v[k])).join(' ');
 out+='<polygon fill="#b3ded9" fill-opacity="0.65" points="'+poly(cv,2)+' '+poly([...cv].reverse(),3)+'"/>';
 line(82,yy(1),787,yy(1),'#aa6440',1.5,'5 4');line(xx(r.ref),478,xx(r.ref),693,'#7a9099',1,'5 4');
 out+='<polyline fill="none" stroke="#006a61" stroke-width="3" points="'+poly(cv,1)+'"/>';
 for(let t=10;t<=40;t+=5)text(xx(t),719,t,14,'#456575','middle');
 text(430,750,'模拟摄入量（克/日）',16,'#16374a','middle');text(28,781,'阴影为点态 95% 置信区间。所有数值均为算法演练，不能用于健康建议。',15,'#456575');
 return out+'</svg>'
}
