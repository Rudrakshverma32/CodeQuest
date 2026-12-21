// Exercise the actual Settings handler and non-blocking Windows warning banner.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../static/app.js'), 'utf8');
const listeners = [];
const main = {addEventListener(name, fn) {if (name === 'click') listeners.push(fn)}};
const results = {isConnected:true};
const storage = new Map();
const banners = [];
const makeEl = tag => ({
  tag, id:'', className:'', style:{}, textContent:'', type:'', children:[], listeners:{},
  append(...nodes){this.children.push(...nodes)},
  addEventListener(name, fn){this.listeners[name]=fn},
  remove(){const idx=banners.indexOf(this);if(idx>=0)banners.splice(idx,1)}
});
const header = {after(el){banners.push(el)}};
const sandbox = {
  document:{
    createElement: makeEl,
    querySelector: q => q === '#diagnostic-results' ? results : q === '.workspace header' ? header : q === '#win-trust-banner' ? (banners[0] || null) : main,
    body:{classList:{toggle(){}}}
  },
  window:{addEventListener(){}},localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},
  fetch:()=>new Promise(()=>{}),setTimeout,clearTimeout,console
};
vm.createContext(sandbox);
vm.runInContext(source,sandbox);
sandbox.warnWindows(true);
sandbox.warnWindows(true);
assert.equal(banners.length,1);
assert.match(banners[0].children[0].textContent,/Job Object/);
banners[0].children[1].listeners.click();
assert.equal(banners.length,0);
assert.equal(storage.get('cq-windows-trust-v1'),'seen');
sandbox.warnWindows(true);
assert.equal(banners.length,0);
sandbox.fetch=async()=>({ok:true,text:async()=>'.sidebar function render'});
sandbox.request=async url=>({
  '/api/health':{status:'ok',version:'test'},
  '/api/bootstrap':{courses:[{}],coding:{}},
  '/api/runtime?refresh=1':{native:true,enabled:true,direct:true,languages:{python:true,java:false},
                  hints:{java:'Provide JDK'},science:{ready:false},detail:'Trusted local code only.'}
})[url];
const check=listeners.find(fn=>String(fn).includes('[data-diagnostic]'));
check({target:{closest:()=>({dataset:{diagnostic:'run'}})}}).then(()=>{
  assert.match(results.innerHTML,/PASS · python/);
  assert.match(results.innerHTML,/NOT READY · java/);
  assert.match(results.innerHTML,/Provide JDK/);
  console.log('PASS non-blocking Windows warning and per-language readiness');
}).catch(error=>{console.error(error);process.exitCode=1});
