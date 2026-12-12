import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const review=fileURLToPath(new URL('../',import.meta.url));
function readTable(file,sep) {
  const [header,...lines]=fs.readFileSync(file,'utf8').trim().split(/\r?\n/).map(s=>s.split(sep));
  return lines.map(row=>Object.fromEntries(header.map((h,i)=>[h,row[i]])));
}
const rows=[];
for (const a of readTable(path.join(review,'attacks.tsv'),'\t')) {
  const file=path.join(review,'capture',a.weapon,a.clip,'motion.csv');
  if (!fs.existsSync(file)) continue;
  const motion=readTable(file,',');
  const tip=motion.filter(r=>r.joint==='BladeTip');
  if (!tip.length) continue;
  const active=tip.filter(r=>+r.time_s>=+a.auth_windup_end_s-1e-5 && +r.time_s<=+a.auth_strike_end_s+1e-5);
  const length=(p,q)=>Math.hypot(p.x-q.x,p.y-q.y,p.z-q.z);
  const d=[0];
  for(let i=1;i<active.length;i++) d.push(d[i-1]+length(active[i],active[i-1]));
  const mid=active.reduce((best,r,i)=>Math.abs(r.time_s-(+a.auth_windup_end_s + +a.auth_strike_end_s)/2)<Math.abs(active[best].time_s-(+a.auth_windup_end_s + +a.auth_strike_end_s)/2)?i:best,0);
  const fmt=n=>Number(n).toFixed(2);
  const hit=active.at(-1);
  const wrist=motion.find(r=>r.joint==='RightGrip' && r.frame===hit.frame);
  const yaw=(x,y)=>Math.atan2(x,-y)*180/Math.PI;
  const bearing=r=>yaw(+r.x,+r.y);
  const line=r=>[r.frame,fmt(r.x),fmt(r.y),fmt(r.z),fmt(bearing(r))].join('/');
  const peak=active.reduce((max,r)=>+r.speed>+max.speed?r:max);
  const rmin=tip.reduce((b,r)=>+r.right_sole_z<+b.right_sole_z?r:b);
  const lmin=tip.reduce((b,r)=>+r.left_sole_z<+b.left_sole_z?r:b);
  rows.push([a.weapon,a.clip,line(active[0]),line(active[mid]),line(hit),fmt(100*d[mid]/d.at(-1)),fmt(d.at(-1)),fmt(yaw(hit.x-wrist.x,hit.y-wrist.y)),peak.frame+'/'+fmt(peak.speed),rmin.frame+'/'+fmt(rmin.right_sole_z),lmin.frame+'/'+fmt(lmin.left_sole_z)]);
}
const header=['set','clip','wind_frame/x/y/z/yaw','near_mid_frame/x/y/z/yaw','strike_frame/x/y/z/yaw','pct_tip_path_at_near_mid','active_tip_path_studs','strike_blade_yaw_deg','peak_active_frame/studs_s','min_right_frame/z','min_left_frame/z'];
fs.writeFileSync(path.join(review,'metrics.tsv'),[header,...rows].map(r=>r.join('\t')).join('\n')+'\n');
