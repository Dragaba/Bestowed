// Run from any directory with Node. Reads source files without loading Blender.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const review = fileURLToPath(new URL('../', import.meta.url));
const root = path.resolve(review, '../..');
const read = (...parts) => fs.readFileSync(path.join(root, ...parts), 'utf8');
const clips = path.join(root, 'src/shared/AnimationClips');
const fps = Number(read('animation/r6.py').match(/^FPS = (\d+)/m)[1]);
const timings = JSON.parse(read('animation/attack_timings.json')).weapons;
const weapons = read('src/shared/WeaponData.luau');
const config = read('src/shared/CombatConfig.luau');
const number = (source, field) => Number(source.match(new RegExp('\\b' + field + '\\s*=\\s*([.\\d]+)'))[1]);
const fmt = value => +value.toFixed(6);
const inventory = [];
const attacks = [];
for (const set of fs.readdirSync(clips)) {
  const source = read('animation/sets', set + '.py');
  const equipment = source.match(/^WEAPON = (?:"([^"]+)"|None)/m)[1] ?? 'unarmed';
  fs.accessSync(path.join(root, 'animation/blend', set + '.blend'));
  for (const file of fs.readdirSync(path.join(clips, set)).filter(f => f.endsWith('.luau'))) {
    const clip = path.basename(file, '.luau');
    const data = read('src/shared/AnimationClips', set, file);
    const end = number(data, 'Duration');
    const joints = [...data.match(/Joints = \{([^}]+)\}/)[1].matchAll(/"([^"]+)"/g)].map(m => m[1]);
    inventory.push([set, clip, equipment, fps, end, 0, Math.floor(fmt(end * fps)), fmt(end * fps),
      /Looped = true/.test(data), joints.join(' | ')]);
    if (!/^M1_\d+$|^Critical$/.test(clip)) continue;
    const w = number(data, 'WindupEnd'), s = number(data, 'StrikeEnd');
    const cls = timings[set].Class;
    const row = weapons.split('\n\t' + set + ' = {')[1].split('\n\t},')[0];
    const classRow = config.split('\n\t' + cls + ' = {')[1].split('\n\t},')[0];
    const crit = clip === 'Critical';
    const definition = crit ? (row.includes('Critical = {') ? row : classRow).split('Critical = {')[1] : classRow.split('M1 = {')[1];
    const factor = crit ? 1 : number(row, 'Speed');
    const index = Number(clip.split('_')[1]);
    const attack = crit ? timings[set].Critical : timings[set].M1[index - 1];
    const recovery = !crit && index === number(definition, 'Length') ? 'FinalRecovery' : 'Recovery';
    const [gw, ga, gr] = ['Windup', 'Active', recovery].map(field => number(definition, field) * factor);
    if ([gw - attack.Windup, ga - attack.Active, gr - attack.Recovery].some(d => Math.abs(d) > 0.00051))
      throw new Error('Timing dump and source disagree for ' + set + '/' + clip);
    attacks.push([set, clip, w, s, end, fmt(gw), fmt(gw + ga), fmt(gw + ga + gr), fmt(gw), fmt(ga), fmt(gr),
      attack.Path.Type, attack.Path.From ?? '', attack.Path.To ?? '']);
  }
}
function save(name, header, rows) {
  fs.writeFileSync(path.join(review, name), [header, ...rows].map(r => r.join('\t')).join('\n') + '\n');
}
save('clips.tsv', ['set','clip','preview_equipment','author_fps','duration_s','first_frame','last_integer_frame','exact_end_frame','loop','keyed_joints'], inventory);
save('attacks.tsv', ['weapon','clip','auth_windup_end_s','auth_strike_end_s','auth_end_s','game_windup_end_s','game_strike_end_s','game_end_s','game_windup_s','game_active_s','game_recovery_s','hitbox_path','from_deg','to_deg'], attacks);
console.log(inventory.length + ' clips, ' + attacks.length + ' attacks');
