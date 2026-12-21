// Simulated event and storage tests. Supply the extracted THREADLY directory.
const fs=require("node:fs"),vm=require("node:vm"),path=require("node:path"),assert=require("node:assert/strict");
const read=name=>fs.readFileSync(path.join(process.argv[2],name),"utf8");
function boot(saved=null,blocked=false,script="cart.js"){
  let focus;
  class Element {
    constructor(name){this.name=name;this.children=[];this.dataset={};this.handlers={};this.textContent=""}
    append(el){this.children.push(el)}
    replaceChildren(){this.children=[]}
    addEventListener(name,fn){this.handlers[name]=fn}
    querySelectorAll(name){return this.children.flatMap(c=>[...(c.name===name?[c]:[]),...c.querySelectorAll(name)])}
    closest(){return this}
    contains(node){return this.querySelectorAll("button").includes(node)}
    setAttribute(key,v){this[key]=v}
    focus(){focus=this}
  }
  const ids=Object.fromEntries("count summary clear memory lines notice".split(" ").map(k=>[k,new Element(k)]));
  const forms=["dune","tide","fern"].map(sku=>{let f=new Element("form");f.dataset.sku=sku;f.append(new Element("button"));return f});
  const context=vm.createContext({
    document:{getElementById:id=>ids[id],createElement:t=>new Element(t),querySelectorAll:()=>forms,querySelector:()=>forms[0].children[0]},
    FormData:class{constructor(f){this.f=f}get(){return this.f.size}},
    localStorage:{getItem(){if(blocked)throw Error();return saved},setItem(k,v){if(blocked)throw Error();saved=v}}
  });
  for(const name of [script,"view.js"])vm.runInContext(read(name),context);
  return {ids,save:()=>saved,focus:()=>focus,add(i,size){const f=forms[i];f.size=size;let prevented=false;f.handlers.submit({preventDefault(){prevented=true}});assert.ok(prevented)},
    click(id){const b=ids.lines.querySelectorAll("button").find(el=>el.dataset.id===id);assert.ok(b);ids.lines.handlers.click({target:b})}};
}
const a=boot();
assert.equal(a.ids.clear.disabled,true);
a.add(0,"M");assert.match(a.ids.summary.textContent,/949\.00/);
a.add(0,"L");assert.match(a.ids.summary.textContent,/1798\.00/);
const b=boot(a.save());assert.equal(b.ids.count.textContent,2);
for(let i=0;i<5;i++)b.click("dune-M-Increase");
assert.equal(b.ids.count.textContent,6);assert.match(b.ids.notice.textContent,/limit/);
assert.equal(b.focus().dataset.id,"dune-M-Increase");
b.click("dune-L-Remove");assert.equal(b.ids.count.textContent,5);
b.click("dune-M-Decrease");assert.equal(b.ids.count.textContent,4);
b.ids.clear.handlers.click();assert.equal(b.ids.count.textContent,0);assert.equal(boot(b.save()).ids.count.textContent,0);
const c=boot(null,true);c.add(1,"S");assert.match(c.ids.memory.textContent,/unavailable/);assert.match(c.ids.summary.textContent,/1249\.00/);
assert.equal(boot("broken").ids.count.textContent,0);
const starter=boot(null,false,"practice.js");starter.add(0,"M");assert.equal(starter.ids.count.textContent,0);
console.log("PASS simulated cart events, size separation, totals, focus requests, limit, remove, clear, restore, storage errors and starter");
