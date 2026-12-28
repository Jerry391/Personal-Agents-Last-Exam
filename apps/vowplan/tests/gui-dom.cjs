'use strict';
// Just enough DOM to run gui/src/app.js unchanged under node --test: the
// elements, events and selectors that file uses, nothing else. It is not a
// browser (no layout, focus order or styling); see scripts/control-sweep.py
// for that.
const fs = require('node:fs'), path = require('node:path');
class Node {
  constructor(tag, text = '') { Object.assign(this, { tag, text, attrs: {}, children: [],
    parent: null, on: {}, className: '', disabled: false, checked: false }); }
  setAttribute(k, v) { this.attrs[k] = String(v);
    if (k === 'checked' || k === 'disabled') this[k] = true; }
  get value() { if (this.typed !== undefined) return this.typed;
    if (this.tag !== 'select') return this.attrs.value ?? '';
    return (this.children.find(o => 'selected' in o.attrs) || this.children[0]).attrs.value; }
  set value(v) { this.typed = String(v); }
  append(...nodes) { for (const n of nodes) { const c = n instanceof Node ? n : new Node('#text', String(n));
    c.parent = this; this.children.push(c); } }
  replaceChildren(...nodes) { for (const c of this.children) c.parent = null;
    this.children = []; this.append(...nodes); }
  replaceWith(n) { const p = this.parent; p.children[p.children.indexOf(this)] = n;
    n.parent = p; this.parent = null; }
  get isConnected() { return this === document.root || !!this.parent?.isConnected; }
  get textContent() { return this.text + this.children.map(c => c.textContent).join(''); }
  set textContent(t) { this.replaceChildren(t); }
  addEventListener(type, fn) { (this.on[type] ||= []).push(fn); }
  dispatch(type, event = {}) { for (const fn of this.on[type] || []) fn({ preventDefault() {}, ...event }); }
  click() { if (!this.disabled) this.dispatch('click'); }
  focus() { document.activeElement = this; }
  all(test) { return this.children.flatMap(c => [...(test(c) ? [c] : []), ...c.all(test)]); }
}
function matcher(sel) {
  const m = /^#([\w-]+)$/.exec(sel); if (m) return n => n.attrs.id === m[1];
  const a = /^\[([\w-]+)="([^"]*)"\]$/.exec(sel); if (a) return n => n.attrs[a[1]] === a[2];
  if (/^\w+$/.test(sel)) return n => n.tag === sel;
  throw Error('gui-dom: unsupported selector ' + sel);
}
const document = { root: new Node('body'), activeElement: null,
  createElement: tag => new Node(tag), createTextNode: t => new Node('#text', t),
  querySelectorAll: sel => document.root.all(matcher(sel)),
  querySelector: sel => document.querySelectorAll(sel)[0] || null };
// The same `el` the host serves at /shared/client.js.
const CLIENT = `export const el=(tag,attrs={},...children)=>{const n=document.createElement(tag);for(const[k,v]of Object.entries(attrs)){if(k==='class')n.className=v;else if(k.startsWith('on'))n.addEventListener(k.slice(2),v);else if(v!==false&&v!=null)n.setAttribute(k,v);}for(const c of children.flat())if(c!=null)n.append(c instanceof Node?c:document.createTextNode(String(c)));return n;};`;
const settle = () => new Promise(r => setTimeout(r, 20));
// Loads the page on a route; `api(name, args)` answers /api/call.
async function openGui(route, api) {
  const app = new Node('div'); app.setAttribute('id', 'app'); document.root.replaceChildren(app);
  const listeners = {};
  Object.assign(globalThis, { Node, document, location: { hash: '#/' + route, pathname: '/' },
    history: { replaceState() {} }, addEventListener: (t, fn) => { listeners[t] = fn; },
    fetch: async (url, init) => ({ ok: true, json: async () => url === '/api/call'
      ? api(JSON.parse(init.body).name, JSON.parse(init.body).arguments)
      : url === '/pictures/manifest.json' ? { pictures: [] } : { csrf: 'test' } }) });
  globalThis.crypto ??= require('node:crypto').webcrypto;
  const src = f => fs.readFileSync(path.join(__dirname, '../gui/src', f), 'utf8');
  const url = js => 'data:text/javascript;base64,' + Buffer.from(js).toString('base64');
  // A fresh module per page: the trailing comment makes the URL unique.
  await import(url(src('app.js').replace("'/shared/client.js'", JSON.stringify(url(CLIENT)))
    .replace("'/src/view.js'", JSON.stringify(url(src('view.js')))) + '\n//' + Math.random()));
  await settle();
  const byText = (tag, text, within = document.root) =>
    within.all(n => n.tag === tag && n.textContent === text)[0];
  const field = label => document.root.all(n => n.attrs['aria-label'] === label)[0];
  return { byText, field, settle,
    status: () => document.querySelector('#status').textContent,
    row: (tag, text) => document.root.all(n => n.tag === tag && n.textContent.includes(text)).at(-1),
    type: (label, value, event = 'input') => { const f = field(label); f.value = value; f.dispatch(event); },
    press: async (text, within) => { byText('button', text, within).click(); await settle(); },
    goto: async r => { location.hash = '#/' + r; listeners.hashchange(); await settle(); } };
}
module.exports = { openGui };
