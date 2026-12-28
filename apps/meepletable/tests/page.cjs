'use strict';
// Runs the real page controller (gui/src/app.js) without a browser or any
// package: a small stand-in for the few DOM calls it makes, wired to the
// plugin through the same /session and /api/call requests. It covers form
// state and actions, not layout, focus or native form checks.
const fs=require('node:fs'),path=require('node:path');
const read=file=>fs.readFileSync(path.join(__dirname,'../gui',file),'utf8');
const decode=s=>s.replace(/&(amp|lt|gt|quot|#39);/g,(_,k)=>({amp:'&',lt:'<',gt:'>',quot:'"','#39':"'"})[k]);
const VOID=new Set(['input','img','br']);
class El{
 constructor(tag,attrs={}){this.tag=tag;this.attrs=attrs;this.children=[];this.disabled='disabled' in attrs;this.isConnected=true;
  this.dataset=Object.fromEntries(Object.entries(attrs).filter(([k])=>k.startsWith('data-')).map(([k,v])=>[k.slice(5).replace(/-(.)/g,(_,c)=>c.toUpperCase()),v]));}
 all(){return this.children.flatMap(x=>typeof x==='string'?[]:[x,...x.all()]);}
 get textContent(){return this.children.map(x=>typeof x==='string'?x:x.textContent).join('');}
 set textContent(v){this.children=[String(v)];}
 set innerHTML(html){
  for(const old of this.all())old.isConnected=false;
  this.children=[];this._value=undefined;const stack=[this];
  for(const m of html.matchAll(/<(\/?)([a-z][a-z0-9]*)((?:\s+[a-z-]+(?:="[^"]*")?)*)\s*>|([^<]+)/g)){
   const top=stack.at(-1);
   if(m[4]!==undefined)top.children.push(decode(m[4]));
   else if(m[1]){if(top.tag!==m[2])throw new Error('Unbalanced </'+m[2]+'> in <'+top.tag+'>');stack.pop();}
   else{const el=new El(m[2],Object.fromEntries([...m[3].matchAll(/([a-z-]+)(?:="([^"]*)")?/g)].map(a=>[a[1],decode(a[2]||'')])));top.children.push(el);if(!VOID.has(m[2]))stack.push(el);}
  }
  if(stack.length!==1)throw new Error('Unclosed <'+stack.at(-1).tag+'>');
 }
 options(){return this.all().filter(x=>x.tag==='option').map(x=>({value:x.attrs.value??x.textContent,selected:'selected' in x.attrs}));}
 get value(){
  if(this._value!==undefined)return this._value;
  if(this.tag!=='select')return this.tag==='textarea'?this.textContent:this.attrs.value||'';
  const options=this.options();return (options.filter(o=>o.selected).at(-1)||options[0]||{value:''}).value;
 }
 set value(v){this._value=this.tag==='select'&&!this.options().some(o=>o.value===v)?'':v;}
 querySelectorAll(selector){
  const parts=selector.split(',').map(s=>/^([a-z]*)(?:\[([a-z-]+)(?:="([^"]*)")?\])?$/.exec(s.trim()));
  return this.all().filter(el=>parts.some(([,tag,attr,value])=>(!tag||el.tag===tag)&&(!attr||attr in el.attrs&&(value===undefined||el.attrs[attr]===value))));
 }
}
// call(name,args) answers like the host: {status,version,...} for each tool.
async function openPage(call,hash='#/mt-game-library'){
 const view=await import('../gui/src/view.js');
 const app=new El('div'),listeners={};let running=0;
 const location={pathname:'/',get hash(){return hash;},set hash(v){hash=v;setImmediate(listeners.hashchange);}};
 const env={document:{getElementById:id=>id==='app'?app:app.all().find(x=>x.attrs.id===id)||null},location,
  history:{replaceState:(_,__,url)=>{hash=url.slice(url.indexOf('#'));}},window:{scrollTo(){}},
  addEventListener:(type,fn)=>{listeners[type]=fn;},
  fetch:async(url,{body}={})=>{const p=body&&JSON.parse(body);
   running++;
   try{
    const out=url==='/api/call'?await call(p.name,p.arguments):url==='/catalog.json'?JSON.parse(read('public/catalog.json')):{csrf:'test'};
    return {ok:true,json:async()=>structuredClone(out)};
   }finally{running--;}}};
 const source=read('src/app.js').replace(/^import (\{[^}]*\}) from '\.\/src\/view\.js';$/m,'const $1=view;');
 new Function('view',...Object.keys(env),source)(view,...Object.values(env));
 const settle=async()=>{for(let idle=0;idle<5;idle=running?0:idle+1)await new Promise(setImmediate);};
 const get=id=>{const el=env.document.getElementById(id);if(!el)throw new Error('No #'+id+' on the page');return el;};
 const page={app,get,settle,
  get text(){return app.textContent.replace(/\s+/g,' ');},get hash(){return hash;},
  find:selector=>app.querySelectorAll(selector),
  async go(to){location.hash=to;await settle();},
  // A person can only press a control that is there and enabled.
  async press(selector){const el=app.querySelectorAll(selector)[0];if(!el||el.disabled)throw new Error('Cannot press '+selector);
   if(el.tag==='a')location.hash=el.attrs.href;else el.onclick();await settle();},
  set(id,value){const el=get(id);el.value=value;if(el.value!==value)throw new Error('No option '+value+' in #'+id);const event={target:el};if(el.oninput)el.oninput(event);if(el.onchange)el.onchange(event);},
  async submit(id){get(id).onsubmit({preventDefault(){}});await settle();}};
 await settle();return page;
}
module.exports={openPage};
