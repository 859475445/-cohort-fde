let demoFit=null;
function runLab(){
 let ref=Number(el('reference').value);
 try{
 if(!Number.isInteger(ref))throw Error('参考值请填 10 至 35 的整数。');
 demoFit=analyze(el('family').value,ref);
 el('graph').innerHTML=plots(demoFit);el('findings').textContent=modelText(demoFit);
 el('downloads').hidden=false
 }catch(e){clearLab();el('findings').textContent=e.message}
}
function clearLab(){demoFit=null;el('graph').innerHTML='';el('findings').textContent='修改后请重新拟合。';el('downloads').hidden=true}
function downloadLab(content,ext,mime){
 if(!demoFit)return;
 let blob=new Blob([content],{type:mime}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='SIM-'+demoFit.type+'-ref'+demoFit.ref+'.'+ext;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
el('fit').onclick=runLab;el('reference').oninput=clearLab;el('family').onchange=clearLab;
el('svg').onclick=()=>{if(demoFit)downloadLab(plots(demoFit),'svg','image/svg+xml')};
el('results').onclick=()=>{if(demoFit)downloadLab(modelText(demoFit),'txt','text/plain;charset=utf-8')};
el('csv').onclick=()=>{if(demoFit)downloadLab(['simulation_only,model,ref,x,ratio,lower95,upper95',...demoFit.curve.map(row=>['SIM',demoFit.type,demoFit.ref,...row].join(','))].join('\n'),'csv','text/csv')};
