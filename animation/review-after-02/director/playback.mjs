// Review the original HTML players in a real headless Edge process on a real-time clock.
import fs from 'node:fs/promises';
import path from 'node:path';
import http from 'node:http';
import {spawn} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)), anim=path.resolve(here,'../..');
const profile=await fs.mkdtemp(path.join(here,'edge-session-'));
const delay=ms=>new Promise(r=>setTimeout(r,ms));
const server=http.createServer(async(req,res)=>{
  try{
    const url=new URL(req.url,'http://localhost');
    if(url.pathname==='/screen'){res.setHeader('Content-Type','text/html');return res.end('<body></body>');}
    if(!/^\/(review-after-01|review-after-02)\/(capture|context|sequence)\/[\w/.-]+\.(png|html)$/.test(url.pathname)&&url.pathname!='/review-after-02/compare.html'){res.writeHead(404);return res.end();}
    const file=path.join(anim,url.pathname);
    res.setHeader('Content-Type',file.endsWith('png')?'image/png':'text/html');
    res.setHeader('Cache-Control','max-age=3600');
    res.end(await fs.readFile(file));
  }catch{res.writeHead(404);res.end();}
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const origin='http://127.0.0.1:'+server.address().port;
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  ['--headless=new','--no-first-run','--disable-background-networking','--disable-component-update',
   '--disable-sync','--disable-extensions','--remote-debugging-port=0','--user-data-dir='+profile,origin+'/screen'],
  {stdio:'ignore',windowsHide:true});
try{
  let port,tab;
  for(let i=0;i<100&&!tab;i++){
    await delay(150);
    try{port=(await fs.readFile(path.join(profile,'DevToolsActivePort'),'utf8')).split(/\r?\n/)[0];
      tab=(await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(x=>x.url===origin+'/screen');}catch{}
  }
  if(!tab)throw Error('Edge review tab unavailable, exit '+browser.exitCode);
  const ws=new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
  let id=0;const waiting=new Map();
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(waiting.has(m.id)){waiting.get(m.id)(m);waiting.delete(m.id);}};
  const rpc=(method,params)=>new Promise((resolve,reject)=>{const i=++id;waiting.set(i,m=>m.error?reject(Error(m.error.message)):resolve(m.result));ws.send(JSON.stringify({id:i,method,params}));});
  async function evaluate(fn,...args){
    const res=await rpc('Runtime.evaluate',{expression:'('+fn.toString()+')(...'+JSON.stringify(args)+')',awaitPromise:true,returnByValue:true});
    if(res.exceptionDetails)throw Error(res.exceptionDetails.exception?.description||res.exceptionDetails.text);
    return res.result.value;
  }
  const png=async(name,data)=>fs.writeFile(path.join(here,name),Buffer.from(data.split(',')[1],'base64'));
  await rpc('Page.navigate',{url:origin+'/screen'});
  for(let i=0;i<80;i++){
    const ready=await evaluate(()=>location.pathname==='/screen'&&document.readyState==='complete');
    if(ready)break;
    await delay(100);
  }
  const sheets=await evaluate(async()=>{
    const doc=new DOMParser().parseFromString(await(await fetch('/review-after-02/compare.html')).text(),'text/html');
    return [...doc.querySelectorAll('.row')].map(row=>[...row.querySelectorAll('img')].map(img=>new URL(img.getAttribute('src'),location.origin+'/review-after-02/compare.html').pathname));
  });
  // Open all the exact comparison sheets. Assemble reduced pairs in original order.
  for(let i=0;i<sheets.length;i+=2){
    const data=await evaluate(async pairs=>{
      const rows=await Promise.all(pairs.map(pair=>Promise.all(pair.map(async url=>{
        const im=new Image();im.src=url;await im.decode();return im;
      }))));
      const w=520, hs=rows.map(a=>Math.round(w*a[0].height/a[0].width));
      const c=document.createElement('canvas');c.width=2*w;c.height=hs.reduce((a,b)=>a+b+22,0);
      const g=c.getContext('2d');g.fillStyle='#222';g.fillRect(0,0,c.width,c.height);g.font='14px monospace';g.fillStyle='white';
      let y=0;rows.forEach((row,j)=>{g.fillText(pairs[j][1]+'    BEFORE | AFTER',4,y+16);y+=22;row.forEach((im,k)=>g.drawImage(im,k*w,y,w,hs[j]));y+=hs[j];});
      return c.toDataURL();
    },sheets.slice(i,i+2));
    await png('comparison-'+String(i/2).padStart(2,'0')+'.png',data);
  }
  const log={};
  for(const set of ['RecruitMedium','WatchmanMedium','WayfarerMedium','GildedRiftblade'])for(const kind of ['combo','critical']){
    if(kind==='critical' && set!=='RecruitMedium')continue;
    const names=await fs.readdir(path.join(anim,'review-after-01','sequence',set,kind));
    const count=names.filter(n=>/^\d{3}\.png$/.test(n)).length;
    const {data,counts,wall}=await evaluate(async(set,kind,count)=>{
      document.body.replaceChildren();
      const frames=await Promise.all(['review-after-01','review-after-02'].map(source=>new Promise(resolve=>{
        const f=document.createElement('iframe');f.width=510;f.height=650;f.onload=()=>resolve(f.contentWindow);f.src='/'+source+'/sequence/'+set+'/'+kind+'/play.html';document.body.append(f);
      })));
      // Warm the original numbered images, then leave both native requestAnimationFrame loops running.
      const cache=await Promise.all(frames.map(w=>Promise.all(Array.from({length:count},async(_,i)=>{
        const im=new Image();im.src=new URL(String(i).padStart(3,'0')+'.png',w.location.href);await im.decode();return im;
      }))));
      frames.forEach(w=>w.eval('t=performance.now();paused=false'));
      const seen=frames.map(()=>new Set());
      const sample=Array.from({length:Math.ceil(count/6)},(_,i)=>6*i);
      const c=document.createElement('canvas');c.width=8*148;c.height=2*Math.ceil(sample.length/8)*157;
      const g=c.getContext('2d');g.fillStyle='#181818';g.fillRect(0,0,c.width,c.height);
      const start=performance.now();
      await new Promise(resolve=>{
        function watch(){
          for(let k=0;k<2;k++){
            const pic=frames[k].document.querySelector('#pic');
            if(!pic.complete||!pic.naturalWidth)continue;
            const n=Number(pic.src.match(/(\d+)\.png$/)?.[1]);if(!Number.isInteger(n))continue;
            seen[k].add(n);const j=sample.indexOf(n);
            if(j>=0)g.drawImage(pic,(j%8)*148,(Math.floor(j/8)*2+k)*157,148,157);
          }
          if(performance.now()-start>count/60*1000*2.5&&seen.every(s=>sample.every(n=>s.has(n)))||performance.now()-start>count/60*1000*6)resolve();
          else requestAnimationFrame(watch);
        }requestAnimationFrame(watch);
      });
      return {data:c.toDataURL(),counts:seen.map(s=>s.size),wall:Math.round(performance.now()-start)};
    },set,kind,count);
    await png(set+'-'+kind+'-live.png',data);
    log[set+'/'+kind]={count,seen:counts,wall};
    console.log(set,kind,count,counts,wall);
  }
  await fs.writeFile(path.join(here,'playback.json'),JSON.stringify(log,null,2));
  ws.close();
}finally{
  browser.kill();server.closeAllConnections();server.close();
  for(let i=0;i<20;i++){
    try{if(path.dirname(profile)===here&&path.basename(profile).startsWith('edge-session-'))await fs.rm(profile,{recursive:true,force:true});break;}catch{await delay(250);}
  }
}

