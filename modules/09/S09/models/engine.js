'use strict';
// Fixed synthetic cohort only. No person-level input in the browser.
function synthetic(){
 let s=17122026;
 function U(){s=(1664525*s+1013904223)>>>0;return (s+0.5)/4294967296}
 return Array.from({length:1200},()=>{
 const x=10+30*U(),z=3*U()-1.5,g=+(U()<.5),v=(x-20)/5;
 const rate=.075*Math.exp(-.24*v+.074*v*v+.35*z+.1*g+.09*g*v);
 const t=-Math.log(U())/rate;
 return {x,z,g,time:Math.min(t,3),event:+(t<=3)}
 })
}
const K=[11.5,20.5,29.5,38.5];
function rcs(x){
 const h=k=>Math.max(x-k,0)**3;
 return K.slice(0,2).map(k=>(h(k)-(K[3]-k)/(K[3]-K[2])*h(K[2])+(K[2]-k)/(K[3]-K[2])*h(K[3]))/(K[3]-K[0])**2/5)
}
const dot=(x,y)=>x.reduce((a,v,j)=>a+v*y[j],0),zero=n=>Array(n).fill(0);
function invert(A){
 let n=A.length,B=A.map((r,i)=>r.concat(zero(n).map((_,j)=>+(i===j))));
 for(let i=0;i<n;i++){
 let k=i;for(let j=i+1;j<n;j++)if(Math.abs(B[j][i])>Math.abs(B[k][i]))k=j;
 [B[k],B[i]]=[B[i],B[k]];let d=B[i][i];
 if(!Number.isFinite(d)||Math.abs(d)<1e-10)throw Error('矩阵奇异，停止报告。');
 B[i]=B[i].map(x=>x/d);
 for(let j=0;j<n;j++)if(j!==i){let a=B[j][i];for(let l=0;l<2*n;l++)B[j][l]-=a*B[i][l]}
 }return B.map(r=>r.slice(n))
}
function design(d,type,mode){
 let v=(d.x-20)/5;
 let a=type==='logit'?[1,v]:[v];
 if(mode==='spline')a.push(...rcs(d.x));
 if(mode!=='crude')a.push(d.z);
 if(!['crude','stratum'].includes(mode))a.push(d.g);
 if(mode==='interaction')a.push(v*d.g);
 return a
}
function fit(data,type,mode){
 let rows=data.map(d=>({...d,a:design(d,type,mode)})).sort((a,b)=>b.time-a.time);
 const n=rows[0].a.length;
 function calc(beta){
 let log=0,score=zero(n),info=zero(n).map(()=>zero(n)),s0=0,s1=zero(n),s2=zero(n).map(()=>zero(n));
 for(let i=0;i<rows.length;){
 let j=i,events=0;
 do{
 const {a,event}=rows[j],eta=dot(a,beta);
 if(type==='logit'){
 const p=1/(1+Math.exp(-eta));
 log+=event*eta-Math.max(eta,0)-Math.log1p(Math.exp(-Math.abs(eta)));
 for(let u=0;u<n;u++){
 score[u]+=(event-p)*a[u];for(let w=0;w<n;w++)info[u][w]+=p*(1-p)*a[u]*a[w]}
 }else{
 let r=Math.exp(eta);s0+=r;events+=event;log+=event*eta;
 for(let u=0;u<n;u++){
 score[u]+=event*a[u];s1[u]+=r*a[u];
 for(let w=0;w<n;w++)s2[u][w]+=r*a[u]*a[w]}
 }
 j++
 }while(j<rows.length&&rows[j].time===rows[i].time);
 if(type==='cox'&&events){
 log-=events*Math.log(s0);
 for(let u=0;u<n;u++){
 score[u]-=events*s1[u]/s0;
 for(let w=0;w<n;w++)info[u][w]+=events*(s2[u][w]/s0-s1[u]*s1[w]/s0**2)
 }}
 i=j
 }
 return {log,score,info}
 }
 let coef=zero(n);
 for(let i=0;i<40;i++){
 const {log,score,info}=calc(coef),cov=invert(info);
 if(Math.max(...score.map(Math.abs))<1e-7&&Number.isFinite(log))return {coef,cov,log,n:rows.length,events:rows.reduce((s,r)=>s+r.event,0)};
 const step=cov.map(r=>dot(r,score));let scale=1,c;
 do{c=coef.map((b,j)=>b+step[j]*scale);if(calc(c).log>=log-1e-9)break;scale/=2}while(scale>1e-7);
 coef=c
 }
 throw Error('未收敛，未报告估计。')
}
function ci(f,v,estimate=dot(f.coef,v),exponentiate=true){
 let se=Math.sqrt(Math.max(0,dot(v,f.cov.map(a=>dot(v,a))))),tr=exponentiate?Math.exp:x=>x;
 return [tr(estimate),tr(estimate-1.959963984540054*se),tr(estimate+1.959963984540054*se)]
}
function standardized(f,rows,type,ref,to){
 function mean(x){
 let risk=0,grad=zero(f.coef.length);
 for(let d of rows){
 let a=design({...d,x},'logit',type),p=1/(1+Math.exp(-dot(a,f.coef)));risk+=p;
 a.forEach((z,j)=>grad[j]+=z*p*(1-p))
 }
 return {p:risk/rows.length,v:grad.map(v=>v/rows.length)}
 }
 let a=mean(ref),b=mean(to);
 return {from:a.p,to:b.p,rd:ci(f,b.v.map((z,j)=>z-a.v[j]),b.p-a.p,false),rr:ci(f,b.v.map((z,j)=>z/b.p-a.v[j]/a.p),Math.log(b.p/a.p))}
}
function erfc(x){
 let t=1/(1+0.5*x);
 return Math.min(1,t*Math.exp(-x*x-1.26551223+t*(1.00002368+t*(.37409196+t*(.09678418+t*(-.18628806+t*(.27886807+t*(-1.13520398+t*(1.48851587+t*(-.82215223+t*.17087277))))))))))
}
function analyze(type,ref=20){
 if(!['logit','cox'].includes(type)||!Number.isFinite(ref)||ref<10||ref>35)throw Error('核对模型与参考值。');
 let data=synthetic(),models={},forest=[];
 for(let [key,mode,s] of [['adjusted','linear',data],['g0','stratum',data.filter(d=>!d.g)],['g1','stratum',data.filter(d=>d.g)],['crude','crude',data],['trimmed','linear',data.filter(d=>d.x>=11.5&&d.x<=38.5)],['interaction','interaction',data],['spline','spline',data]]){
 let f=fit(s,type,mode);models[key]=f;
 if(!['interaction','spline'].includes(key))forest.push({key,n:f.n,events:f.events,ci:ci(f,zero(f.coef.length).map((_,i)=>+(i===(type==='logit'?1:0))))})
 }
 const {adjusted,interaction,spline}=models;
 let diff=x=>design({x,z:0,g:0},type,'spline').map((v,i)=>v-design({x:ref,z:0,g:0},type,'spline')[i]);
 const curve=Array.from({length:61},(_,i)=>[10+i*.5,...ci(spline,diff(10+i*.5))]);
 return {type,ref,forest,models,curve,contrast:ci(spline,diff(ref+5)),interaction:erfc(Math.sqrt(Math.max(0,interaction.log-adjusted.log))),nonlinear:Math.exp(-Math.max(0,spline.log-adjusted.log)),standard:type==='logit'?standardized(spline,data,'spline',ref,ref+5):null}
}
