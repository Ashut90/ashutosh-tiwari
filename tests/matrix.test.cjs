const {test}=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const path=require('node:path');
function events(target={}) {
  const handlers=new Map();
  target.addEventListener=(name,fn)=>{if(!handlers.has(name))handlers.set(name,new Set());handlers.get(name).add(fn);};
  target.removeEventListener=(name,fn)=>handlers.get(name)?.delete(fn);
  target.fire=(name,event={})=>handlers.get(name)?.forEach(fn=>fn(event));
  target.count=name=>handlers.get(name)?.size||0;
  return target;
}
test('Matrix reinitialization, motion, hidden tabs and pointer pulses have a bounded lifecycle',()=>{
  let id=0, glyphs=0, strokes=0;
  const frames=new Map();
  const ctx={setTransform(){},fillRect(){},clearRect(){},fillText(){glyphs++;},beginPath(){},moveTo(){},lineTo(){},stroke(){strokes++;}};
  const canvas={getContext:()=>ctx};
  const media=events({matches:false});
  const document=events({hidden:false,getElementById:()=>canvas,documentElement:{classList:{toggle(){}}}});
  const window=events();
  const context={window,document,innerWidth:800,innerHeight:600,devicePixelRatio:1,matchMedia:()=>media,performance:{now:()=>100},requestAnimationFrame:fn=>{frames.set(++id,fn);return id;},cancelAnimationFrame:n=>frames.delete(n)};
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../js/matrix.js'),'utf8'),context);
  function tick(ts){const current=[...frames.values()];frames.clear();current.forEach(fn=>fn(ts));}
  window.initMatrix(.3);window.initMatrix(.4);
  assert.equal(frames.size,1);assert.equal(document.count('pointerdown'),1);assert.equal(window.count('resize'),1);
  tick(100);assert.ok(glyphs>0);assert.equal(frames.size,1);
  document.fire('pointerdown',{type:'pointerdown',clientX:40,clientY:50});tick(150);assert.ok(strokes>0);
  document.fire('portfolio:motion',{detail:true});assert.equal(frames.size,0);
  document.fire('portfolio:motion',{detail:false});assert.equal(frames.size,1);
  media.matches=true;media.fire('change');assert.equal(frames.size,0);
  media.matches=false;media.fire('change');assert.equal(frames.size,1);
  document.hidden=true;document.fire('visibilitychange');assert.equal(frames.size,0);
  document.hidden=false;document.fire('visibilitychange');assert.equal(frames.size,1);
  window.fire('pagehide');assert.equal(frames.size,0);
  window.fire('pageshow');assert.equal(frames.size,1);
});
