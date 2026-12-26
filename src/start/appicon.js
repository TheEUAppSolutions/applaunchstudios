/* App icons drawn in the current iOS style: gradient tile, see-through layers, bright rims, tinted shadows.
   appIcon(name, '#rrggbb', letter) returns an <svg>. */
{
let n=0;
const rgb=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
const mix=(a,b,t)=>{a=rgb(a);b=rgb(b);return'#'+a.map((v,i)=>Math.round(v+(b[i]-v)*t).toString(16).padStart(2,'0')).join('')};
/* smooth-cornered tile */
const tile=(()=>{let d='';for(let i=0;i<96;i++){const t=i/96*Math.PI*2,c=Math.cos(t),s=Math.sin(t),f=v=>(50+50*Math.sign(v)*Math.abs(v)**.4).toFixed(2);d+=(i?'L':'M')+f(c)+' '+f(s)}return d+'Z'})();
const at=(r,deg)=>{const a=deg*Math.PI/180;return(50+r*Math.cos(a)).toFixed(2)+' '+(50+r*Math.sin(a)).toFixed(2)};
const star=(x,y,r)=>{const k=r*.16;return`M${x} ${y-r}C${x+k} ${y-k*1.6} ${x+k*1.6} ${y-k} ${x+r} ${y}C${x+k*1.6} ${y+k} ${x+k} ${y+k*1.6} ${x} ${y+r}C${x-k} ${y+k*1.6} ${x-k*1.6} ${y+k} ${x-r} ${y}C${x-k*1.6} ${y-k} ${x-k} ${y-k*1.6} ${x} ${y-r}Z`};
/* own = the glyph's colour on a white or black tile */
const G={
 Lens:['#3B5BFF',q=>`<circle cx="50" cy="50" r="35" fill="url(#${q.id}k)"/><circle cx="50" cy="50" r="34.300" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.200"/><circle cx="50" cy="50" r="29" fill="#07070C"/><circle cx="50" cy="50" r="25" fill="url(#${q.id}l)"/><circle cx="50" cy="50" r="13" fill="#0A0820" opacity=".72"/><ellipse cx="50" cy="35" rx="14" ry="7" fill="#fff" opacity=".8"/><ellipse cx="50" cy="66" rx="13" ry="4.500" fill="#FF9BE0" opacity=".5"/><circle cx="50" cy="50" r="4" fill="#9FC3FF" opacity=".8"/>`],
 Aperture:['#FF7A1A',q=>q.c(50,50,34,'s')+[0,1,2,3,4,5].map(i=>{const t=i*60-90;return q.p(`M${at(30,t)}A30 30 0 0 1 ${at(30,t+60)}L${at(12,t+110)}L${at(12,t+50)}Z`,q.plain?['#FF4B3E','#FF9F0A','#FFD60A','#30D158','#0A84FF','#BF5AF2'][i]:'m',q.plain?.92:i%2?.72:1)}).join('')],
 Frame:['#0A84FF',q=>['M24 40V32a8 8 0 0 1 8-8h8','M60 24h8a8 8 0 0 1 8 8v8','M76 60v8a8 8 0 0 1-8 8h-8','M40 76h-8a8 8 0 0 1-8-8v-8'].map(d=>q.l(d,7)).join('')+q.c(50,50,15,'s')+q.c(50,50,8.5,'m')],
 Sun:['#FF9F0A',q=>[0,45,90,135,180,225,270,315].map(a=>`<g transform="rotate(${a} 50 50)">${q.r(46.5,16,7,13,3.5,'m')}</g>`).join('')+q.c(50,50,21,'s')+q.c(50,50,15.5,'m')],
 Camera:['#5E5CE6',q=>q.p('M36 36l4-7a6 6 0 0 1 5-3h10a6 6 0 0 1 5 3l4 7Z','m')+q.r(18,33,64,43,12,'m')+`<circle cx="50" cy="54" r="15.500" fill="${q.deep}"/>`+q.c(50,54,11.5,'s')+`<circle cx="50" cy="54" r="6" fill="${q.deep}" opacity=".85"/><circle cx="46.500" cy="49.500" r="2.600" fill="#fff" opacity=".9"/><circle cx="72" cy="42" r="2.800" fill="${q.deep}"/>`],
 Photo:['#0A84FF',q=>`<g transform="rotate(-11 50 50)">${q.r(23,24,54,46,9,'s')}</g>`+`<g transform="rotate(5 50 52)">${q.r(21,29,58,48,10,'w')}<g clip-path="url(#${q.id}p)"><rect x="25" y="33" width="50" height="40" fill="#58B7FF"/><circle cx="62" cy="45" r="6" fill="#FFE066"/><path d="M22 74 40 50 53 65 61 57 80 76Z" fill="#2FBF71"/><path d="M40 50 53 65 46 74H22Z" fill="#1E9E5A"/></g></g>`],
 Filters:['#FF375F',q=>[[50,38,'#FF453A'],[38.5,59,'#0A84FF'],[61.5,59,'#30D158']].map(([x,y,c])=>q.c(x,y,20.5,q.plain?c:'t',q.plain?.78:1)).join('')],
 Sliders:['#30B0C7',q=>[[30,60],[50,38],[70,54]].map(([x,y])=>q.r(x-3.5,20,7,60,3.5,'s')+q.c(x,y,9.5,'m')).join('')],
 Sparkle:['#BF5AF2',q=>q.p(star(45,54,31),'m')+q.p(star(73,28,13),'m',.85)+q.p(star(74,74,8),'m',.7)],
 Film:['#FF9F0A',q=>q.r(18,26,64,48,9,'m')+[0,1,2,3,4].map(i=>`<rect x="${23.5+i*11.4}" y="30" width="6.500" height="5.500" rx="1.800" fill="${q.deep}"/><rect x="${23.5+i*11.4}" y="64.500" width="6.500" height="5.500" rx="1.800" fill="${q.deep}"/>`).join('')+`<rect x="23.500" y="40" width="53" height="20" rx="4" fill="${q.deep}"/>`+q.p('M46 44.500 56 50 46 55.500Z','m')],
 Lessons:['#FF375F',q=>q.c(50,50,34,'s')+q.c(50,50,25,'s')+q.p('M43 37.500c0-2.500 2.500-3.700 4.500-2.500l17 11.800c2.200 1.500 2.200 4.700 0 6.200l-17 11.900c-2 1.300-4.500 0-4.500-2.400Z','m')],
 Flash:['#FFB800',q=>`<g transform="translate(7 3)">${q.p('M54 17 28 54h17l-6 29 30-40H51Z','s')}</g>`+q.p('M51 17c2-2.500 5-1 4.500 2L52 41h14c3 0 4.300 3 2.500 5.300L43 81c-2 2.600-5 1-4.500-2L42 58H29c-3 0-4.300-3-2.500-5.300Z','m')],
 Pose:['#34C759',q=>q.c(50,50,34,'s')+q.c(50,39,12,'m')+q.p('M27 72c1-13 11-18.500 23-18.500S72 59 73 72c-6 7.500-14 11.500-23 11.500S33 79.500 27 72Z','m')],
 Letter:['#17171A',q=>`<text x="50" y="52" text-anchor="middle" dominant-baseline="central" font-family="ui-rounded,'SF Pro Rounded','Inter Tight',system-ui,sans-serif" font-weight="700" font-size="58" fill="url(#${q.id}m)">${q.letter}</text>`],
 Pencil:['#FF9F0A',q=>`<g transform="rotate(45 50 50)">${q.r(40,14,20,10,4,'s')}${q.r(40,26,20,40,2,'m')}${q.p('M40 68h20L50 87Z','m',.8)}<path d="M46.500 80h7L50 87Z" fill="${q.deep}"/><path d="M50 28v36" stroke="${q.deep}" stroke-opacity=".28" stroke-width="2.500"/></g>`],
 Brush:['#FF375F',q=>`<g transform="rotate(40 50 50)">${q.r(45,10,10,36,5,'s')}${q.r(41,46,18,9,2.5,'m')}${q.p('M41 57h18c4 12-2 24-9 31-7-7-13-19-9-31Z','m')}</g>`],
 Palette:['#5E5CE6',q=>q.p('M50 18c-20 0-34 14-34 32s14 32 32 32c7 0 8-5 6-9-3-6 1-11 8-11h8c8 0 14-6 14-14 0-17-15-30-34-30Z','m')+[[34,44,'#FF453A'],[46,32,'#FF9F0A'],[62,34,'#30D158'],[71,46,'#0A84FF'],[33,59,'#BF5AF2']].map(([x,y,c])=>`<circle cx="${x}" cy="${y}" r="5" fill="${c}"/>`).join('')],
 Mic:['#FF375F',q=>q.r(38,16,24,42,12,'m')+q.l('M27 46c0 30 46 30 46 0',5.5)+q.l('M50 69v12',5.5)+q.l('M38 82h24',5.5)],
 Chat:['#30B0C7',q=>q.p('M46 22h24a12 12 0 0 1 12 12v14a12 12 0 0 1-12 12H46a12 12 0 0 1-12-12V34a12 12 0 0 1 12-12Z','s')+q.p('M30 38h28a12 12 0 0 1 12 12v12a12 12 0 0 1-12 12H42L28 85V74a12 12 0 0 1-10-12V50a12 12 0 0 1 12-12Z','m')+[32,44,56].map(x=>`<circle cx="${x}" cy="56" r="3.600" fill="${q.deep}"/>`).join('')],
 Wave:['#5E5CE6',q=>[[20,18],[32,38],[44,60],[56,44],[68,28],[80,14]].map(([x,k])=>q.r(x-4,50-k/2,8,k,4,'m')).join('')]
};
window.ICON_NAMES=Object.keys(G);
window.appIcon=(name,color,letter='Y')=>{
  const id='i'+n++,[r,g,b]=rgb(color),L=r*.299+g*.587+b*.114,white=L>232,black=L<44,plain=white||black;
  let own=G[name][0];if(name==='Letter'&&black)own='#FFFFFF';
  const top=white?'#FFFFFF':black?'#45454B':mix(color,'#FFFFFF',.15),bot=white?'#E4E4EA':black?'#0B0B0E':mix(color,'#000000',.1);
  const main=plain?own:'#FFFFFF',deep=plain?mix(own,'#000000',.55):mix(color,'#000000',.42),shade=plain?(white?own:'#000000'):mix(color,'#000000',.6);
  const fill=f=>f==='m'||f==='s'||f==='t'||f==='w'?`url(#${id}${f})`:f;
  const two=(tag,f,o=1)=>`<${tag} fill="${fill(f)}" opacity="${o}"/><${tag} fill="none" stroke="url(#${id}r)" stroke-width="1.100" opacity="${o}"/>`;
  const q={id,plain,deep,letter:String(letter).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),
    c:(x,y,r,f,o)=>two(`circle cx="${x}" cy="${y}" r="${r}"`,f,o),r:(x,y,w,h,k,f,o)=>two(`rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${k}"`,f,o),p:(d,f,o)=>two(`path d="${d}"`,f,o),
    l:(d,w)=>`<path d="${d}" fill="none" stroke="${main}" stroke-width="${w}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.200" stroke-linecap="round" transform="translate(-1.500 -1.500)"/>`};
  const lg=(k,a,ao,z,zo)=>`<linearGradient id="${id}${k}" x2="0" y2="1"><stop stop-color="${a}" stop-opacity="${ao}"/><stop offset="1" stop-color="${z}" stop-opacity="${zo}"/></linearGradient>`;
  return`<svg class="ai" viewBox="0 0 100 100" aria-hidden="true"><defs>${lg('b',top,1,bot,1)}${lg('m',plain?mix(main,'#FFFFFF',.3):'#FFFFFF',1,main,plain?1:.76)}${lg('s',main,plain?.42:.5,main,plain?.24:.2)}${lg('t','#FFFFFF',.72,'#FFFFFF',.42)}${lg('w','#FFFFFF',1,'#EDEDF2',1)}${lg('k','#77777F',1,'#15151A',1)}
  <radialGradient id="${id}l" cx=".5" cy=".25" r=".85"><stop stop-color="#8FC1FF"/><stop offset=".4" stop-color="#3C46D6"/><stop offset=".75" stop-color="#4B1E78"/><stop offset="1" stop-color="#0A0716"/></radialGradient>
  <linearGradient id="${id}r" x2="1" y2="1"><stop stop-color="#fff" stop-opacity=".95"/><stop offset=".45" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity=".6"/></linearGradient>
  <clipPath id="${id}c"><path d="${tile}"/></clipPath><clipPath id="${id}p"><rect x="25" y="33" width="50" height="40" rx="6"/></clipPath>
  <filter id="${id}f" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="2.200" stdDeviation="2.200" flood-color="${shade}" flood-opacity="${white?.3:.36}"/></filter></defs>
  <g clip-path="url(#${id}c)"><path d="${tile}" fill="url(#${id}b)"/><g filter="url(#${id}f)">${G[name][1](q)}</g><path d="${tile}" fill="none" stroke="url(#${id}r)" stroke-width="2.200" opacity="${white?.9:.7}"/>${white?`<path d="${tile}" fill="none" stroke="#000" stroke-opacity=".07" stroke-width="1"/>`:''}</g></svg>`;
};
}
