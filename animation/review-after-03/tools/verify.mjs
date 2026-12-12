import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../',import.meta.url));
const read = file => fs.readFileSync(file,'utf8');
const table = (file,sep) => {
  const [header,...rows]=read(file).trim().split(/\r?\n/).map(s=>s.split(sep));
  return rows.map(row=>Object.fromEntries(header.map((h,i)=>[h,row[i]])));
};
let clips=0,integerFrames=0,samples=0,sequenceFrames=0;
for(const a of table(path.join(root,'attacks.tsv'),'\t')){
  const folder=path.join(root,'capture',a.weapon,a.clip);
  if(!fs.existsSync(folder)) continue;
  const rows=table(path.join(folder,'frames.csv'),',');
  const frames=new Set(rows.map(r=>Math.round(r.frame*10000)));
  function requireFrame(frame) {
    if(!frames.has(Math.round(frame*10000))) throw Error('Missing frame '+frame+' in '+folder);
  }
  for(let f=0; f<=Math.floor(+a.auth_end_s*60+1e-6); f++){requireFrame(f);integerFrames++;}
  for(const t of [a.auth_end_s,a.auth_windup_end_s,a.auth_strike_end_s]) requireFrame(+t*60);
  for(const r of rows) {
    fs.accessSync(path.join(folder,r.file));
    fs.accessSync(path.join(folder,'sheet-'+r.sheet.padStart(2,'0')+'.png'));
  }
  const meta=JSON.parse(read(path.join(folder,'capture.json')));
  if(meta.rig!=='R6'||meta.sword_parent!=='RightGrip'||meta.min_bbox_border<0||rows.length!==meta.samples) throw Error(folder);
  clips++; samples+=rows.length;
}
for(const set of fs.readdirSync(path.join(root,'sequence'))) for(const kind of ['combo','critical']){
  const folder=path.join(root,'sequence',set,kind);
  const events=JSON.parse(read(path.join(folder,'events.json')));
  const [at,,duration]=events.at(-1);
  const count=Math.ceil((at+duration+.3)*60)+1;
  for(let i=0;i<count;i++) fs.accessSync(path.join(folder,String(i).padStart(3,'0')+'.png'));
  sequenceFrames+=count;
}
for(const name of fs.readdirSync(root).filter(n=>n.endsWith('.md'))){
  for(const match of read(path.join(root,name)).matchAll(/\]\(([^)]+)\)/g)) {
    const target = match[1];
    if (!/^https?:\/\//i.test(target)) fs.accessSync(path.resolve(root,target));
  }
}
console.log({clips,integerFrames,samples,sequenceFrames});
