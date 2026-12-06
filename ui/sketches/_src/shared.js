(function(){
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const box=$('.stagebox'),stage=$('.stage');
let S=1;
function fit(){
  const w=document.documentElement.clientWidth||innerWidth;
  const dw=w>=880?460:Math.min(w-30,460);
  S=dw/1080;box.style.width=dw+'px';box.style.height=(dw*16/9)+'px';stage.style.transform='scale('+S+')';
}
fit();addEventListener('resize',fit);
const MX=window.MX={$,$$,box,stage};

/* ---------- icons ---------- */
const ICON={
 weather:'<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>',
 today:'<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
 commute:'<path d="M8 6v6M15 6v6M2 12h19.6M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3M7 18h7"/><circle cx="7" cy="18" r="2"/><circle cx="16" cy="18" r="2"/>',
 home:'<path d="M3 10.5 12 3l9 7.5V21H3z"/><path d="M9 21v-6h6v6"/>',
 health:'<path d="M3 12h4l2-6 4 12 2-6h6"/>',
 music:'<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>'
};
MX.icon=(id,size=44,sw=1.2)=>`<svg class="ic" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round">${ICON[id]}</svg>`;
MX.W=[{id:'weather',name:'Weather'},{id:'today',name:'Today'},{id:'commute',name:'Commute'},{id:'home',name:'Home'},{id:'health',name:'Health'},{id:'music',name:'Music'}];
MX.name=id=>MX.W.find(w=>w.id===id).name;

MX.ring=(pct,size,w,label,sub)=>{
  const r=(size-w)/2,c=2*Math.PI*r,h=size/2;
  return `<div class="rg" style="width:${size}px;height:${size}px"><svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}"><circle cx="${h}" cy="${h}" r="${r}" fill="none" stroke="rgba(244,241,234,.17)" stroke-width="${w}"/><circle cx="${h}" cy="${h}" r="${r}" fill="none" stroke="var(--acc)" stroke-width="${w}" stroke-linecap="round" stroke-dasharray="${c*pct} ${c}" transform="rotate(-90 ${h} ${h})"/></svg><div class="rgt">${label}${sub?`<small>${sub}</small>`:''}</div></div>`;
};

/* ---------- glanceable tile bodies (for the 2x3 grid) ---------- */
const T={
 weather:()=>`<div><div class="num">4°</div><div class="sub">Light rain · H 7° L 2°</div></div><div><div class="mbars">${[4,5,6,7,7,6].map((t,i)=>`<i class="${i?'':'now'}" style="height:${(t-1)*10}px"></i>`).join('')}</div><div class="mlab"><span>now</span><span>+5 h</span></div></div>`,
 today:()=>`<div><div class="trow next"><span class="t">09:30</span>Lecture</div><div class="trow"><span class="t">12:30</span>Lunch</div><div class="trow"><span class="t">14:00</span>Thesis mtg</div></div><div class="sub" style="margin:0">4 things today</div>`,
 commute:()=>`<div><div class="num">12<small>min</small></div><div class="sub">until you should leave</div></div><div class="sub acc" style="margin:0">Bus 5 · 08:42 → 09:05</div>`,
 home:()=>`<div><div class="num">3<small>lights on</small></div><div class="sub">19.5° · front door locked</div></div><div class="sub" style="margin:0">Tap to control</div>`,
 health:()=>`<div class="rrow">${[[.9,'7h','Sleep'],[.4,'3k','Steps'],[.33,'2/6','Water']].map(r=>`<div>${MX.ring(r[0],136,10,r[1])}<div class="rcap">${r[2]}</div></div>`).join('')}</div><div class="sub" style="margin:0">Resting HR 58</div>`,
 music:()=>`<div><div class="ttl2">Weightless</div><div class="sub">Marconi Union</div></div><div><div class="pbar"><i style="width:21%"></i></div><div class="mlab"><span>1:42</span><span>8:09</span></div></div>`
};
MX.tileHTML=id=>`<div class="lab">${MX.icon(id,40)}${MX.name(id)}</div><div class="tb" style="display:flex;flex-direction:column;gap:18px;flex:1;justify-content:space-between;margin-top:18px">${T[id]()}</div>`;

/* ---------- full widget views (used in detail pages, sheets and cards) ---------- */
const temps=[4,5,6,7,7,6,5,4],hrsL=['08','10','12','14','16','18','20','22'];
function chart(){
  const pts=temps.map((t,i)=>[i/(temps.length-1)*960,260-(t-3)*45]);
  const d=pts.map((p,i)=>(i?'L':'M')+p[0].toFixed(0)+','+p[1].toFixed(0)).join(' ');
  return `<div class="chart"><svg viewBox="0 0 960 300" preserveAspectRatio="none"><line x1="0" y1="285" x2="960" y2="285"/><path class="a" d="${d} L960,285 L0,285Z"/><path class="l" d="${d}"/></svg><div class="hrs">${temps.map((t,i)=>`<span>${hrsL[i]}<b>${t}°</b></span>`).join('')}</div></div>`;
}
const D={
 weather:()=>`<div class="d"><div class="d-hero"><div class="num xl">4°</div><div><div class="d-t">Light rain</div><div class="sub">Feels like 1° · Wind 18 km/h<br>Rain chance 70%</div></div></div>${chart()}<div class="more"><div class="days"><div>Fri<b>6°</b></div><div>Sat<b>3°</b></div><div>Sun<b>8°</b></div></div><div class="advice">Take a jacket and an umbrella.</div></div></div>`,
 today:()=>`<div class="d"><div class="tl">${[['09:30','Lecture · Computer Security','1 h 45'],['12:30','Lunch with Sam','1 h'],['14:00','Thesis meeting','45 m'],['18:00','Shift at the café','5 h']].map((r,i)=>`<div class="tr ${i?'':'next'}"><span class="t">${r[0]}</span><span>${r[1]}</span><span class="m">${r[2]}</span></div>`).join('')}</div></div>`,
 commute:()=>`<div class="d"><div class="split">${MX.ring(.4,460,18,'<span style="font-size:190px;font-weight:200">12</span>','min')}<div><div class="d-t">Leave by 08:42</div><div class="sub">Walk 6 min → Bus 5 → walk 4 min<br>Arrive 09:05 · on time</div></div></div><div class="more"><div class="days"><div>Next<b>08:42</b></div><div>After<b>08:57</b></div><div>Then<b>09:12</b></div></div></div></div>`,
 home:()=>`<div class="d"><div class="tgs">${[['Living-room lights','3 lights',1],['Heating','19.5° · target 20°',1],['Front door','Locked',1]].map(r=>`<div class="tg ${r[2]?'on':''}" data-dwell><div>${r[0]}<small>${r[1]}</small></div><div class="sw2"></div></div>`).join('')}</div></div>`,
 health:()=>`<div class="d"><div class="split row" style="justify-content:space-between;width:100%">${[[.9,'7h12','Sleep'],[.4,'3,214','Steps'],[.33,'2/6','Water']].map(r=>`<div>${MX.ring(r[0],270,18,r[1])}<div class="rcap" style="font-size:30px;margin-top:14px">${r[2]}</div></div>`).join('')}</div><div class="more"><div class="advice">Water is behind — two glasses before lunch.</div></div></div>`,
 music:()=>{const ic=p=>`<svg width="64" height="64" viewBox="0 0 24 24">${p}</svg>`;return `<div class="d"><div><div class="d-t">Weightless</div><div class="sub">Marconi Union · Ambient</div><div class="pbar"><i style="width:21%"></i></div><div class="mlab" style="font-size:26px"><span>1:42</span><span>8:09</span></div></div><div class="ctl"><div class="cb" data-dwell>${ic('<path d="M19 20 9 12l10-8zM5 4h2v16H5z"/>')}</div><div class="cb big play" data-dwell><span class="pl">${ic('<path d="M6 4h4v16H6zM14 4h4v16h-4z"/>')}</span><span class="pa">${ic('<path d="M7 4l13 8-13 8z"/>')}</span></div><div class="cb" data-dwell>${ic('<path d="m5 4 10 8-10 8zM17 4h2v16h-2z"/>')}</div></div></div>`;}
};
MX.detailHTML=(id,compact)=>`<div class="${compact?'compact':''}" style="height:100%">${D[id]()}</div>`;

/* ---------- clock ---------- */
/* mock data is frozen at a Thursday-morning scenario so the clock agrees with "leave in 12 min" */
$$('.clk').forEach(e=>e.textContent='07:42');
$$('.dte').forEach(e=>e.textContent='Thursday 3 December');
$$('.greet').forEach(e=>e.textContent='Good morning, Charles');

/* ---------- accent swatches ---------- */
$$('.sw').forEach((s,i)=>{s.style.background=s.dataset.c;if(!i)s.classList.add('on');
  s.onclick=()=>{box.style.setProperty('--acc',s.dataset.c);$$('.sw').forEach(x=>x.classList.toggle('on',x===s));};});

/* ---------- toggles / play (event delegation) ---------- */
stage.addEventListener('click',e=>{
  const t=e.target.closest('.tg');if(t)t.classList.toggle('on');
  const p=e.target.closest('.play');if(p)p.classList.toggle('paused');
});

/* ---------- dwell-click engine: the "hand" ---------- */
const hc=document.createElement('div');hc.className='hc';
hc.innerHTML='<svg viewBox="-60 -60 120 120"><circle class="bg" r="40"/><circle class="pg" r="40" transform="rotate(-90)"/><circle class="dot" r="7"/></svg>';
stage.appendChild(hc);
const pg=$('.pg',hc),C=2*Math.PI*40;pg.style.strokeDasharray=C;pg.style.strokeDashoffset=C;
let px=0,py=0,cx=0,cy=0,inside=false,cur=null,t0=0,anchor={x:0,y:0},fired=null,hold=null; /* hold: after a fire, the hand must travel before anything re-arms (stops accidental double-taps on whatever appears under the cursor) */
MX.pos=()=>({x:px,y:py});
box.addEventListener('pointermove',e=>{const r=box.getBoundingClientRect();px=(e.clientX-r.left)/S;py=(e.clientY-r.top)/S;cx=e.clientX;cy=e.clientY;inside=true;});
box.addEventListener('pointerleave',()=>{inside=false;});
stage.addEventListener('click',e=>{const t=e.target.closest('[data-dwell]');if(t)fired=t;},true);
function loop(now){
  hc.style.opacity=inside?1:0;
  hc.style.transform=`translate(${px}px,${py}px)`;
  let el=null;
  if(inside){const u=document.elementFromPoint(cx,cy);el=u&&u.closest&&u.closest('[data-dwell]');if(el&&!stage.contains(el))el=null;}
  if(el!==cur){cur&&cur.classList.remove('dw');cur=el;if(el)el.classList.add('dw');t0=now;anchor={x:px,y:py};if(fired!==el)fired=null;}
  let p=0;
  if(hold&&Math.hypot(px-hold.x,py-hold.y)>70)hold=null;
  if(el&&fired!==el&&!hold){
    if(el.hasAttribute('data-still')&&Math.hypot(px-anchor.x,py-anchor.y)>45){t0=now;anchor={x:px,y:py};}
    const dur=+el.dataset.dwell||900;p=Math.min((now-t0)/dur,1);
    if(p>=1){fired=el;hold={x:px,y:py};hc.classList.add('fire');setTimeout(()=>hc.classList.remove('fire'),260);el.click();p=0;}
  }
  if(hold||p===0)t0=hold?now:t0;
  pg.style.strokeDashoffset=C*(1-p);
  hc.classList.toggle('on',!!el&&fired!==el&&!hold);
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
/* test hook: #do=sel1|sel2 clicks those elements in order (used for screenshots); #notrans freezes animations */
if(location.hash){const h=decodeURIComponent(location.hash.slice(1));
  if(h.includes('notrans')){const s=document.createElement('style');s.textContent='*{transition:none!important;animation:none!important}';document.head.appendChild(s);}
  const m=h.match(/do=([^&]*)/);if(m)setTimeout(()=>m[1].split('|').forEach(q=>{const e=$(q);e&&e.click();}),150);}
})();
