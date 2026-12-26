'use strict';
const main=document.querySelector('#main'); let releaseVersion=''; let revisionData=[]; let courses=[], progress={}, solutions={}, busy=false, toastTimer; let coding={}, codingProgress={}, runtime=null, labBusy=false; const localDrafts={};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const flat=()=>courses.flatMap(c=>c.lessons.map(l=>({...l,course:c}))); const state=id=>progress[id]||{}; const solved=()=>flat().filter(l=>state(l.id).solved).length;
const xp=()=>solved()*25+Object.values(codingProgress).filter(p=>p.solved).length*25; const percent=(a,b)=>b?Math.round(a/b*100):0;
function toast(msg){const el=document.querySelector('#toast');el.textContent=msg;el.style.display='block';clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.style.display='none',2400)}
async function request(url,body,timeoutMs){
 const ms=timeoutMs||(url==='/api/bootstrap'?30000:15000);
 const isGet=!body;
 const maxAttempts=isGet?3:1;
 for(let attempt=0;attempt<maxAttempts;attempt++){
  const ctrl=typeof AbortController==='function'?new AbortController():null;
  const timer=ctrl?setTimeout(()=>ctrl.abort(),ms):null;
  try{
   const opts=body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{};
   if(ctrl)opts.signal=ctrl.signal;
   const r=await fetch(url,opts);
   const ct=r.headers?.get?.('content-type')||'';
   const data=ct.includes('json')?await r.json():await r.text();
   if(!r.ok){
    if(isGet&&r.status>=502&&r.status<=504&&attempt+1<maxAttempts){
     await new Promise(res=>setTimeout(res,300*Math.pow(3,attempt)));
     continue;
    }
    throw Error((data&&typeof data==='object'&&data.error)||('Request failed (HTTP '+r.status+')'));
   }
   return data;
  }catch(e){
   if(e?.name==='AbortError')throw Error('Request timed out. Make sure the local CodeQuest server is running.');
   if(isGet&&attempt+1<maxAttempts&&e?.name==='TypeError'){
    await new Promise(res=>setTimeout(res,300*Math.pow(3,attempt)));
    continue;
   }
   throw e;
  }finally{if(timer)clearTimeout(timer);}
 }
}
async function action(id,name,value){const result=await request('/api/action',{lesson:id,action:name,value});progress[id]=result.progress;if(result.solution)solutions[id]=result.solution;topstats();return result}
function topstats(){document.querySelector('#top-xp').textContent=xp()+' XP';document.querySelector('#top-level').textContent='LVL '+(1+Math.floor(xp()/100))}
const art=`<svg class="hero-art" viewBox="0 0 280 165" role="img" aria-label="Original pixel art of a mountain and a coding terminal" shape-rendering="crispEdges"><path fill="#2b5a52" d="M0 140h280v25H0z"/><path fill="#3f7a70" d="M0 140h15v-15h15v-15h15V95h15V80h15v15h15v15h15v15h15v15M125 140h15v-15h15v-15h15V95h15V80h15V65h15V50h15v15h15v15h15v15h15v45z"/><path fill="#96C0B7" d="M200 65h15V50h15v15h15v15h-15v-5h-15v5h-15z"/><path fill="#FEF6C9" d="M230 15h18v18h-18zM28 28h5v5h-5zM75 18h4v4h-4zM190 12h5v5h-5z"/><path fill="#1d3a35" d="M68 59h118v69H68z"/><path fill="#7fa89e" d="M65 55h124v4H65zM65 59h4v73h-4zM185 59h4v73h-4zM65 128h124v4H65z"/><path fill="#2b5a52" d="M69 59h116v13H69z"/><path fill="#FEF6C9" d="M75 63h5v5h-5zM84 63h5v5h-5z"/><path fill="#96C0B7" d="M82 85h6v5h-6zM88 90h6v5h-6zM82 95h6v5h-6zM104 95h35v5h-35z"/><path fill="#D4DFC7" d="M82 110h57v5H82zM146 110h24v5h-24z"/><path fill="#1d3a35" d="M56 132h142v7H56z"/><path fill="#7fa89e" d="M0 150h280v5H0z"/></svg>`;
function meter(n,total){return `<div class="meter" role="progressbar" aria-label="Completion" aria-valuenow="${n}" aria-valuemax="${total}" aria-valuemin="0"><span style="width:${percent(n,total)}%"></span></div>`}
const heroVisual=`<div class="hero-window" aria-hidden="true"><div class="hero-win-bar"><span class="hero-win-dot g"></span><span class="hero-win-dot"></span><span class="hero-win-dot"></span><span class="fname">quest.py</span></div><pre class="hero-win-code"><span class="hw-c"># build something real every day</span>
<span class="hw-k">def</span> <span class="hw-f">level_up</span>(lessons):
    xp = lessons * <span class="hw-s">25</span>
    <span class="hw-k">return</span> <span class="hw-s">f"LVL {1 + xp // 100}"</span>

<span class="hw-f">print</span>(<span class="hw-f">level_up</span>(<span class="hw-s">4</span>))  <span class="hw-c"># → LVL 2</span></pre></div>`;
function greetingText(){const h=new Date().getHours();return h<12?'Good morning':h<18?'Good afternoon':'Good evening'}
const COURSE_CATS=['All','Beginner-friendly','Web','Data/AI','Systems'];
const COURSE_CAT_MAP={
 python:['Beginner-friendly','Data/AI'],
 c:['Systems'],cpp:['Systems'],dsa:['Systems'],
 java:['Systems'],csharp:['Systems'],kotlin:['Systems'],
 go:['Systems'],rust:['Systems'],
 javascript:['Beginner-friendly','Web'],
 typescript:['Web'],php:['Web'],
 html:['Beginner-friendly','Web'],css:['Beginner-friendly','Web'],
 'backend-web':['Web','Systems'],dart:['Web'],
 sql:['Beginner-friendly','Data/AI'],dbms:['Data/AI'],r:['Data/AI'],
 'data-science':['Data/AI'],'machine-learning':['Data/AI'],'deep-learning':['Data/AI'],'applied-ai':['Data/AI'],
 os:['Systems'],'software-engineering':['Systems'],
 bash:['Beginner-friendly','Systems'],lua:['Beginner-friendly'],ruby:['Beginner-friendly']
};
const BUILTIN_LANGS=new Set(['html','css','sql','dbms']);
let courseSearchQuery='', courseCategory='All', runtimeLoading=false;
function applyThemePref(mode){
 const dark=mode==='dark';
 document.documentElement?.classList?.toggle('dark',dark);
 document.body?.classList?.toggle('dark',dark);
 const meta=typeof document.querySelector==='function'?document.querySelector('meta[name="theme-color"]'):null;
 if(meta?.setAttribute)meta.setAttribute('content',dark?'#1d3a35':'#FEF6C9');
 try{localStorage.setItem('cq-theme',dark?'dark':'light');}catch{}
}
function applyReduceEffects(on){
 document.documentElement?.classList?.toggle('reduce-effects',!!on);
 document.body?.classList?.toggle('reduce-effects',!!on);
 try{localStorage.setItem('cq-reduce-effects',on?'1':'0');}catch{}
}
function syncPrefsFromStorage(){
 try{
  const dark=localStorage.getItem('cq-theme')==='dark';
  document.documentElement?.classList?.toggle('dark',dark);
  document.body?.classList?.toggle('dark',dark);
  const meta=typeof document.querySelector==='function'?document.querySelector('meta[name="theme-color"]'):null;
  if(meta?.setAttribute)meta.setAttribute('content',dark?'#1d3a35':'#FEF6C9');
  const r=localStorage.getItem('cq-reduce-effects')==='1';
  document.documentElement?.classList?.toggle('reduce-effects',r);
  document.body?.classList?.toggle('reduce-effects',r);
 }catch{}
}
function courseRuntimeReady(c){
 if(BUILTIN_LANGS.has(c.id))return true;
 if(!runtime)return null;
 if(['data-science','machine-learning','deep-learning','applied-ai'].includes(c.id))return !!runtime.science?.ready;
 const lang=c.lessons?.[0]?.language||c.id;
 if(BUILTIN_LANGS.has(lang))return true;
 if(runtime.languages&&Object.prototype.hasOwnProperty.call(runtime.languages,lang))return !!runtime.languages[lang];
 if(c.id==='dsa')return !!(runtime.languages?.cpp||runtime.languages?.python);
 if(c.id==='backend-web')return !!(runtime.languages?.python||runtime.languages?.javascript);
 if(c.id==='os'||c.id==='software-engineering')return !!(runtime.languages?.c||runtime.languages?.python);
 return null;
}
function ensureRuntimeForCards(){
 if(runtime||runtimeLoading||typeof fetch!=='function')return;
 runtimeLoading=true;
 request('/api/runtime').then(r=>{
  runtime=r;
  if(typeof main.querySelectorAll==='function'){
   main.querySelectorAll('[data-course-badge]').forEach(el=>{
    const c=courses.find(x=>x.id===el.dataset.courseBadge);
    if(!c)return;
    const ok=courseRuntimeReady(c);
    if(ok===true){el.className='card-badge done';el.textContent='✓ Ready';}
    else if(ok===false){el.className='card-badge warn';el.textContent='Install needed';}
   });
  }
 }).catch(()=>{}).finally(()=>{runtimeLoading=false;});
}
function courseMatches(c){
 const catOk=courseCategory==='All'||(COURSE_CAT_MAP[c.id]||[]).includes(courseCategory);
 if(!catOk)return false;
 const q=courseSearchQuery.trim().toLowerCase();
 if(!q)return true;
 return `${c.title} ${c.id} ${c.description||''}`.toLowerCase().includes(q);
}
function courseFilterBar(){
 return `<div class="filter-bar"><input class="field" id="course-search" type="search" aria-label="Filter languages and courses" placeholder="Search languages or courses…" value="${esc(courseSearchQuery)}"><div class="chip-group" role="group" aria-label="Course categories">${COURSE_CATS.map(cat=>`<button type="button" class="chip ${courseCategory===cat?'active':''}" data-course-cat="${esc(cat)}" aria-pressed="${courseCategory===cat}">${esc(cat)}</button>`).join('')}</div></div>`;
}
function renderCourseGridHtml(){
 const list=courses.filter(courseMatches);
 return list.length?list.map(card).join(''):'<div class="empty"><strong>No matching courses</strong><p class="small" style="margin:6px 0 12px">Try a different search or category filter.</p><button type="button" data-course-clear>Clear filter</button></div>';
}
function card(c){
 let n=c.lessons.filter(l=>state(l.id).solved).length;
 const ok=courseRuntimeReady(c);
 const badge=ok===true?`<span class="card-badge done" data-course-badge="${esc(c.id)}">✓ Ready</span>`:ok===false?`<span class="card-badge warn" data-course-badge="${esc(c.id)}">Install needed</span>`:`<span class="card-badge ${c.curriculum_status==='core_path_complete'?'done':'neutral'}" data-course-badge="${esc(c.id)}">${c.curriculum_status==='core_path_complete'?'Complete':'Expanding'}</span>`;
 return `<a class="card" href="#course/${c.id}" data-course-id="${esc(c.id)}"><div class="row" style="align-items:flex-start"><div class="course-icon">${esc(c.icon)}</div><div class="card-badges">${badge}</div></div><h3>${esc(c.title)}</h3><p>${esc(c.description)}</p>${meter(n,c.lessons.length)}<div class="row small"><span>${n}/${c.lessons.length} lessons</span><span>${percent(n,c.lessons.length)}% →</span></div></a>`;
}
function stats(){const total=flat().length,done=solved(),val=xp(),lvl=1+Math.floor(val/100);return `<div class="stat-grid"><div class="panel"><div class="stat-head"><span class="small">LESSONS SOLVED</span><span class="stat-icon" aria-hidden="true">${typeof cqIcon==='function'?cqIcon('book'):'✓'}</span></div><strong>${done}/${total}</strong>${meter(done,total)}</div><div class="panel"><div class="stat-head"><span class="small">EXPERIENCE POINTS</span><span class="stat-icon" aria-hidden="true">${typeof cqIcon==='function'?cqIcon('spark'):'✦'}</span></div><strong>${val}</strong>${meter(val%100,100)}</div><div class="panel"><div class="stat-head"><span class="small">CURRENT LEVEL</span><span class="stat-icon" aria-hidden="true">${typeof cqIcon==='function'?cqIcon('compass'):'◆'}</span></div><strong>LVL ${lvl}</strong>${meter(val%100,100)}<div class="small" style="margin-top:4px">${100-(val%100)} XP to LVL ${lvl+1}</div></div></div>`}
function lessonRow(l,i){return `<a class="lesson-row" href="#lesson/${l.id}"><span class="lesson-num">${state(l.id).solved?'✓':String(i+1).padStart(2,'0')}</span><div class="info"><strong>${esc(l.title)}</strong><div class="small">${esc(l.course?.title||l.concept)} · ${l.minutes} min</div></div><span class="${state(l.id).solved?'done':'small'}">${state(l.id).solved?'Complete':'Start →'}</span></a>`}
function dailyStrip(){
 const d=adventureData;
 if(d){
  const goal=d.profile?.goal||1;
  return `<div class="daily-strip"><div class="panel daily-item"><div><span class="small">DAILY GOAL</span><div class="daily-val">${d.daily}/${goal}</div></div>${meter(Math.min(d.daily,goal),goal)}</div><div class="panel daily-item"><div><span class="small">CURRENT STREAK</span><div class="daily-val">${d.streak} ${d.streak===1?'day':'days'}</div></div><a class="button-link" href="#adventure">Quest hall →</a></div></div>`;
 }
 return `<div class="panel adventure-banner"><div><strong>Daily goal &amp; streak</strong><p class="small">Track streaks, daily objectives, and achievements in Quest hall.</p></div><a class="button-link" href="#adventure">Quest hall →</a></div>`;
}
function home(){let all=flat(),l=all.find(l=>!state(l.id).solved)||all[0],done=solved(),pct=percent(done,all.length);return `<section class="hero"><div><div class="eyebrow">${greetingText().toUpperCase()} · ${esc((l.course?.title||'CODEQUEST').toUpperCase())}</div><h1>Continue where you left off.</h1><p>Pick up <strong>${esc(l.title)}</strong> in ${esc(l.course?.title||'CodeQuest')}. Real local execution and persistent progress.</p><div class="hero-meta"><div class="row small"><span>Overall curriculum progress</span><span>${done}/${all.length} (${pct}%)</span></div>${meter(done,all.length)}</div><a class="button-link primary" href="#lesson/${l.id}">Continue learning →</a></div>${heroVisual}</section>${dailyStrip()}${stats()}<div class="section-head"><h2>Choose your language</h2><a class="gold small" href="#learn">All ${courses.length} courses →</a></div>${courseFilterBar()}<div class="cards" id="course-grid">${renderCourseGridHtml()}</div><div class="section-head"><h2>Next up</h2></div>${lessonRow(l,0)}`}
function learn(){return `<div class="eyebrow">THE WORLD MAP</div><h1>Explore courses</h1><p>All ${courses.length} courses now have complete core paths. Badges show whether your local runtime is ready.</p>${courseFilterBar()}<div class="cards" id="course-grid">${renderCourseGridHtml()}</div>`}
function course(id){let c=courses.find(c=>c.id===id);if(!c)return missing();let n=c.lessons.filter(l=>state(l.id).solved).length, practical=c.lessons.filter(l=>codingProgress[l.id]?.solved).length, complete=c.curriculum_status==='core_path_complete';return `<div class="crumb"><a href="#learn">Courses</a> / ${esc(c.title)}</div><div class="course-icon" data-course-id="${esc(c.id)}">${esc(c.icon)}</div><h1>${esc(c.title)} ${complete?'mastery path':'foundations'}</h1><p>${esc(c.description)}</p><div class="panel" data-course-id="${esc(c.id)}"><div class="row"><strong>${complete?'Core curriculum complete':'Curriculum expanding'}</strong><span class="small">${c.lessons.length} lessons</span></div><p class="small">${esc(c.curriculum_scope||'This course is still under development.')}</p>${complete?`<a class="button-link primary" href="#article/${esc(c.mastery_guide)}">Mastery checklist & capstone →</a>`:''}<div class="row"><strong>Theory progress</strong><span class="small">${n} / ${c.lessons.length}</span></div>${meter(n,c.lessons.length)}<div class="row"><strong>Coding progress</strong><span class="small">${practical} / ${c.lessons.length}</span></div>${meter(practical,c.lessons.length)}</div>${[...new Set(c.lessons.map(l=>l.chapter||'Getting started'))].map((ch,j)=>{let ls=c.lessons.filter(l=>(l.chapter||'Getting started')===ch),t=ls.filter(l=>state(l.id).solved).length,k=ls.filter(l=>codingProgress[l.id]?.solved).length;return `<div class="section-head"><h2>Chapter ${j+1} · ${esc(ch)}</h2><span class="small">${t}/${ls.length} theory · ${k}/${ls.length} coding</span></div><div class="stack">${ls.map(l=>lessonRow(l,c.lessons.indexOf(l))).join('')}</div>`}).join('')}` }

let SQL_DATA={}, ELITE_ARTICLES=[];
function sqlPanel(edit=false){
 return `<section class="callout"><h3>SQLite practice data</h3>
 <p class="small">${edit?'Edit mode starts with a new inventory table. Use Edit A, Edit B or Edit C as custom input. Only inventory can change. Finish open transactions. Output lists final SKU and quantity in SKU order.':'One read-only query per run. Leave custom input blank for A, or enter B or C. Predictions use A. Each submission checks all three datasets.'}</p>
 <p class="small">Prices are whole rupees. Match items to returns by both order_id and product_id. A missing return means zero units returned.</p>
 ${Object.entries(SQL_DATA).map(([key,tables])=>`<details class="sql-data"><summary>Dataset ${key} · view rows</summary>
 ${Object.entries(tables).filter(([name])=>!edit||name==='inventory').map(([name,[cols,rows]])=>`<details><summary>${name} (${rows.length})</summary><div class="sql-scroll" tabindex="0" aria-label="${name} dataset ${key}"><table><caption>${name}</caption><thead><tr>${cols.map(k=>`<th scope="col">${esc(k)}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map(v=>`<td>${v===null?'NULL':esc(String(v))}</td>`).join('')}</tr>`).join('')}</tbody></table>${rows.length?'':'<p>No rows</p>'}</div></details>`).join('')}</details>`).join('')}
 <a href="#article/sql-reference">SQL reference and relationships →</a></section>`
}

function lesson(id){let l=flat().find(l=>l.id===id);if(!l)return missing();let p=state(id), ls=l.course.lessons, i=ls.findIndex(x=>x.id===id), sol=solutions[id];return `<div class="crumb"><a href="#learn">Courses</a> / <a href="#course/${l.course.id}">${esc(l.course.title)}</a> / Lesson ${i+1}</div><div class="row"><div><div class="eyebrow">${esc(l.concept)} · ${l.minutes} MIN · ${esc((l.level||'Beginner').toUpperCase())}</div><h1>${esc(l.title)}</h1></div><button data-act="bookmark" aria-pressed="${!!p.bookmark}">${p.bookmark?'★ Bookmarked':'☆ Bookmark'}</button></div><div class="lesson-grid"><section class="panel"><h2>Learn the concept</h2>${l.objectives?`<div class="callout"><strong>Learning objectives</strong><ul>${l.objectives.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`:''}<p>${esc(l.explanation)}</p>${l.language==='sql'?sqlPanel():''}${projectDetail(l)}<h3>Example</h3><pre class="codeblock">${esc(l.example)}</pre><div class="small">EXPECTED OUTPUT</div><pre class="codeblock output">${esc(l.output)}</pre><div class="callout"><strong>Watch out</strong><p>${esc(l.mistake)}</p></div><h3>Personal notes</h3><label class="small" for="notes">Write anything you want to remember.</label><textarea class="field" id="notes" rows="4" maxlength="8000" placeholder="My notes…">${esc(p.notes)}</textarea><button data-act="notes" style="margin-top:10px">Save notes</button></section><section class="panel"><div class="row"><div class="eyebrow">QUEST / +25 XP</div><span class="${p.solved?'done':'small'}">${p.solved?'✓ Completed':'Not completed'}</span></div><h2>Predict the output</h2><p>${esc(l.question)}</p><pre class="codeblock">${esc(l.snippet)}</pre><label for="answer">Your predicted output</label><textarea class="field answer" id="answer" maxlength="8000" placeholder="Type the exact output…" spellcheck="false">${esc(p.draft)}</textarea><div class="actions"><button class="primary" data-act="submit">Check answer</button><button data-act="draft">Save answer</button></div><div id="feedback" role="status" class="feedback"></div><div class="small">Attempts: ${p.attempts||0} · This is an output-prediction exercise, not a code runner.</div><hr style="border:0;border-top:1px solid var(--line);margin:20px 0"><h3>Hints (${p.hints||0}/4)</h3>${l.hints.slice(0,p.hints||0).map((h,j)=>`<div class="hint"><span aria-hidden="true">💡</span> <strong>Hint ${j+1}</strong> · ${esc(h)}</div>`).join('')}<div class="actions"><button data-act="hint" ${p.hints>=4?'disabled':''}>${p.hints>=4?'All hints shown':'Reveal next hint'}</button><button data-act="solution" ${p.revealed?'disabled':''}>${p.revealed?'Solution revealed':'View solution'}</button></div>${sol?`<div class="callout"><h3>Solution</h3><pre class="codeblock output">${esc(sol.answer)}</pre><p>${esc(sol.explanation)}</p></div>`:''}</section></div><div class="panel lab-banner"><div><h3>Ready to write code?</h3><p>Practice this concept with a real coding challenge, sample tests and progressive hints.</p></div><a class="button-link primary" href="#code/${id}">Open coding lab →</a></div><div class="lesson-nav"><a class="button-link" href="${i?'#lesson/'+ls[i-1].id:'#course/'+l.course.id}">← ${i?'Previous lesson':'Course overview'}</a><a class="button-link primary" href="${i+1<ls.length?'#lesson/'+ls[i+1].id:'#course/'+l.course.id}">${i+1<ls.length?'Next lesson →':'Course overview →'}</a></div>`}
function practice(bookmarks=false){return `<div class="eyebrow">${bookmarks?'SAVED FOR LATER':'TRAINING GROUNDS'}</div><h1>${bookmarks?'Bookmarks':'Practice arena'}</h1><p>${bookmarks?'Revisit lessons you have saved.':'Reinforce what you have learned with the current output-prediction challenges.'}</p><div class="searchbar"><input class="field" id="search" type="search" aria-label="Search lessons" placeholder="Search by lesson, topic or language"><select class="field" id="filter" aria-label="Completion filter"><option value="all">All lessons</option><option value="unsolved">Not completed</option><option value="solved">Completed</option></select></div><div id="results" class="stack" data-bookmarks="${bookmarks}"></div>`}
function filter(){let el=document.querySelector('#results');if(!el)return;let q=document.querySelector('#search').value.toLowerCase(), f=document.querySelector('#filter').value;let ls=flat().filter(l=>(el.dataset.bookmarks!=='true'||state(l.id).bookmark)&&`${l.title} ${l.concept} ${l.course.title}`.toLowerCase().includes(q)&&(f==='all'||(f==='solved')===!!state(l.id).solved));el.innerHTML=ls.length?ls.map(lessonRow).join(''):'<div class="empty">No matching lessons.</div>'}
function progressPage(){return `<div class="eyebrow">YOUR JOURNEY</div><h1>Progress</h1><p>Your data is stored in a local SQLite database.</p>${stats()}<div class="cards">${courses.map(card).join('')}</div><div class="section-head"><h2>Practice history</h2></div><div class="stack">${flat().filter(l=>state(l.id).attempts).map(l=>`<div class="panel row"><a href="#lesson/${l.id}">${esc(l.title)}</a><span class="small">${state(l.id).attempts} attempt(s) · ${state(l.id).hints||0} hints · ${state(l.id).revealed?'Solution viewed':'Solution not viewed'}</span></div>`).join('')||'<div class="empty">No submissions yet. Start a lesson to see your history.</div>'}</div>`}
function settings(){const isDark=(()=>{try{return localStorage.getItem('cq-theme')==='dark'}catch{return false}})();const isReduce=(()=>{try{return localStorage.getItem('cq-reduce-effects')==='1'}catch{return false}})();return `<div class="eyebrow">LOCAL CONTROL</div><h1>Settings</h1><div class="stack">
<div class="panel"><h2>Appearance &amp; performance</h2><div class="toggle-row"><div><strong>Theme</strong><p class="small" style="margin:2px 0 0">Lemon Chiffon (light) or Deep Teal (dark).</p></div><div class="seg-group" role="group" aria-label="Color theme"><button type="button" data-theme-set="light" aria-pressed="${!isDark}">Light</button><button type="button" data-theme-set="dark" aria-pressed="${isDark}">Dark</button></div></div><div class="toggle-row"><div><strong>Reduce effects</strong><p class="small" style="margin:2px 0 0">Turns all glass blur into crisp solid surfaces for low-end PCs and integrated graphics. Also follows system reduced-motion and reduced-transparency settings.</p></div><input type="checkbox" id="opt-reduce-effects" ${isReduce?'checked':''}></div></div>
<fieldset class="panel"><legend>Progress backup</legend>
<p>Export saved lessons, coding drafts, projects and versions, reviews, adventure progress and the current Web Studio draft.</p>
<div class="actions"><button data-profile="export">Export progress</button>
<label>Backup file <input type="file" accept=".json,application/json"></label>
<button data-profile="import">Import progress</button></div><p role="status"></p></fieldset><div class="panel"><h2>Offline readiness</h2><p class="done">● Connected to your local server</p><p>Lessons, output exercises, hints, notes and progress use local files only. No cloud account or external requests are needed.</p><p>Start with <code>npm run dev</code> for localhost web mode at <code>http://localhost:3000</code> (Job Object resource limits: CPU, memory, process count, timeout and output cap; no filesystem or network isolation). Use <code>npm run dev:prompt</code> or <code>start.bat --trusted</code> to require a per-job desktop approval dialog. Linux uses the isolated runner. The static Web Studio works in the browser without a compiler.</p></div><div class="panel"><h2>Connection check</h2><p>Test this browser’s real connection to local assets, API and local runtime. Does not modify progress.</p><button data-diagnostic="run">Run connection check</button><div id="diagnostic-results" class="stack" role="status" style="margin-top:12px"></div></div><div class="panel"><h2>Editor preferences</h2><div class="toggle-row"><div><strong>Tab key inserts 4 spaces</strong><p class="small" style="margin:2px 0 0">Turn on if you prefer using Tab to indent code in the editor. Keep off for keyboard focus navigation (accessibility default).</p></div><input type="checkbox" id="opt-tab-indent" ${(()=>{try{return localStorage.getItem('cq-tab-indent')==='1'}catch{return false}})()?'checked':''}></div></div><div class="panel"><h2>Help &amp; shortcuts</h2><p>Revisit the quick welcome guide or browse keyboard shortcuts for faster navigation.</p><div class="actions"><button type="button" data-ui="onboarding">Show welcome guide</button><button type="button" data-ui="shortcuts">Keyboard shortcuts</button><button type="button" data-ui="palette">Open search (Ctrl+K)</button></div></div><div class="panel danger-zone"><h2>Danger zone</h2><p>Reset all saved theory lessons, coding progress, streaks, flashcards, and Workshop projects. An automatic SQLite backup is saved in <code>data/backups/</code> before clearing.</p><button type="button" class="danger" data-ui="reset-all">Reset all progress</button></div><div class="panel"><h2>Version</h2><p>CodeQuest ${esc(releaseVersion)} · ${courses.length} courses</p></div></div>`}
function missing(){return '<h1>Page not found</h1><p>This page does not exist.</p><a class="button-link" href="#home">Back to dashboard</a>'}
function render(){const [page,id]=location.hash.slice(1).split('/');const active=page==='course'||page==='lesson'?'learn':page==='code'?'lab':page==='article'?'elite':page||'home';document.querySelectorAll('[data-nav]').forEach(a=>a.dataset.nav===active?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));if(page!=='visualizer')pauseViz();window.disposeEditors?.();main.innerHTML=page==='adventure'?adventurePage():page==='mentor'?mentorPage():page==='workshop'?workshopPage(id):page==='elite'?elitePage():page==='journeys'?journeysPage(id):page==='article'?articlePage(id):page==='web'?webStudio():page==='visualizer'?visualizer():page==='revision'?revisionPage():page==='projects'?projects():page==='lab'?labList():page==='code'?lab(id):page==='learn'?learn():page==='course'?course(id):page==='lesson'?lesson(id):page==='practice'?practice():page==='bookmarks'?practice(true):page==='progress'?progressPage():page==='settings'?settings():!page||page==='home'?home():missing();filter();eliteFilter();topstats();if(page==='code'){refreshRuntime();enhanceEditor(document.querySelector('#source-code'),coding[id]?.language);const diffEl=document.querySelector('#run-diff');if(diffEl&&localDrafts[id]?.diff)diffEl.innerHTML=localDrafts[id].diff}if(page==='article'&&id==='os-mastery-guide')osMount(main);if(page==='article'&&id==='se-mastery-guide')seatMount(main);if(page==='article'&&id==='dart-mastery-guide')dartLab(main);if(page==='article'&&id==='r-mastery-guide')rLab(main);if(page==='article'&&id==='ds-mastery-guide')dsLab(main);if(page==='article'&&id==='ml-mastery-guide')mlLab(main);if(page==='article'&&id==='dl-mastery-guide')dlLab(main);if(page==='article'&&id==='ai-mastery-guide')aiLab(main);if(page==='article'&&id==='lua-mastery-guide')luaLab(main);if(page==='article'&&id==='ruby-mastery-guide')rubyLab(main);if(page==='article'&&id==='php-mastery-guide')phpLab(main);if(page==='article'&&id==='kotlin-mastery-guide')kotlinLab(main);if(page==='article'&&id==='csharp-mastery-guide')csharpLab(main);if(page==='article'&&id==='rust-mastery-guide')rustLab(main);if(page==='article'&&id==='go-mastery-guide')goLab(main);if(page==='article'&&id==='bash-mastery-guide')ledgerMount(main);if(page==='workshop')initWorkshop(id);if(page==='web'){
  enhanceEditor(document.querySelector('#web-html'),'html')
  enhanceEditor(document.querySelector('#web-css'),'css')
  updatePreview();
  if(typeof main.querySelectorAll==='function'){
   main.querySelectorAll('[data-web-vp]').forEach(btn=>{
    btn.addEventListener('click',()=>{
     const frame=document.querySelector('#web-frame');
     if(frame)frame.style.width=btn.dataset.webVp;
     main.querySelectorAll('[data-web-vp]').forEach(b=>b.classList.toggle('active',b===btn));
    });
   });
  }
};if(page==='adventure')loadAdventure();if(!page||page==='home'||page==='learn'||page==='progress')ensureRuntimeForCards();updateTopbar(page,id);enhanceCodeBlocks();main.firstElementChild?.classList?.add('view-enter')}
function debounce(fn,ms){let t;return (...args)=>{clearTimeout(t);t=setTimeout(()=>fn(...args),ms);};}
const debouncedFilter=debounce(()=>filter(),150);
const debouncedEliteFilter=debounce(()=>eliteFilter(),150);
const debouncedCourseFilter=debounce(()=>{const g=document.querySelector('#course-grid');if(g)g.innerHTML=renderCourseGridHtml();},150);
main.addEventListener('input',e=>{if(e.target.id==='search')debouncedFilter();else if(e.target.id==='course-search'){courseSearchQuery=e.target.value;debouncedCourseFilter();}});main.addEventListener('change',e=>{if(e.target.id==='filter')filter()});
main.addEventListener('click',e=>{const cat=e.target.closest?.('[data-course-cat]');if(cat){courseCategory=cat.dataset.courseCat;main.querySelectorAll?.('[data-course-cat]').forEach(b=>{const on=b.dataset.courseCat===courseCategory;b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on));});const g=document.querySelector('#course-grid');if(g)g.innerHTML=renderCourseGridHtml();return;}if(e.target.closest?.('[data-course-clear]')){courseSearchQuery='';courseCategory='All';const inp=document.querySelector('#course-search');if(inp)inp.value='';main.querySelectorAll?.('[data-course-cat]').forEach(b=>{const on=b.dataset.courseCat==='All';b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on));});const g=document.querySelector('#course-grid');if(g)g.innerHTML=renderCourseGridHtml();}});
main.addEventListener('click',async e=>{let b=e.target.closest('button');if(!b)return;if(!b.dataset.act||busy)return;let id=location.hash.split('/')[1],name=b.dataset.act;let a=document.querySelector('#answer'),n=document.querySelector('#notes'),answer=a?.value,notes=n?.value;if(name==='bookmark'){const prev=state(id).bookmark||0;progress[id]={...state(id),bookmark:prev?0:1};b.setAttribute('aria-pressed',String(!prev));b.textContent=!prev?'★ Bookmarked':'☆ Bookmark';try{const res=await action(id,name);b.setAttribute('aria-pressed',String(!!res.progress.bookmark));b.textContent=res.progress.bookmark?'★ Bookmarked':'☆ Bookmark';toast(res.progress.bookmark?'Bookmarked':'Bookmark removed');}catch(err){progress[id]={...state(id),bookmark:prev};b.setAttribute('aria-pressed',String(!!prev));b.textContent=prev?'★ Bookmarked':'☆ Bookmark';toast('Bookmark failed: '+err.message);}return;}if(name==='solution'&&!(await cqConfirm({title:'Reveal solution?',message:'Reveal the full solution for this lesson? This will be recorded in your progress.',confirmLabel:'Reveal solution'})))return;busy=true;b.disabled=true;try{let result=await action(id,name,name==='submit'||name==='draft'?answer:name==='notes'?notes:undefined);if(location.hash==='#lesson/'+id){render();if(name!=='submit'&&name!=='draft')document.querySelector('#answer').value=answer;if(name!=='notes')document.querySelector('#notes').value=notes;if(name==='submit'){let f=document.querySelector('#feedback');f.textContent=result.correct?'✓ Correct! Quest completed.':'✗ Not quite. Check the exact output and try a hint.';f.className='feedback '+(result.correct?'good':'bad')}if(name==='notes'||name==='draft')toast('Saved locally');}}catch(err){toast(err.message);b.disabled=false}finally{busy=false}});
window.addEventListener('hashchange',()=>{render();main.focus();window.scrollTo(0,0)});
let recoveryTimer=null;
function stopRecovery(){if(recoveryTimer){clearInterval(recoveryTimer);recoveryTimer=null;}}
function startRecovery(){
 stopRecovery();
 if(typeof setInterval!=='function'||typeof fetch!=='function')return;
 recoveryTimer=setInterval(async()=>{
  try{
   const r=await fetch('/api/health',{cache:'no-store'});
   if(r.ok){stopRecovery();bootApp();}
  }catch{}
 },4000);
}
function renderBootError(e){
 const detail=esc(e?.message||'Could not reach the local CodeQuest server.');
 main.innerHTML=`<section class="panel" role="alert" style="max-width:680px;margin:28px auto">
  <div class="eyebrow">CONNECTION ISSUE</div>
  <h1>Unable to load CodeQuest</h1>
  <p>${detail}</p>
  <p class="small">Check that the local server is running with <code>npm run dev</code>, or try opening <code>http://127.0.0.1:3000</code>. This page retries automatically every 4 seconds.</p>
  <div class="actions">
   <button type="button" class="primary" id="btn-retry-load">Retry</button>
   <a class="button-link" href="/">Reload page</a>
  </div>
 </section>`;
 main.querySelector?.('#btn-retry-load')?.addEventListener('click',()=>{
  stopRecovery();
  main.innerHTML='<div class="skeleton-wrap" aria-busy="true" aria-label="Retrying CodeQuest"><div class="skeleton skel-hero"></div><div class="stat-grid"><div class="skeleton skel-stat"></div><div class="skeleton skel-stat"></div><div class="skeleton skel-stat"></div></div></div>';
  bootApp();
 });
 startRecovery();
}
async function bootApp(){
 stopRecovery();
 try{
  syncPrefsFromStorage();
  let d;
  [d, ELITE_ARTICLES, SQL_DATA] = await Promise.all([
    request('/api/bootstrap'),request('/articles.json'),request('/datasets.json')
  ]);
  if(d.windows_execution)warnWindows(!!d.windows_direct);
  releaseVersion=d.version;
  const releaseInfo=document.querySelector('#release-info');
  if(releaseInfo)releaseInfo.textContent='v'+releaseVersion+' • '+d.courses.length+' courses';
  courses=d.courses;progress=d.progress;solutions=d.solutions;coding=d.coding||{};codingProgress=d.coding_progress||{};revisionData=d.revision||[];
  await loadReviews(d.review_state);render();maybeShowOnboarding();
 }catch(e){
  renderBootError(e);
 }
}
bootApp();
function projectDetail(l){const p=l.project;if(!p)return '';return `<div class="callout"><h3>Project brief</h3><p>${esc(p.goal)}</p><h3>Milestones</h3><ol>${p.milestones.map(x=>`<li>${esc(x)}</li>`).join('')}</ol><h3>Extension ideas</h3><ul>${p.extensions.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`}
function projects(){return `<div class="eyebrow">BUILD / MINI PROJECTS</div><h1>Project library</h1><p>Practice with original single-file terminal projects. Each has a brief, milestones, an automated coding challenge and optional extensions.</p><div class="callout"><h3>Multi-file capstones</h3><p>Build the THREADLY order API, Campus registration, the THREADLY SQL sales audit, TypeScript inventory, JavaScript cart, CSS storefront, Campus Code Day website, Java inventory service, DSA route planner, Python study log, C++ task tracker, C inventory engine, library circulation system, interactive browser quiz, Paper & Thread storefront, Systems lab or CSV report generator. The storefront runs separately after export (see its README). Each Workshop template includes runnable reference files, milestones and a review rubric.</p><a class="button-link" href="#workshop">Open Workshop capstones →</a></div><div class="cards">${flat().filter(l=>l.project).map(l=>`<article class="card" data-course-id="${esc(l.course.id)}"><div class="course-icon">${esc(l.course.icon)}</div><h3>${esc(l.title)}</h3><p>${esc(l.project.goal)}</p><p class="small">${esc(l.level)} · ${esc(l.language)} · ${codingProgress[l.id]?.solved?'Solved':'Not solved'}</p><div class="actions"><a class="button-link" href="#lesson/${l.id}">Read project brief</a><a class="button-link primary" href="#code/${l.id}">Open coding lab</a></div></article>`).join('')}</div>`}
function labList(){return `<div class="eyebrow">THE FORGE / REAL CODE</div><h1>Coding lab</h1><p>Write, run and submit programs, SQL queries and markup checks. ${Object.keys(coding).length} original challenges with progressive hints. Study-preview languages have no verified in-app runner.</p><div class="stack">${flat().filter(l=>coding[l.id]).map(l=>`<a class="lesson-row" href="#code/${l.id}"><span class="lesson-num">${codingProgress[l.id]?.solved?'✓':esc(l.course.icon)}</span><div class="info"><strong>${esc(coding[l.id].title)}</strong><div class="small">${esc(l.course.title)} · ${coding[l.id].test_count} test case(s)</div></div><span class="small">${codingProgress[l.id]?.solved?'Solved':'Start →'}</span></a>`).join('')}</div>`}
function cssDemo(source){
  if (/<|\\|@import|url\s*\(/i.test(source)) throw Error('Preview accepts local CSS without markup, backslashes, imports or URLs.');
  const card=(name,price,color,pick)=>`<article class="card" ${pick?'data-pick':''}><img width="100" height="75" alt="${name} fabric swatch" src="data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 75"><rect width="100" height="75" fill="'+color+'"/><circle cx="50" cy="38" r="26" fill="none" stroke="white"/></svg>')}"><h2>${name}</h2><p class="price">₹${price}</p><span class="badge">${pick?'Featured':'New'}</span><button type="button">Size guide</button></article>`;
  return `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'"><title>CSS practice</title><style>body{background:white;color:#163632;font-family:system-ui}h1,h2,p{margin-block:0.4em}nav{padding-block:6px}article{padding:6px}span{display:block}img{height:auto}</style><style>${source}</style><nav class="toolbar"><a href="#shop">Home</a> <a href="#items">Shop</a> <a href="#sizes">Fit</a></nav><main><h1 id="shop">THREADLY</h1><div class="products" id="items">${card('Dune',899,'#b85632',true)}${card('Tide linen tee',1199,'#215d65',false)}</div><p id="sizes">Size M · 92–97 cm</p></main>`;
}
function cssPanel(){return `<details open><summary>Storefront preview</summary><label for="css-width">Viewport width in pixels</label> <input type="number" id="css-width" min="240" max="1440" value="360"> <button type="button" id="css-show">Preview CSS</button><p class="small" id="css-message" role="status">Apply your draft to two sample cards. The buttons are for testing styles.</p><div style="overflow:auto;max-width:100%"><iframe sandbox="" title="CSS practice storefront" id="css-frame" style="border:0;display:block;max-width:none;height:320px;background:white" width="360"></iframe></div></details>`}
main.addEventListener('click',e=>{
  if(e.target.id!=='css-show')return;
  const frame=document.querySelector('#css-frame'),width=document.querySelector('#css-width'),note=document.querySelector('#css-message');
  if(!width.value||!width.reportValidity()) {note.textContent='Enter a width from 240 to 1440.';return}
  try{const doc=cssDemo(document.querySelector('#source-code').value);frame.width=width.value;frame.srcdoc=doc;note.textContent='Preview updated at '+width.value+'px. Scroll inside the frame to see more.'}
  catch(err){note.textContent=err.message}
});

function lab(id){const ex=coding[id],p=codingProgress[id]||{};if(!ex)return missing();let l=flat().find(x=>x.id===id),course=l?.course,ls=course?course.lessons.filter(x=>coding[x.id]):[],i=ls.findIndex(x=>x.id===id),prev=i>0?ls[i-1]:null,next=i>=0&&i+1<ls.length?ls[i+1]:null,backHref=course?'#course/'+course.id:'#lab',backLabel=course?course.title:'Coding lab';let navBar=`<div class="lesson-nav"><a class="button-link" href="${prev?'#code/'+prev.id:backHref}">← ${prev?'Previous exercise':'Go back to '+esc(backLabel)}</a>${course&&prev&&next?`<a class="button-link" href="${backHref}">Back to ${esc(course.title)}</a>`:''}<a class="button-link" href="${next?'#code/'+next.id:backHref}">${next?'Next exercise →':'Course overview →'}</a></div>`;let draft=localDrafts[id]||{code:p.draft??ex.starter,input:ex.sample.input};return `<div class="crumb"><a href="#lab">Coding lab</a>${course?` / <a href="#course/${course.id}">${esc(course.title)}</a>`:''} / <a href="#lesson/${id}">Read lesson</a>${i>=0?` · Exercise ${i+1}/${ls.length}`:''}</div><div class="eyebrow">${esc(ex.language)} / CODING QUEST · +25 XP</div><div class="row"><h1>${esc(ex.title)}</h1><div class="actions" style="margin:0;align-items:center"><span class="${p.solved?'done':'small'}">${p.solved?'✓ Solved':'Not solved'} · ${p.attempts||0} attempts</span><a class="button-link" href="${prev?'#code/'+prev.id:backHref}">← ${prev?'Previous':'Go back'}</a><a class="button-link" href="${next?'#code/'+next.id:backHref}">${next?'Next →':'Finish →'}</a></div></div><div class="lab-grid"><section class="panel"><h2>Mission</h2><p>${esc(ex.description)}</p>${ex.requirements?.length?`<div class="callout"><strong>Code requirements</strong><ul>${ex.requirements.map(rule=>`<li>${esc(rule)}</li>`).join('')}</ul></div>`:''}${ex.study_only?'<p class="callout">Study preview: execution is not implemented for this language. Use the theory exercise, hints and draft editor; reference code is not runtime-verified.</p>':''}${ex.runtime==='science'?'<p class="small">Requires scientific Python packages (see SCIENCE_SETUP.md). Text-output grading; figures are not exported by the runner.</p>':''}${ex.dataset?`<a class="button-link" href="/datasets/${esc(ex.dataset)}" download>Download original CSV dataset</a>`:''}${ex.language==='html'?'<p class="small">Run shows tags and text. Enter Structure or Attributes as input for details. Submit checks both. Close non-void elements explicitly and use only the requested attributes, in any order. <a href="#web">Open Web Studio →</a></p>':ex.language==='css'?'<p class="small">Submit checks selectors, property order and the full source report. Clear custom input for the full report. A spaced slash indicates a nested group. Match the requested spacing inside values. <a href="#web">Open Web Studio →</a></p>':ex.language==='sql'?sqlPanel(ex.sample.input.startsWith('Edit ')):''}<h3>Sample input</h3><pre class="codeblock">${esc(ex.sample.input||'(No input)')}</pre><h3>Sample output</h3><pre class="codeblock output">${esc(ex.sample.expected)}</pre><p class="small">${ex.test_count} test case(s) including the sample. Submit checks all cases.</p><h3>Hints (${p.hints||0}/${ex.hint_count})</h3>${(p.visible_hints||[]).map((h,i)=>`<div class="hint"><span aria-hidden="true">💡</span> <strong>Hint ${i+1}</strong> · ${esc(h)}</div>`).join('')}<div class="actions"><button data-lab="hint" ${p.hints>=ex.hint_count?'disabled':''}>${p.hints>=ex.hint_count?'All coding hints shown':'Reveal coding hint'}</button><button data-lab="solution" ${p.revealed?'disabled':''}>${p.revealed?'Coding solution revealed':'View coding solution'}</button></div>${p.solution?`<div class="callout"><h3>Reference solution</h3><pre class="codeblock">${esc(p.solution.code)}</pre><p>${esc(p.solution.explanation)}</p></div>`:''}</section><section class="panel editor-panel"><div class="ide-tabbar"><span class="ide-tab"><span class="ide-tab-dot" aria-hidden="true"></span>${esc(ex.language==='java'?'Main.java':'main.'+({python:'py',c:'c',cpp:'cpp',javascript:'js',sql:'sql',html:'html',css:'css',typescript:'ts',go:'go',ruby:'rb',php:'php',rust:'rs',csharp:'cs',kotlin:'kt',r:'R',bash:'sh',lua:'lua',dart:'dart'}[ex.language]||'txt'))}</span><span class="small">${esc(ex.language)} · <span id="lab-save-state" role="status">Saved locally</span></span></div><div class="ide-body"><p id="runtime-status" class="small" role="status" style="margin:0 0 6px">Checking runtime…</p><label for="source-code" class="small">Source code · Ctrl+Enter runs · Ctrl+F searches · ${(()=>{try{return localStorage.getItem('cq-tab-indent')==='1'?'Tab indents 4 spaces':'Tab moves focus'}catch{return 'Tab moves focus'}})()}</label><textarea class="field source-code" id="source-code" maxlength="24000" spellcheck="false" autocapitalize="off" autocomplete="off">${esc(draft.code)}</textarea><label class="small" for="custom-input">Custom input (Run Code only)</label><textarea class="field" id="custom-input" rows="3" maxlength="8000" spellcheck="false">${esc(draft.input)}</textarea><div class="actions"><button data-lab="run" disabled>Run</button><button data-lab="hint" ${p.hints>=ex.hint_count?'disabled':''}>${p.hints>=ex.hint_count?'All hints shown':'Hint'}</button><button class="primary" data-lab="submit" disabled>Submit</button><button data-lab="stop" ${labRuns.has(id)?'':'disabled'}>Stop</button><button data-lab="save">Save</button><button data-lab="reset">Reset</button><button data-lab="download">Download</button><button data-lab="clear">Clear</button><button data-mentor="lab">Pixel Mentor</button></div>${ex.language==="css"?cssPanel():""}<div class="console-wrap"><div class="console-head row" style="margin-bottom:8px"><h3>Output console</h3><span id="run-status" role="status" class="small">${labRuns.has(id)?'Job running…':'Ready'}</span></div><pre class="codeblock console" id="run-output" aria-live="polite">${esc(draft.output||'Run your code to see the output here.')}</pre><div id="run-diff"></div></div></div></section></div>${navBar}`}
async function refreshRuntime(){let id=location.hash.split('/')[1];try{runtime=runtime||await request('/api/runtime');if(location.hash!=='#code/'+id)return;const status=document.querySelector('#runtime-status');if(!status)return;let scientific=coding[id]?.runtime==='science',ok=scientific?runtime.science?.ready:runtime.languages[coding[id]?.language];status.textContent=ok?(runtime.native?(['html','css','sql'].includes(coding[id].language)?'● Local checker ready (SQLite/HTML/CSS)':runtime.direct?'● Windows runner ready (Job Object limits: CPU, memory, timeout, output cap)':'● Windows runner ready (desktop approval prompt per job)'):'● Isolated runtime available'):'Runtime unavailable for '+(scientific?'scientific Python: '+(runtime.science?.detail||'See SCIENCE_SETUP.md.'):coding[id]?.language+': '+(runtime.hints?.[coding[id]?.language]||runtime.detail));status.className='small '+(ok?'done':'');document.querySelectorAll('[data-lab=run],[data-lab=submit]').forEach(b=>b.disabled=!ok||!!labRuns.has(id));document.querySelector('[data-lab=stop]').disabled=!labRuns.has(id)}catch(e){const s=document.querySelector('#runtime-status');if(s)s.textContent=e.message}}
const labSaveTimers=new Map();
function setLabSaveState(text){const el=document.querySelector('#lab-save-state');if(el)el.textContent=text}
function captureLab(){let id=location.hash.split('/')[1],a=document.querySelector('#source-code'),b=document.querySelector('#custom-input');if(a&&b)localDrafts[id]={...localDrafts[id],code:a.value,input:b.value};return localDrafts[id]}
function clearLabAutoSave(id){const t=labSaveTimers.get(id);if(t){clearTimeout(t);labSaveTimers.delete(id)}}
function scheduleLabAutoSave(){const id=location.hash.split('/')[1];if(!id||!coding[id])return;const d=captureLab();if(!d)return;const code=d.code;setLabSaveState('Unsaved changes');clearLabAutoSave(id);labSaveTimers.set(id,setTimeout(async()=>{labSaveTimers.delete(id);try{if(location.hash==='#code/'+id)setLabSaveState('Saving…');codingProgress[id]=await request('/api/code/action',{lesson:id,action:'save',code});if(location.hash==='#code/'+id)setLabSaveState('Saved locally')}catch(err){if(location.hash==='#code/'+id)setLabSaveState('Save failed')}},800))}
main.addEventListener('input',e=>{if(e.target.id==='source-code'){captureLab();scheduleLabAutoSave()}else if(e.target.id==='custom-input')captureLab()});

function showResult(id,r){
 let text=[r.stdout&&'STDOUT\n'+r.stdout,r.stderr&&'STDERR / FEEDBACK\n'+r.stderr,r.expected!==undefined&&'EXPECTED\n'+r.expected,r.total!==undefined&&`Tests passed: ${r.passed}/${r.total}`,r.ms?`Last execution: ${r.ms} ms`:''].filter(Boolean).join('\n\n')||r.status;
 const passed=['OK','Accepted'].includes(r.status);
 let l=flat().find(x=>x.id===id),course=l?.course,ls=course?course.lessons.filter(x=>coding[x.id]):[],i=ls.findIndex(x=>x.id===id),next=i>=0&&i+1<ls.length?ls[i+1]:null;
 const verdictHtml=r.status==='Accepted'
  ?`<div class="run-verdict good" role="status"><div><strong>✓ Correct</strong> · All ${r.total??''} test case(s) passed.</div>${next?`<a class="button-link" href="#code/${esc(next.id)}">Next lesson →</a>`:(course?`<a class="button-link" href="#course/${esc(course.id)}">Course overview →</a>`:'')}</div>`
  :(!passed?`<div class="run-verdict bad" role="alert"><div><strong>✗ Not quite</strong> · ${r.stderr?'Check the error message above for line details and syntax.':'Compare your output with Expected below (spacing, casing, and line breaks).'}</div></div>`:'');
 const diffHtml=verdictHtml+(r.expected!==undefined&&!passed?renderOutputDiff(r.stdout??'',r.expected):'');
 localDrafts[id]={...localDrafts[id],output:text,diff:diffHtml};
 if(location.hash==='#code/'+id){
  document.querySelector('#run-output').textContent=text;
  const st=document.querySelector('#run-status');
  st.textContent=(passed?'✓ ':'✗ ')+r.status;
  st.className='small status-msg '+(passed?'good':'bad');
  const diffEl=document.querySelector('#run-diff');if(diffEl)diffEl.innerHTML=diffHtml;
 }
}
const delay=ms=>new Promise(r=>setTimeout(r,ms));
main.addEventListener('click',async e=>{let b=e.target.closest('[data-lab]');if(!b)return;let id=location.hash.split('/')[1],name=b.dataset.lab,ex=coding[id],d=captureLab();if(!ex||!d)return;const activeJob=labRuns.get(id);if(name==='stop'){if(activeJob){try{await request('/api/code/stop',{job:activeJob.job});toast('Stopping execution…')}catch(err){toast(err.message)}}return}if(labBusy||activeJob)return;if(name==='clear'){localDrafts[id].output='';localDrafts[id].diff='';document.querySelector('#run-output').textContent='Console cleared.';document.querySelector('#run-status').textContent='Ready';const diffEl=document.querySelector('#run-diff');if(diffEl)diffEl.innerHTML='';return}if(name==='download'){let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([d.code],{type:'text/plain'}));a.download=ex.language==='java'?'Main.java':'main.'+({python:'py',c:'c',cpp:'cpp',javascript:'js',sql:'sql',html:'html',css:'css',typescript:'ts',go:'go',ruby:'rb',php:'php',rust:'rs',csharp:'cs',kotlin:'kt',r:'R',bash:'sh',lua:'lua',dart:'dart'}[ex.language]);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);return}if(name==='reset'){if(await cqConfirm({title:'Reset starter code?',message:'Replace your current editor code with the starter template. Save first if you want to keep your draft.',confirmLabel:'Reset code',danger:true})){clearLabAutoSave(id);document.querySelector('#source-code').value=ex.starter;captureLab();document.querySelector('#source-code').dispatchEvent(new Event('input',{bubbles:true}))}return}if(name==='solution'&&!(await cqConfirm({title:'Reveal reference solution?',message:'Show the reference coding solution for this challenge? This will be recorded in your progress.',confirmLabel:'Reveal solution'})))return;labBusy=true;try{if(['hint','solution','save'].includes(name)){if(name==='save')clearLabAutoSave(id);codingProgress[id]=await request('/api/code/action',{lesson:id,action:name,code:d.code});if(location.hash==='#code/'+id){render();toast(name==='save'?'Code saved locally':name==='hint'?'Hint revealed':'Solution revealed')}return}if(['run','submit'].includes(name)){clearLabAutoSave(id);const j=await request('/api/code/start',{lesson:id,mode:name,code:d.code,input:d.input});labRuns.set(id,j)
labBusy=false
refreshRuntime()
let r
try {
  r=await followRun(j.job,text=>{
    if(location.hash==='#code/'+id){
      const status=document.querySelector('#run-status')
      if(status.textContent!==text)status.textContent=text
    }
  })
} catch(error) {
  await request('/api/code/stop',{job:j.job}).catch(()=>{})
  throw error
} finally {
  labRuns.delete(id)
}
if(r.progress)codingProgress[id]=r.progress
if(name==="submit" && location.hash==="#code/"+id)render()
showResult(id,r)
topstats()
}}catch(err){toast(err.message)}finally{labBusy=false;if(location.hash.startsWith('#code/'))refreshRuntime()}});

// Part 4: pure, deterministic algorithm traces. No learner code is evaluated here.
function algorithmFrames(kind,values,target=0){
  const a=[...values], frames=[];
  const snap=(message,active=[],done=false,extra={})=>frames.push({values:[...a],message,active,done,...extra});
  if(kind==='binary'){
    a.sort((x,y)=>x-y);let lo=0,hi=a.length-1;
    snap('Sorted input. Set low and high to the two ends.',[],false,{lo,hi});
    while(lo<=hi){let m=Math.floor((lo+hi)/2);snap(`Compare target ${target} with a[${m}] = ${a[m]}.`,[m],false,{lo,hi});if(a[m]===target){snap(`Found at sorted index ${m}.`,[m],true,{lo,hi,found:m});return frames;}if(a[m]<target)lo=m+1;else hi=m-1;}
    snap('Search interval is empty: target not found.',[],true,{lo,hi,found:-1});
  }else if(kind==='bubble'){
    snap('Start with the unsorted array.');for(let end=a.length-1;end>0;end--){let swapped=false;for(let i=0;i<end;i++){snap(`Compare indices ${i} and ${i+1}.`,[i,i+1]);if(a[i]>a[i+1]){[a[i],a[i+1]]=[a[i+1],a[i]];swapped=true;snap('Swap the out-of-order pair.',[i,i+1]);}}if(!swapped)break;}snap('Array sorted.',[],true);
  }else if(kind==='insertion'){
    snap('The first element is a sorted prefix.');for(let i=1;i<a.length;i++){let j=i;while(j>0){snap(`Compare ${a[j-1]} and ${a[j]}.`,[j-1,j]);if(a[j-1]<=a[j])break;[a[j-1],a[j]]=[a[j],a[j-1]];snap('Move the smaller item one position left.',[j-1,j]);j--;}snap(`Prefix through index ${i} is sorted.`);}snap('Array sorted.',[],true);
  }else if(kind==='bfs'){
    const g=[[1,2],[0,3,4],[0,4],[1,5],[1,2,5],[3,4]],q=[0],seen=new Set([0]),order=[];
    const step=(msg,active=[],done=false)=>frames.push({values:[0,1,2,3,4,5],message:msg,active,done,queue:[...q],seen:[...seen],order:[...order]});step('Enqueue vertex 0 and mark it discovered.',[0]);while(q.length){let v=q.shift();order.push(v);step(`Dequeue vertex ${v}.`,[v]);for(const w of g[v])if(!seen.has(w)){seen.add(w);q.push(w);step(`Discover ${w} from ${v}; enqueue it.`,[v,w]);}}step('Queue empty. BFS traversal complete.',[],true);
  }else throw Error('Unknown algorithm');return frames;
}
const viz={kind:'binary',input:'7, 1, 5, 3, 9, 11',target:'5',frames:[],index:0,speed:500,timer:null};
function pauseViz(){if(viz.timer!==null){clearInterval(viz.timer);viz.timer=null;}const b=document.querySelector('#viz-play');if(b)b.textContent='Play';}
function visualizer(){if(!viz.frames.length)viz.frames=algorithmFrames(viz.kind,[7,1,5,3,9,11],5);return `<div class="eyebrow">ALGORITHM ARENA / TRACE AND LEARN</div><h1>Algorithm visualizer</h1><p>Inspect each step of an actual algorithm trace. Change the array or target and rebuild the trace. BFS uses the labelled example graph.</p><div class="panel"><div class="viz-fields"><label>Algorithm<select id="viz-kind" class="field">${[['binary','Binary search'],['bubble','Bubble sort'],['insertion','Insertion sort'],['bfs','Breadth-first search']].map(([k,n])=>`<option value="${k}" ${viz.kind===k?'selected':''}>${n}</option>`).join('')}</select></label><label>Array (1–12 integers)<input class="field" id="viz-array" value="${esc(viz.input)}" ${viz.kind==='bfs'?'disabled':''}></label><label>Target<input class="field" id="viz-target" type="number" value="${esc(viz.target)}" ${viz.kind!=='binary'?'disabled':''}></label></div><div class="actions"><button class="primary" data-viz="build">Build trace</button><button data-viz="sample">Reset sample</button></div><p id="viz-error" role="status" class="feedback bad"></p><div id="viz-frame">${vizFrame()}</div><div class="actions"><button data-viz="prev" id="viz-prev" ${viz.index===0?'disabled':''}>← Previous step</button><button data-viz="next" id="viz-next" ${viz.index===viz.frames.length-1?'disabled':''}>Next step →</button><button data-viz="play" id="viz-play">Play</button><button data-viz="reset">Restart trace</button><label class="small">Speed <select class="field" id="viz-speed"><option value="1000" ${viz.speed===1000?'selected':''}>Slow</option><option value="500" ${viz.speed===500?'selected':''}>Normal</option><option value="200" ${viz.speed===200?'selected':''}>Fast</option></select></label></div></div><div class="callout"><strong>Complexity</strong><p id="viz-complexity">${({binary:'O(log n) search after sorting; O(1) search space.',bubble:'O(n²) worst-case time; O(1) extra space.',insertion:'O(n²) worst-case time; O(1) extra space.',bfs:'O(V+E) time; O(V) extra space.'})[viz.kind]}</p></div>`;}
function vizFrame(){const f=viz.frames[viz.index];if(!f)return '';const pos=[[45,105],[150,40],[150,170],[260,40],[260,170],[365,105]];const graph=viz.kind==='bfs'?`<svg class="viz-graph" viewBox="0 0 410 210" role="img" aria-label="Six vertex graph with highlighted traversal">${[[0,1],[0,2],[1,3],[1,4],[2,4],[3,5],[4,5]].map(([a,b])=>`<line x1="${pos[a][0]}" y1="${pos[a][1]}" x2="${pos[b][0]}" y2="${pos[b][1]}" stroke="currentColor" opacity=".45" stroke-width="2"/>`).join('')}${pos.map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="20" fill="${f.active.includes(i)?'#2b5a52':f.seen.includes(i)?'#96C0B7':'#D4DFC7'}" stroke="#1d3a35" stroke-width="1.5"/><text x="${x}" y="${y+5}" text-anchor="middle" fill="${f.active.includes(i)?'#FEF6C9':'#1d3a35'}" font-weight="bold">${i}</text>`).join('')}</svg><p>Queue: ${esc(f.queue.join(', ')||'empty')} · Visited order: ${esc(f.order.join(', ')||'none')}</p>`:`<div class="viz-array">${f.values.map((v,i)=>`<div class="viz-cell ${f.active.includes(i)?'active':''} ${f.lo!==undefined&&(i<f.lo||i>f.hi)?'muted':''}"><strong>${v}</strong><span class="small">${i}</span></div>`).join('')}</div>`;return `<div class="row"><span class="small">STEP ${viz.index+1} / ${viz.frames.length}</span><span class="${f.done?'done':'small'}">${f.done?'Complete':'Tracing'}</span></div>${graph}<p id="viz-message" aria-live="polite">${esc(f.message)}</p>${meter(viz.index+1,viz.frames.length)}`;}
function updateViz(){const el=document.querySelector('#viz-frame');if(!el)return;el.innerHTML=vizFrame();document.querySelector('#viz-prev').disabled=viz.index===0;document.querySelector('#viz-next').disabled=viz.index===viz.frames.length-1;if(viz.index===viz.frames.length-1)pauseViz();}
function buildViz(){pauseViz();const kind=document.querySelector('#viz-kind').value;const input=document.querySelector('#viz-array').value,target=document.querySelector('#viz-target').value;const tokens=input.trim().split(/[\s,]+/),values=tokens.map(Number);if(kind!=='bfs'&&(!input.trim()||tokens.length>12||tokens.some((x,i)=>!/^[-+]?\d+$/.test(x)||!Number.isSafeInteger(values[i])||Math.abs(values[i])>9999)))throw Error('Enter 1–12 integers between -9999 and 9999.');if(kind==='binary'&&(!target.trim()||!Number.isSafeInteger(Number(target))||Math.abs(Number(target))>9999))throw Error('Enter an integer target between -9999 and 9999.');Object.assign(viz,{kind,input,target,frames:algorithmFrames(kind,values,Number(target)),index:0});render();}
main.addEventListener('change',e=>{if(e.target.id==='viz-kind'){pauseViz();document.querySelector('#viz-array').disabled=e.target.value==='bfs';document.querySelector('#viz-target').disabled=e.target.value!=='binary';}if(e.target.id==='viz-speed'){const was=viz.timer!==null;pauseViz();viz.speed=Number(e.target.value);if(was)playViz();}});
function playViz(){if(viz.index===viz.frames.length-1)viz.index=0;document.querySelector('#viz-play').textContent='Pause';viz.timer=setInterval(()=>{if(viz.index<viz.frames.length-1)viz.index++;updateViz();},viz.speed);updateViz();}
main.addEventListener('click',e=>{let b=e.target.closest('[data-viz]');if(!b)return;try{switch(b.dataset.viz){case 'build':buildViz();break;case 'sample':pauseViz();Object.assign(viz,{kind:'binary',input:'7, 1, 5, 3, 9, 11',target:'5',frames:algorithmFrames('binary',[7,1,5,3,9,11],5),index:0});render();break;case 'play':viz.timer===null?playViz():pauseViz();break;case 'prev':pauseViz();viz.index=Math.max(0,viz.index-1);updateViz();break;case 'next':pauseViz();viz.index=Math.min(viz.frames.length-1,viz.index+1);updateViz();break;case 'reset':pauseViz();viz.index=0;updateViz();break;}}catch(err){document.querySelector('#viz-error').textContent=err.message;}});
// Card scheduling belongs to the local profile. Quiz attempts remain session-only.
const revisionState={course:'all',index:0,flipped:false,mode:'cards',answers:{},cards:{},today:'',saving:false,notice:''};

async function loadReviews(state){
 const r=revisionState;
 if(state){r.cards=state.cards;r.today=state.today}
 const key='cq-revision-known';
 let saved;
 try{saved=localStorage.getItem(key)}catch{return}
 if(!saved)return;
 try{
  const known=JSON.parse(saved);
  const migrated=await request('/api/revision',{action:'migrate',known});
  r.cards=migrated.cards;r.today=migrated.today;
  if(localStorage.getItem(key)===saved)localStorage.removeItem(key);
 }catch{
  r.notice='Could not finish importing flashcards. Your browser copy is still saved. Reload to retry.';
 }
}

function revisionItems(){
 const r=revisionState;
 const items=revisionData.filter(x=>r.course==='all'||x.course===r.course);
 if(r.mode!=='due')return items;
 return items.filter(x=>r.cards[x.id]?.due<=r.today)
  .sort((a,b)=>r.cards[a.id].due.localeCompare(r.cards[b.id].due));
}

function revisionPage(){
 const r=revisionState, items=revisionItems(), item=items[r.index];
 const all=revisionData.filter(x=>r.course==='all'||x.course===r.course);
 const due=all.filter(x=>r.cards[x.id]?.due<=r.today).length;
 const fresh=all.filter(x=>!r.cards[x.id]).length;
 const controls=`<div class="eyebrow">REVIEW / ACTIVE RECALL</div><h1>Revision & quizzes</h1>
 <p>Reveal a card, then rate your recall. Your next review date is saved on this computer.</p>
 <div class="actions">
 <button data-rev="cards" aria-pressed="${r.mode==='cards'}">Flashcards</button>
 <button data-rev="due" aria-pressed="${r.mode==='due'}">Due today (${due})</button>
 <button data-rev="quiz" aria-pressed="${r.mode==='quiz'}">Assessment</button>
 <label>Course <select id="rev-course" class="field"><option value="all">All courses</option>${courses.map(c=>`<option value="${c.id}" ${r.course===c.id?'selected':''}>${esc(c.title)}</option>`).join('')}</select></label>
 <a class="button-link" href="/api/revision/export" download="codequest-revision.json">Export revision</a></div>
 <p role="status">${esc(r.notice)}</p>`;
 if(!item)return controls+`<div class="panel"><h2>${r.mode==='due'?'No reviews due today':'No revision cards available'}</h2>
 <p>${fresh} new cards available in Flashcards.</p></div>`;
 const card=r.cards[item.id],scheduled=card&&card.due>r.today;
 const answered=items.filter(x=>r.answers[x.id]!==undefined).length;
 const correct=items.filter(x=>r.answers[x.id]===x.correct).length;
 const quiz=r.mode==='quiz';
 const score=quiz?`Score: ${correct}/${answered} answered`:`${fresh} new · ${due} due`;
 const ratings=[[1,'Again'],[3,'Hard'],[4,'Good'],[5,'Easy']];
 const flashcard=`<div class="callout"><p>${r.flipped?esc(item.back)+' — '+esc(item.explanation):'Recall the answer before flipping.'}</p></div>
 <p class="small">${card?(scheduled?'Next review on ':'Due since ')+esc(card.due):'New card'}</p>
 <div class="actions"><button class="primary" data-rev="flip">${r.flipped?'Hide answer':'Reveal answer'}</button>
 ${ratings.map(([grade,label])=>`<button data-rev="rate" data-grade="${grade}" ${!r.flipped||r.saving||(scheduled&&grade!==1)?'disabled':''}>${label}</button>`).join('')}</div>
 <p class="small">${scheduled?'Choose Again to bring this card back today.':'Again keeps this card due today. Hard, Good and Easy schedule the next review.'}</p>`;
 const assessment=`<div class="stack">${item.choices.map((x,i)=>`<button class="quiz-choice" data-rev="answer" data-choice="${i}" ${r.answers[item.id]!==undefined?'disabled':''}>${esc(x)}</button>`).join('')}</div>
 ${r.answers[item.id]!==undefined?`<div class="callout"><strong>${r.answers[item.id]===item.correct?'Correct!':'Not quite. Correct answer: '+esc(item.back)}</strong><p>${esc(item.explanation)}</p></div>`:''}
 <button data-rev="retry">Restart assessment</button>`;
 return controls+`<div class="panel"><div class="row"><span class="small">${r.index+1} / ${items.length}</span><span class="small">${score}</span></div><h2>${esc(item.front)}</h2>
 ${quiz?assessment:flashcard}
 <div class="actions"><button data-rev="prev" ${r.index===0?'disabled':''}>← Previous</button><button data-rev="next" ${r.index===items.length-1?'disabled':''}>Next →</button><a class="button-link" href="#lesson/${item.id}">Review lesson</a></div></div>`;
}

main.addEventListener('change',e=>{
 if(e.target.id==='rev-course'){
  Object.assign(revisionState,{course:e.target.value,index:0,flipped:false,notice:''});render();
 }
});
main.addEventListener('click',async e=>{
 const b=e.target.closest('[data-rev]'),r=revisionState;
 if(!b||r.saving)return;
 const items=revisionItems(),item=items[r.index];
 r.notice='';
 switch(b.dataset.rev){
  case 'cards':case 'due':case 'quiz':r.mode=b.dataset.rev;r.index=0;r.flipped=false;break;
  case 'flip':r.flipped=!r.flipped;break;
  case 'rate':{
   if(!item||!r.flipped)return;
   r.saving=true;
   const course=r.course;
   try{
    const response=await request('/api/revision',{action:'rate',lesson:item.id,
     reviews:r.cards[item.id]?.reviews||0,grade:Number(b.dataset.grade)});
    r.cards[item.id]=response.card;r.today=response.today;
    if(course===r.course){
     r.notice=response.card.interval_days?`Saved. Next review on ${response.card.due}.`:'Saved for another try today.';
     if(r.mode==='due'){
      r.flipped=false;
      r.index=Math.min(r.index,Math.max(0,revisionItems().length-1));
      if(!response.card.interval_days)r.index=(r.index+1)%items.length;
     }
    }
   }catch(error){r.notice='Review not saved. '+error.message}
   finally{r.saving=false}
   if(location.hash!=='#revision')return;
   break;
  }
  case 'prev':r.index=Math.max(0,r.index-1);r.flipped=false;break;
  case 'next':r.index=Math.min(items.length-1,r.index+1);r.flipped=false;break;
  case 'answer':if(item&&r.answers[item.id]===undefined)r.answers[item.id]=Number(b.dataset.choice);break;
  case 'retry':r.answers={};r.index=0;break;
 }
 render();
});

// Part 5: offline static preview. Inert template parsing, strict element/attribute
// whitelist, sandboxed frame and restrictive CSP; no scripts, forms, links or assets.
const WEB_SAMPLE={html:'<main class="card">\n  <h1>My learning quest</h1>\n  <p>One small step every day.</p>\n  <ul><li>HTML</li><li>CSS</li><li>JavaScript</li></ul>\n</main>',css:'body { font-family: sans-serif; background: #edf2ff; padding: 24px; color: #18233b; }\n.card { background: white; padding: 24px; border-radius: 12px; }\nh1 { color: #5145ba; }'};
let webDraft={...WEB_SAMPLE};
try {const v=JSON.parse(localStorage.getItem('cq-web-draft')||'null'); if(v&&typeof v.html==='string'&&typeof v.css==='string')webDraft={html:v.html.slice(0,24000),css:v.css.slice(0,24000)};}catch(_){}
function safeMarkup(source){
  const template=document.createElement('template'); template.innerHTML=source;
  const output=document.createElement('template');
  const allowed=new Set('main section article header footer nav div span h1 h2 h3 h4 h5 h6 p ul ol li strong em b i small blockquote pre code hr br table thead tbody tr th td dl dt dd figure figcaption'.split(' '));
  let removed=0;
  function copy(node, dest, depth=0){
    if(depth>60){removed++;return;}
    if(node.nodeType===3){dest.append(document.createTextNode(node.textContent));return;}
    if(node.nodeType!==1)return;
    const name=node.localName;
    if(!allowed.has(name)){removed++;return;}
    const el=document.createElement(name);
    for(const attr of ['id','class'])if(node.hasAttribute(attr))el.setAttribute(attr,node.getAttribute(attr));
    dest.append(el);for(const child of node.childNodes)copy(child,el,depth+1);
  }
  for(const child of template.content.childNodes)copy(child,output.content);return {html:output.innerHTML,removed};
}
function webStudio(){return `<div class="eyebrow">BUILD / STATIC WEB</div><h1>Web Studio</h1><p>Write HTML and CSS, then preview a real static page. Scripts, forms, links, remote assets and other active content are excluded. The preview works offline.</p><div class="lab-grid"><section class="panel editor-panel"><h2>HTML &amp; CSS editor</h2><label for="web-html">HTML</label><textarea class="field source-code web-source" id="web-html" maxlength="24000" spellcheck="false">${esc(webDraft.html)}</textarea><label for="web-css">CSS</label><textarea class="field source-code web-source" id="web-css" maxlength="24000" spellcheck="false">${esc(webDraft.css)}</textarea><div class="actions"><button class="primary" data-web="preview">Update preview</button><button data-web="save">Save draft</button><button data-web="reset">Reset sample</button><button data-web="download">Download HTML</button></div><p class="small" id="web-status" role="status"></p></section><section class="panel"><div class="web-preview-bar"><h2 style="margin:0">Live page</h2><div class="web-vp-group" role="group" aria-label="Preview viewport width"><button type="button" class="web-vp-btn active" data-web-vp="100%">Desktop</button><button type="button" class="web-vp-btn" data-web-vp="768px">Tablet</button><button type="button" class="web-vp-btn" data-web-vp="390px">Mobile</button></div></div><div class="web-frame-wrap"><iframe class="web-frame" id="web-frame" title="Sandboxed static web preview" sandbox="" referrerpolicy="no-referrer"></iframe></div><p class="small" style="margin-top:10px">The preview has an opaque origin and cannot execute JavaScript. CSS containing URLs, @ rules, backslashes or angle brackets is rejected for this limited offline studio.</p><div class="actions"><a class="button-link" href="#course/html">HTML lessons</a><a class="button-link" href="#course/css">CSS lessons</a></div></section></div>`;}
function captureWeb(){webDraft={html:document.querySelector('#web-html').value,css:document.querySelector('#web-css').value};}
function previewDocument(){const cleaned=safeMarkup(webDraft.html);if(/[<>\\@]|url\s*\(/i.test(webDraft.css))throw Error('Unsupported CSS: URLs, @ rules, backslashes and angle brackets are not allowed.');return {removed:cleaned.removed,doc:`<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><meta name="viewport" content="width=device-width,initial-scale=1"><style>${webDraft.css}</style></head><body>${cleaned.html}</body></html>`};}
function updatePreview(){const status=document.querySelector('#web-status'),frame=document.querySelector('#web-frame');if(!status||!frame)return;try{const p=previewDocument();frame.srcdoc=p.doc;status.textContent='Preview updated.'+(p.removed?` ${p.removed} unsupported element(s) omitted.`:'');return p.doc;}catch(e){frame.srcdoc='';status.textContent=e.message;return null;}}
main.addEventListener('input',e=>{if(['web-html','web-css'].includes(e.target.id))captureWeb();});
main.addEventListener('click',async e=>{const b=e.target.closest('[data-web]');if(!b)return;captureWeb();switch(b.dataset.web){case 'preview':updatePreview();break;case 'save':try{localStorage.setItem('cq-web-draft',JSON.stringify(webDraft));toast('Web draft saved in this browser');}catch(err){toast('Could not save draft: '+err.message);}break;case 'reset':if(await cqConfirm({title:'Reset Web Studio?',message:'Reset both the HTML and CSS editors back to the starter sample?',confirmLabel:'Reset sample',danger:true})){webDraft={...WEB_SAMPLE};render();}break;case 'download':{const doc=updatePreview();if(!doc)return;const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([doc],{type:'text/html'}));a.download='codequest-page.html';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);break;}}});

// Part 6: original, unlocked advanced content and guided learning paths.
const JOURNEYS=[
 {id:'cse',title:'Computer science essentials',icon:'CSE',desc:'Degree foundations with executable problem-solving simulations.',stages:[['Database management',['dbms-keys','dbms-joins','dbms-normalization','dbms-index']],['Operating systems',['os-fcfs','os-round-robin','os-pages','os-deadlock']],['Software engineering',['se-story','se-tests','se-strategy','se-capacity','se-cas','se-studio']]],future:'Build the Systems lab in My Workshop. Advanced OS internals, distributed systems remain planned.'},
 {id:'software',title:'Software engineer',icon:'SE',desc:'C/C++ foundations, problem solving and maintainable programs.',stages:[['Programming foundation',['c-hello','c-int','c-loop','c-functions']],['Memory and data',['c-arrays','c-pointers','c-memory','c-structs']],['Object-oriented design',['cpp-classes','cpp-virtual','cpp-raii']],['Algorithms and checkpoint',['dsa-binary','dsa-linked','dsa-bst','cpp-inventory']]],future:'Continue into the Computer science essentials journey for operating systems, networking, DBMS and software engineering.'},
 {id:'fullstack',title:'Full-stack developer',icon:'WEB',desc:'Semantic web pages, responsive CSS, asynchronous JavaScript, HTTP and SQLite.',stages:[['Markup and layout',['html-tags','html-list','html-semantic','html-form','css-rules','css-box','css-flex','css-grid']],['JavaScript logic',['js-vars','js-conditions','js-arrays','js-functions','js-closure','js-json','js-async','js-cart-state']],['Database fundamentals',['sql-select','sql-filter','sql-group']],['HTTP and SQLite backend',['api-status','api-validation','api-sqlite','api-transaction']]],future:'Export the Paper & Thread storefront in My Workshop and run its local server. React and Node frameworks are study-guide topics; authentication and production deployment remain planned.'},
 {id:'ai',title:'AI/ML engineer',icon:'AI',desc:'Programming and data preparation prerequisites for AI.',stages:[['Python essentials',['py-vars','py-if','py-loop','py-functions']],['Data handling',['py-lists','py-dicts','py-errors','py-generator']],['Data checkpoint',['py-counter','sql-group']],['Scientific Python',['ds-stats','ds-arrays','ds-shape','ds-frame','ds-clean']],['Model training and evaluation',['ml-split','ml-linear','ml-knn','ml-metrics','ml-project']],['Neural networks',['dl-perceptron','dl-activations','dl-forward','dl-loss','dl-backprop','dl-descent','dl-train','dl-xor']],['Applied AI',['ai-tokenize','ai-vision','ai-attention','ai-retrieval']]],future:'Framework runtime integration, embeddings, full transformers, GPU training and production ML are planned.'},
 {id:'data',title:'Data scientist',icon:'DS',desc:'Python data processing and SQL fundamentals.',stages:[['Python basics',['py-vars','py-functions','py-lists','py-dicts']],['Query data',['sql-select','sql-filter','sql-group']],['Reports',['py-budget','py-counter']],['Data analysis',['ds-stats','ds-arrays','ds-frame','ds-clean','ds-group','ds-plot','ds-sales']],['Model evaluation',['ml-split','ml-metrics','ml-project']]],future:'Advanced statistics, larger datasets, dashboards and production ML are planned.'},
 {id:'competitive',title:'Competitive programmer',icon:'CP',desc:'Complexity, data structures and interview patterns.',stages:[['C++ and complexity',['cpp-vars','cpp-vectors','cpp-lambda','dsa-complexity']],['Core data structures',['dsa-stack','dsa-queue','dsa-linked','dsa-bst']],['Algorithms',['dsa-binary','dsa-bfs','dsa-dfs','dsa-merge','dsa-dp']],['Advanced structures and graphs',['dsa-heap','dsa-hash','dsa-trie','dsa-dijkstra','dsa-knapsack']],['Elite challenges',['dsa-window','dsa-twoptr','dsa-greedy']],['Range queries and balanced trees',['dsa-prefixsum','dsa-fenwick','dsa-segment','dsa-avl']],['Graph and DP interview round',['dsa-unionfind','dsa-kruskal','dsa-toposort','dsa-lcs']]],future:'Timed contests and further advanced algorithms are planned.'}
];
function elitePage(){return `<div class="hero elite-hero"><div><div class="eyebrow">THE INNER CIRCLE / ALWAYS FREE</div><h1>Elite Academy</h1><p>Original advanced challenges, checkpoint projects, interview preparation and reference guides. No subscriptions or locked content.</p><a class="button-link primary" href="#journeys">Choose a learning journey →</a></div>${art}</div><div class="section-head"><h2>Advanced challenges</h2></div><div class="searchbar"><input id="elite-search" class="field" type="search" placeholder="Search challenge or concept" aria-label="Search elite challenges"><select id="elite-course" class="field" aria-label="Elite course filter"><option value="all">All courses</option>${courses.filter(c=>c.lessons.some(l=>l.elite)).map(c=>`<option value="${esc(c.id)}">${esc(c.title)}</option>`).join('')}</select><select id="elite-status" class="field" aria-label="Elite status filter"><option value="all">All statuses</option><option value="solved">Solved</option><option value="unsolved">Unsolved</option><option value="project">Checkpoint projects</option></select></div><div id="elite-results" class="stack"></div><div class="section-head"><h2>Bonus articles & cheat sheets</h2></div><div class="cards">${ELITE_ARTICLES.map(a=>`<a class="card" href="#article/${a.id}"><div class="eyebrow">FIELD GUIDE</div><h3>${esc(a.title)}</h3><p>${esc(a.sections[0][1])}</p><span class="gold small">Read guide →</span></a>`).join('')}</div>`}
function eliteFilter(){let el=document.querySelector('#elite-results');if(!el)return;let q=document.querySelector('#elite-search').value.toLowerCase(),c=document.querySelector('#elite-course').value,s=document.querySelector('#elite-status').value;let list=flat().filter(l=>l.elite&&(c==='all'||l.course.id===c)&&`${l.title} ${l.concept}`.toLowerCase().includes(q)&&(s==='all'||(s==='project'?l.project:(s==='solved')===!!codingProgress[l.id]?.solved)));el.innerHTML=list.map(l=>`<div class="panel row"><div><strong>${esc(l.title)}</strong><div class="small">${esc(l.course.title)} · Advanced · ${codingProgress[l.id]?.solved?'Solved':'Unsolved'}</div></div><div class="actions"><a class="button-link" href="#lesson/${l.id}">Learn</a><a class="button-link primary" href="#code/${l.id}">Challenge</a></div></div>`).join('')||'<div class="empty">No matching challenges.</div>'}
function articlePage(id){let a=ELITE_ARTICLES.find(x=>x.id===id);if(!a)return missing();return `<div class="crumb"><a href="#elite">Elite Academy</a> / Field guide</div><h1>${esc(a.title)}</h1>  ${a.id.startsWith('ruby-')?`<nav class="actions"><a class="button-link" href="#article/ruby-mastery-guide">Lending desk</a><a class="button-link" href="#article/ruby-challenges">24 challenges</a><a class="button-link" href="#article/ruby-projects">Assessments</a></nav>`:''}${a.id==='ruby-mastery-guide'?`<section class="panel"><h2>Trace a lending queue</h2><label for="rbBatch">Requests and returns separated by commas</label><input class="field" id="rbBatch" maxlength="500" value="+A,+B,+C,-A,+D,-C"><div class="actions"><button id="rbStep" class="primary">Next event</button><button id="rbAll">Process all</button><button id="rbReset">Reset</button></div><p role="status" id="rbTotals"></p><div id="rbLists" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px"></div><ol id="rbLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('lua-')?`<nav class="actions"><a class="button-link" href="#article/lua-mastery-guide">Solar rover</a><a class="button-link" href="#article/lua-challenges">24 challenges</a><a class="button-link" href="#article/lua-projects">Assessments</a></nav>`:''}${a.id==='lua-mastery-guide'?`<section class="panel"><h2>Drive the solar rover</h2><label for="luBatch">Route (L, R, C)</label><input class="field" id="luBatch" maxlength="500" value="RRRCL?"><div class="actions"><button id="luStep" class="primary">Next command</button><button id="luAll">Process all</button><button id="luReset">Reset</button></div><p role="status" id="luTotals"></p><div id="luLists" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px"></div><ol id="luLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('dart-')?`<nav class="actions"><a class="button-link" href="#article/dart-mastery-guide">Ticket kiosk</a><a class="button-link" href="#article/dart-challenges">24 challenges</a><a class="button-link" href="#article/dart-projects">Assessments</a></nav>`:''}${a.id==='dart-mastery-guide'?`<section class="panel"><h2>Operate the ticket kiosk</h2><label for="dtBatch">Commands (1, 5, T, R)</label><input class="field" id="dtBatch" maxlength="500" value="55TTR?"><div class="actions"><button id="dtStep" class="primary">Next command</button><button id="dtAll">Process all</button><button id="dtReset">Reset</button></div><p role="status" id="dtTotals"></p><div id="dtLists" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px"></div><ol id="dtLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('r-')?`<nav class="actions"><a class="button-link" href="#article/r-mastery-guide">Sensor audit</a><a class="button-link" href="#article/r-challenges">24 challenges</a><a class="button-link" href="#article/r-projects">Assessments</a></nav>`:''}${a.id==='r-mastery-guide'?`<section class="panel"><h2>Audit sensor readings</h2><label for="rsBatch">Comma-separated readings</label><input class="field" id="rsBatch" maxlength="500" value="80,NA,5,101,,99"><div class="actions"><button id="rsStep" class="primary">Next field</button><button id="rsAll">Process all</button><button id="rsReset">Reset</button></div><p role="status" id="rsTotals"></p><div id="rsLists" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px"></div><ol id="rsLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('ds-')?`<nav class="actions"><a class="button-link" href="#article/ds-mastery-guide">Returns audit</a><a class="button-link" href="#article/ds-challenges">24 challenges</a><a class="button-link" href="#article/ds-projects">Assessments</a></nav>`:''}${a.id==='ds-mastery-guide'?`<section class="panel"><h2>THREADLY returns audit</h2><label for="dsBatch">Order batch</label><input class="field" id="dsBatch" maxlength="500" value="A:50:K,B:20:R,A:9:R,bad"><div class="actions"><button id="dsStep" class="primary">Next row</button><button id="dsAll">Process all</button><button id="dsReset">Reset</button></div><p role="status" id="dsTotals"></p><div id="dsLists" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px"></div><ol id="dsLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('ml-')?`<nav class="actions"><a class="button-link" href="#article/ml-mastery-guide">Review policy</a><a class="button-link" href="#article/ml-challenges">24 challenges</a><a class="button-link" href="#article/ml-projects">Assessments</a></nav>`:''}${a.id==='ml-mastery-guide'?`<section class="panel"><h2>THREADLY review policy</h2><label for="mlBatch">Validation and test scores</label><input class="field" id="mlBatch" maxlength="500" value="50:1,60:0/80:1,45:0,20:1,10:0"><div class="actions"><button id="mlStep" class="primary">Next row</button><button id="mlAll">Process all</button><button id="mlReset">Reset</button></div><p role="status" id="mlTotals"></p><div id="mlLists" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px"></div><ol id="mlLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('dl-')?`<nav class="actions"><a class="button-link" href="#article/dl-mastery-guide">Training step</a><a class="button-link" href="#article/dl-challenges">24 challenges</a><a class="button-link" href="#article/dl-projects">Assessments</a></nav>`:''}${a.id==='dl-mastery-guide'?`<section class="panel"><h2>Trace a training step</h2><label for="dlBatch">Feature, target, w, b, v, c</label><input class="field" id="dlBatch" maxlength="500" value="2,1,1,0,2,0"><div class="actions"><button id="dlStep" class="primary">Next step</button><button id="dlAll">Run all</button><button id="dlReset">Reset</button></div><p role="status" id="dlTotals"></p><div id="dlLists" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px"></div><ol id="dlLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('ai-')?`<nav class="actions"><a class="button-link" href="#article/ai-mastery-guide">Support assistant</a><a class="button-link" href="#article/ai-challenges">24 challenges</a><a class="button-link" href="#article/ai-projects">Assessments</a></nav>`:''}${a.id==='ai-mastery-guide'?`<section class="panel"><h2>THREADLY support assistant</h2><label for="aiBatch">Ask a support question</label><input class="field" id="aiBatch" maxlength="500" value="Where is the SIZE chart?"><div class="actions"><button id="aiStep" class="primary">Next step</button><button id="aiAll">Find article</button><button id="aiReset">Reset</button></div><p role="status" id="aiTotals"></p><div id="aiLists" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px"></div><ol id="aiLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('php-')?`<nav class="actions"><a class="button-link" href="#article/php-mastery-guide">THREADLY returns</a><a class="button-link" href="#article/php-challenges">24 challenges</a><a class="button-link" href="#article/php-projects">Assessments</a></nav>`:''}${a.id==='php-mastery-guide'?`<section class="panel"><h2>Trace a return</h2><label for="phBatch">Return rows separated by commas</label><input class="field" id="phBatch" maxlength="500" value="T:1,T:2,C:1,X:5"><div class="actions"><button id="phStep" class="primary">Next row</button><button id="phAll">Process all</button><button id="phReset">Reset</button></div><p role="status" id="phTotals"></p><div id="phStock" style="display:grid;grid-template-columns:repeat(2,1fr);gap:8px"></div><ol id="phLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('kotlin-')?`<nav class="actions"><a class="button-link" href="#article/kotlin-mastery-guide">Transit lab</a><a class="button-link" href="#article/kotlin-challenges">24 challenges</a><a class="button-link" href="#article/kotlin-projects">Assessments</a></nav>`:''}${a.id==='kotlin-mastery-guide'?`<section class="panel"><h2>Trace a transit card</h2><label for="ktBatch">Commands separated by commas</label><input class="field" id="ktBatch" maxlength="500" value="I2,I5,O4,X,I1"><div class="actions"><button id="ktStep" class="primary">Next command</button><button id="ktAll">Process all</button><button id="ktReset">Reset</button></div><p role="status" id="ktTotals"></p><div id="ktZones" style="display:grid;grid-template-columns:repeat(5,1fr);gap:8px"></div><ol id="ktLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('csharp-')?`<nav class="actions"><a class="button-link" href="#article/csharp-mastery-guide">Garage lab</a><a class="button-link" href="#article/csharp-challenges">24 challenges</a><a class="button-link" href="#article/csharp-projects">Assessments</a></nav>`:''}${a.id==='csharp-mastery-guide'?`<section class="panel"><h2>Trace the garage</h2><label for="csBatch">Commands separated by commas</label><input class="field" id="csBatch" maxlength="500" value="+A,+B,+C,+D,-B,+D"><div class="actions"><button id="csStep" class="primary">Next command</button><button id="csAll">Process all</button><button id="csReset">Reset</button></div><p role="status" id="csTotals"></p><div id="csSpaces" style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px"></div><ol id="csLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('rust-')?`<nav class="actions"><a class="button-link" href="#article/rust-mastery-guide">Stockroom lab</a><a class="button-link" href="#article/rust-challenges">24 challenges</a><a class="button-link" href="#article/rust-projects">Assessments</a></nav>`:''}${a.id==='rust-mastery-guide'?`<section class="panel"><h2>Trace the stockroom</h2><label for="rsBatch">Commands separated by commas</label><input class="field" id="rsBatch" maxlength="500" value="IN:30,OUT:90,IN:0,OUT:05"><div class="actions"><button id="rsStep" class="primary">Next command</button><button id="rsAll">Process all</button><button id="rsReset">Reset</button></div><p role="status" id="rsTotals"></p><progress id="rsMeter" aria-label="Stock out of 100" max="100" value="50" style="width:100%;accent-color:#2b5a52"></progress><ol id="rsLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('go-')?`<nav class="actions"><a class="button-link" href="#article/go-mastery-guide">Shipment lab</a><a class="button-link" href="#article/go-challenges">24 challenges</a><a class="button-link" href="#article/go-projects">Assessments</a></nav>`:''}${a.id==='go-mastery-guide'?`<section class="panel"><h2>Trace a batch</h2><label for="goBatch">Comma-separated shipments</label><input id="goBatch" style="width:100%" maxlength="500" value="A=2,B=4,A=02,A=5,broken"><div class="actions"><button id="goStep">Next record</button><button id="goAll">Process all</button><button id="goReset">Reset</button></div><p role="status" id="goTotals"></p><ol id="goLog" style="overflow-wrap:anywhere"></ol></section>`:''}${a.id.startsWith('bash-')?`<nav class="actions" aria-label="Bash study materials"><a class="button-link" href="#article/bash-mastery-guide">Bash studio</a><a class="button-link" href="#article/bash-worked">Worked examples</a><a class="button-link" href="#article/bash-challenges">24 challenges</a><a class="button-link" href="#article/bash-projects">Assessments</a></nav>`:''}${a.id==='bash-mastery-guide'?ledgerLab():''}${a.id.startsWith('se-')?`<nav class="actions" aria-label="Design study materials"><a class="button-link" href="#article/se-mastery-guide">Design studio</a><a class="button-link" href="#article/se-worked">Worked examples</a><a class="button-link" href="#article/se-challenges">24 challenges</a><a class="button-link" href="#article/se-projects">Assessments</a></nav>`:''}${a.id==='se-mastery-guide'?seatLab():''}${a.id.startsWith('os-')?`<nav class="actions" aria-label="OS study materials"><a class="button-link" href="#article/os-mastery-guide">Study plan</a><a class="button-link" href="#article/os-worked">Worked numericals</a><a class="button-link" href="#article/os-challenges">27 challenges</a><a class="button-link" href="#article/os-projects">Assessments</a></nav>`:''}${a.id==='os-mastery-guide'?osLabMarkup():''} ${a.id.startsWith('webapi-')?`<nav class="actions" aria-label="Backend study materials"><a class="button-link" href="#article/webapi-mastery-guide">Study plan</a><a class="button-link" href="#article/webapi-worked">Worked order</a><a class="button-link" href="#article/webapi-challenges">27 challenges</a><a class="button-link" href="#article/webapi-projects">Assessments</a></nav>`:''} ${a.id.startsWith('dbms-')?`<nav class="actions" aria-label="DBMS study materials"><a class="button-link" href="#article/dbms-mastery-guide">Study plan</a><a class="button-link" href="#article/dbms-worked">Worked design</a><a class="button-link" href="#article/dbms-challenges">27 challenges</a><a class="button-link" href="#article/dbms-projects">Assessments</a></nav>`:''} ${a.id.startsWith('sql-')?`<nav class="actions" aria-label="SQL study materials"><a class="button-link" href="#article/sql-mastery-guide">Study plan</a><a class="button-link" href="#article/sql-reference">Quick reference</a><a class="button-link" href="#article/sql-challenges">50 challenges</a><a class="button-link" href="#article/sql-projects">Project briefs</a></nav>`:''}${a.id.startsWith('typescript-')?`<nav class="actions" aria-label="TypeScript study materials"><a class="button-link" href="#article/typescript-mastery-guide">Study plan</a><a class="button-link" href="#article/typescript-reference">Quick reference</a><a class="button-link" href="#article/typescript-challenges">50 challenges</a><a class="button-link" href="#article/typescript-projects">Project briefs</a></nav>`:''}${a.id.startsWith('javascript-')?`<nav class="actions" aria-label="JavaScript study materials"><a class="button-link" href="#article/javascript-mastery-guide">Study plan</a><a class="button-link" href="#article/javascript-reference">Quick reference</a><a class="button-link" href="#article/javascript-challenges">50 challenges</a><a class="button-link" href="#article/javascript-projects">Project briefs</a></nav>`:''}<div class="stack">${a.sections.map(([h,p])=>`<section class="panel"><h2>${esc(h)}</h2><p>${esc(p)}</p></section>`).join('')}</div><div class="actions"><a class="button-link primary" href="#lesson/${a.link}">Try related lesson</a><button data-guide="${a.id}">Download guide</button><button type="button" data-ui="print" class="btn-inline">${typeof cqIcon==='function'?cqIcon('print'):''}Print guide</button></div>`}
function journeyStats(j){let ids=[...new Set(j.stages.flatMap(s=>s[1]))],done=ids.filter(i=>state(i).solved&&codingProgress[i]?.solved).length;return {ids,done,next:ids.find(i=>!state(i).solved||!codingProgress[i]?.solved)}}
function journeysPage(id){if(!id)return `<div class="eyebrow">YOUR CAREER MAP</div><h1>Learning journeys</h1><p>Guided paths through the available curriculum. Completion requires both the lesson and coding exercise. Future courses are explicitly marked as planned.</p><div class="cards">${JOURNEYS.map(j=>{let p=journeyStats(j);return `<a class="card" href="#journeys/${j.id}"><div class="course-icon">${esc(j.icon)}</div><h3>${esc(j.title)}</h3><p>${esc(j.desc)}</p>${meter(p.done,p.ids.length)}<div class="small">${p.done}/${p.ids.length} available milestones mastered →</div></a>`}).join('')}</div>`;let j=JOURNEYS.find(x=>x.id===id);if(!j)return missing();let p=journeyStats(j);let next=p.next;return `<div class="crumb"><a href="#journeys">Learning journeys</a> / ${esc(j.title)}</div><h1>${esc(j.title)}</h1><p>${esc(j.desc)}</p><div class="panel"><strong>${p.done}/${p.ids.length} available milestones mastered</strong>${meter(p.done,p.ids.length)}${next?`<a class="button-link primary" href="#${state(next).solved?'code':'lesson'}/${next}">Continue journey →</a>`:'<p class="done">Available milestones mastered!</p>'}</div>${j.stages.map(([title,ids],n)=>`<div class="section-head"><h2>${n+1}. ${esc(title)}</h2></div><div class="stack">${ids.map(i=>{let l=flat().find(x=>x.id===i);return `<div class="panel row"><div><strong>${esc(l.title)}</strong><div class="small">Theory: ${state(i).solved?'done':'pending'} · Coding: ${codingProgress[i]?.solved?'done':'pending'}</div></div><div class="actions"><a class="button-link" href="#lesson/${i}">Lesson</a><a class="button-link" href="#code/${i}">Code</a></div></div>`}).join('')}</div>`).join('')}<div class="section-head"><h2>Future expansion</h2></div><div class="panel"><p>${esc(j.future)}</p></div>`}
main.addEventListener('input',e=>{if(e.target.id==='elite-search')debouncedEliteFilter()});main.addEventListener('change',e=>{if(['elite-course','elite-status'].includes(e.target.id))eliteFilter()});
main.addEventListener('click',async e=>{const b=e.target.closest('[data-guide],[data-diagnostic]');if(!b)return;if(b.dataset.guide){let a=ELITE_ARTICLES.find(x=>x.id===b.dataset.guide);if(!a)return;let link=document.createElement('a');link.href=URL.createObjectURL(new Blob([`# ${a.title}\n\n`+a.sections.map(([h,p])=>`## ${h}\n${p}`).join('\n\n')],{type:'text/markdown'}));link.download=`codequest-${a.id}.md`;link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);return;}let box=document.querySelector('#diagnostic-results');b.disabled=true;box.textContent='Checking local connection and local runtimes…';const results=[];async function check(label,fn){try{let detail=await fn();results.push([label,true,detail]);}catch(err){results.push([label,false,err.message]);}}await check('Local HTTP health',async()=>{let d=await request('/api/health');if(d.status!=='ok')throw Error('Unexpected health response');return 'Server '+d.version});await check('Static assets',async()=>{for(let [path,marker] of [['/app.js','function render'],['/styles.css','.sidebar']]){let r=await fetch(path);if(!r.ok||!(await r.text()).includes(marker))throw Error('Asset unavailable: '+path);}return 'JavaScript and CSS received over HTTP';});await check('Learning API',async()=>{let d=await request('/api/bootstrap');if(!d.courses?.length||!d.coding)throw Error('Missing curriculum');return d.courses.length+' courses received';});await check('Local runtimes',async()=>{let d=await request('/api/runtime?refresh=1');runtime=d;if(d.native){
 if(!d.enabled)throw Error(d.detail);
 for(const [lang,ok] of Object.entries(d.languages)){
  if(lang!=='science')results.push([lang,ok,ok?'Local tool detected':d.hints[lang]]);
 }
 return d.detail;
}if(!d.ready||!Object.values(d.languages).every(Boolean))throw Error(d.detail+' Available: '+Object.entries(d.languages).filter(x=>x[1]).map(x=>x[0]).join(', '));return Object.keys(d.languages).join(', ')+' ready';});await check('Optional scientific Python',async()=>{if(!runtime?.science?.ready)throw Error(runtime?.science?.detail||'See SCIENCE_SETUP.md.');return runtime.science.detail;});if(box.isConnected){box.innerHTML=results.map(([n,ok,d])=>`<div class="callout"><strong class="${ok?'done':''}">${ok?'PASS':'NOT READY'} · ${esc(n)}</strong><p>${esc(d)}</p></div>`).join('');b.disabled=false;}});

const workshopCache=new Map();let workshopList=null,workshopLoading=false,workshopError='',workshopBusy=false;
const workshopTemplates=[['python','Python · modules'],['c','C · header and source'],['cpp','C++ · header and source'],['javascript','JavaScript · modules'],['web','HTML/CSS · exportable site'],['budget','Expense summary · guided Python project'],['library','Library circulation · Python capstone'],['webquiz','Interactive quiz · browser DOM capstone (export)'],['storefront','Paper & Thread · full-stack storefront (export)'],['systems','Systems lab · scheduling and memory capstone'],['csv-report','CSV report generator · Python capstone'],['c-inventory','C inventory engine · mastery capstone'],['cpp-task-tracker','C++ task tracker · mastery capstone'],['python-study-log','Python study log · mastery capstone'],['dsa-route-planner','DSA route planner · mastery capstone'],['java-inventory','Java inventory service · mastery capstone'],['html-campus','Campus Code Day · HTML capstone (export)'],['css-threadly','THREADLY · CSS storefront (export)'],['js-threadly','THREADLY JavaScript cart · Node tests and browser export'],['ts-inventory','THREADLY TypeScript inventory · strict modules'],['sql-threadly','THREADLY SQL sales audit · SQLite'],['dbms-campus','Campus registration · DBMS'],['webapi-orders','THREADLY order API · Backend'],['os-studio','Scheduler and memory lab · OS'],['se-studio','The last seat · System design'],['bash-studio','Order ledger · Bash'],['blank','Blank text project']];
function validWorkshopEntry(n){return n==='main.ts'||n==='Main.java'||/[.](py|c|cpp|js|sh)$/.test(n);}
function workshopPage(id){
 if(!id)return `<div class="eyebrow">BUILD / YOUR OWN IDE</div><h1>My Workshop</h1><p>Create, import and run your own multi-file programs. Files are saved locally in SQLite; export a ZIP to keep an independent backup.</p><div class="workshop-grid"><section class="panel"><h2>New project</h2><label for="ws-new-name">Project name</label><input id="ws-new-name" class="field" maxlength="80" placeholder="My new project"><label for="ws-template">Starter template</label><select id="ws-template" class="field">${workshopTemplates.map(([v,n])=>`<option value="${v}">${esc(n)}</option>`).join('')}</select><div class="actions"><button class="primary" data-ws="create">Create project</button></div><h3>Import text ZIP</h3><p class="small">Up to 32 UTF-8 source files; 96 KB total. No binaries or dependencies.</p><input id="ws-import" type="file" accept=".zip,application/zip" class="field"><button data-ws="import">Import ZIP</button></section><section class="panel"><h2>Saved projects</h2><div id="ws-list">${workshopList===null?'<div aria-busy="true"><div class="skeleton skel-row"></div><div class="skeleton skel-row"></div><div class="skeleton skel-row"></div></div>':workshopList.length?workshopList.map(p=>`<a class="lesson-row" href="#workshop/${esc(p.id)}"><div class="info"><strong>${esc(p.name)}</strong><div class="small">Revision ${p.rev} · ${esc(p.updated)} UTC</div></div>Open →</a>`).join(''):'<p>No projects yet. Create one using a template.</p>'}</div><p id="ws-message" role="status">${esc(workshopError)}</p></section></div>`;
 const p=workshopCache.get(id);if(!p)return `<a href="#workshop">← My Workshop</a><h1>Opening project</h1><p id="ws-message" role="status">${esc(workshopError||'Loading saved files…')}</p>`;
 const names=Object.keys(p.files).sort();if(!names.includes(p.selected))p.selected=names[0];if(!names.includes(p.entry)||!validWorkshopEntry(p.entry))p.entry=names.find(x=>x==='main.ts'||x==='Main.java'||/^main[.](py|c|cpp|js|sh)$/.test(x))||names.find(validWorkshopEntry)||'';
 return `<div class="crumb"><a href="#workshop">My Workshop</a> / Project</div><div class="eyebrow">LOCAL WORKSPACE / REVISION ${p.rev}</div><div class="row"><h1>${esc(p.name)}</h1><span class="small" id="ws-save-state" role="status">${p.dirty?'Unsaved changes':'Saved locally'}</span></div><div class="actions"><button data-ws="save" class="primary">Save project</button><button data-ws="snapshot">Save version</button><button data-ws="export">Export ZIP</button><button data-ws="duplicate">Duplicate</button><button data-ws="delete">Delete project</button></div><div class="workshop-grid"><section class="panel"><h2>Explorer</h2><label for="ws-name">Project name</label><input id="ws-name" class="field" maxlength="80" value="${esc(p.name)}"><div class="ws-files">${names.map(n=>`<button class="ws-file ${n===p.selected?'selected':''}" data-ws-file="${esc(n)}" title="${esc(n)}">${n.includes('/')?'↳ ':''}${esc(middleTruncate(n,28))}</button>`).join('')}</div><label for="ws-path">New file or rename path</label><input id="ws-path" class="field" placeholder="src/helpers.py" maxlength="160"><p class="small">Use / to create folders or move files. Folders are derived from file paths.</p><div class="actions"><button data-ws="add">Add file</button><button data-ws="rename">Rename / move</button><button data-ws="remove">Delete file</button></div><h3>Version history</h3><p class="small">Up to ten manual snapshots. Restore replaces the current files.</p><select class="field" id="ws-version" aria-label="Saved version">${p.versions.length?p.versions.map(v=>`<option value="${esc(v.id)}">${esc(v.created)} UTC · ${esc(v.id.slice(0,6))}</option>`).join(''):'<option value="">No saved versions</option>'}</select><button data-ws="restore" ${p.versions.length?'':'disabled'}>Restore version</button></section><section class="panel editor-panel"><h2>${esc(p.selected)}</h2><label class="small" for="ws-source">Source · Ctrl+Enter runs · Ctrl+F searches</label><textarea class="field source-code" id="ws-source" spellcheck="false" maxlength="24000" autocomplete="off">${esc(p.files[p.selected])}</textarea><label for="ws-entry">Run entry (Bash, Python, C, C++, JavaScript, TypeScript main.ts, Java Main.java)</label><select id="ws-entry" class="field">${names.filter(validWorkshopEntry).map(n=>`<option value="${esc(n)}" ${n===p.entry?'selected':''}>${esc(n)}</option>`).join('')||'<option value="">No runnable entry</option>'}</select><label for="ws-input">Standard input</label><textarea class="field" id="ws-input" rows="2" maxlength="8000">${esc(p.input||'')}</textarea><p class="small">C/C++ compile all matching source files. HTML/CSS can be exported or copied into Web Studio. Browser DOM projects: export ZIP, review the files and open index.html locally. They do not run in the static preview. Other text files are editable, not executable here.</p><div class="actions"><button class="primary" data-ws="run" ${!p.entry||p.running?'disabled':''}>Run project</button><button data-ws="stop" ${p.job?'':'disabled'}>Stop project</button><button data-ws="clear">Clear output</button><button data-mentor="workshop">Ask Pixel Mentor</button><a class="button-link" href="#web">Web Studio</a></div><div class="row"><h3>Project console</h3><span class="small" id="ws-run-status" role="status">${esc(p.runStatus||'Ready')}</span></div><pre class="codeblock console" id="ws-output" aria-live="polite">${esc(p.output||'Run a project to see real output.')}</pre><p id="ws-message" role="status">${esc(p.error||'')}</p></section></div>`;
}
function activeWorkshop(){return workshopCache.get(location.hash.split('/')[1]);}
function workshopMessage(message){const p=activeWorkshop();if(p)p.error=message;else workshopError=message;const el=document.querySelector('#ws-message');if(el)el.textContent=message;}
function workshopStatus(p,text){if(activeWorkshop()===p){let el=document.querySelector('#ws-save-state');if(el)el.textContent=text;}}
function assignWorkshop(data){let p=workshopCache.get(data.id);if(p){Object.assign(p,data,{dirty:false});return p;}p={...data,dirty:false,selected:Object.keys(data.files).sort()[0],input:'',edit:0};workshopCache.set(data.id,p);return p;}
async function initWorkshop(id){if(!id){if(workshopList!==null||workshopLoading)return;workshopLoading=true;try{workshopList=(await request('/api/workshop')).projects;if(location.hash==='#workshop'){
  const list=document.querySelector('#ws-list')
  const template=document.createElement('template')
  template.innerHTML=workshopPage()
  list.replaceWith(template.content.querySelector('#ws-list'))
}}catch(e){workshopMessage(e.message);}finally{workshopLoading=false;}return;}
 const p=workshopCache.get(id);if(p){enhanceEditor(document.querySelector('#ws-source'),p.selected.split('.').pop());return;}try{const data=await request('/api/workshop/action',{action:'get',id});if(!workshopCache.has(id))assignWorkshop(data);if(location.hash==='#workshop/'+id)render();}catch(e){if(location.hash==='#workshop/'+id)workshopMessage(e.message);}}
async function saveWorkshop(p){clearTimeout(p.timer);if(p.saving){await p.saving;if(p.dirty)return saveWorkshop(p);return;}if(!p.dirty)return;let edit=p.edit;let snapshot={...p.files};let name=p.name;workshopStatus(p,'Saving…');p.saving=(async()=>{let d=await request('/api/workshop/action',{action:'save',id:p.id,rev:p.rev,name,files:snapshot});p.rev=d.rev;p.versions=d.versions;if(p.edit===edit)p.dirty=false;workshopList=null;if(location.hash==='#workshop')initWorkshop();workshopStatus(p,p.dirty?'Unsaved changes':'Saved locally');})();try{await p.saving;}catch(e){workshopStatus(p,'Save failed');p.error=e.message;if(activeWorkshop()===p)workshopMessage(e.message);throw e;}finally{p.saving=null;}if(p.dirty)return saveWorkshop(p);}
function dirtyWorkshop(p){p.edit++;p.dirty=true;workshopStatus(p,'Unsaved changes');clearTimeout(p.timer);p.timer=setTimeout(()=>saveWorkshop(p).catch(()=>{}),650);}
window.addEventListener('beforeunload',e=>{if([...workshopCache.values()].some(p=>p.dirty||p.saving)){e.preventDefault();e.returnValue='';}});
main.addEventListener('input',e=>{const p=activeWorkshop();if(!p)return;if(e.target.id==='ws-source'){p.files[p.selected]=e.target.value;dirtyWorkshop(p);}else if(e.target.id==='ws-name'){p.name=e.target.value;dirtyWorkshop(p);}else if(e.target.id==='ws-input')p.input=e.target.value;});
main.addEventListener('change',e=>{const p=activeWorkshop();if(p&&e.target.id==='ws-entry')p.entry=e.target.value;});
function validWorkshopPath(n){return n.length<=160&&n.split('/').every(s=>/^[A-Za-z0-9_][A-Za-z0-9_. -]{0,59}$/.test(s)&&!/[. ]$/.test(s)&&!/^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)/i.test(s))&&/\.(py|c|cpp|h|hpp|js|sh|ts|java|txt|md|json|html|css|sql)$/i.test(n);}
function workshopPathAvailable(p,n,old){if(!validWorkshopPath(n))throw Error('Use a valid relative text file path, e.g. src/helper.py.');const low=n.toLowerCase();if(Object.keys(p.files).filter(k=>k!==old).some(k=>{k=k.toLowerCase();return k===low||k.startsWith(low+'/')||low.startsWith(k+'/')}))throw Error('Path already exists or conflicts with a folder.');}
function downloadWorkshop(data,name){let binary=atob(data);let bytes=Uint8Array.from(binary,c=>c.charCodeAt(0));let link=document.createElement('a');link.href=URL.createObjectURL(new Blob([bytes],{type:'application/zip'}));link.download=name.replace(/[^A-Za-z0-9_-]/g,'_')+'.zip';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);}
main.addEventListener('click',async e=>{const file=e.target.closest('[data-ws-file]'),b=e.target.closest('[data-ws]');if(!file&&!b)return;let p=activeWorkshop();if(file&&p){p.selected=file.dataset.wsFile;render();return;}if(b.dataset.ws==='stop' && p?.job){
  try {await request('/api/code/stop',{job:p.job})} catch(err){workshopMessage(err.message)}
  return
}
if(workshopBusy)return;
if(b.dataset.ws==='run' && p)return runWorkshop(p)
let action=b.dataset.ws;workshopBusy=true;b.disabled=true;try{
 if(action==='create'||action==='import'){let name=document.querySelector('#ws-new-name').value.trim();let payload={action,name,template:document.querySelector('#ws-template').value};if(action==='import'){let f=document.querySelector('#ws-import').files[0];if(!f||f.size>160000)throw Error('Choose a ZIP no larger than 160 KB.');payload.name=name||f.name.replace(/\.zip$/i,'');let bytes=new Uint8Array(await f.arrayBuffer()),binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));payload.zip=btoa(binary);}let d=await request('/api/workshop/action',payload);assignWorkshop(d);workshopList=null;location.hash='workshop/'+d.id;return;}
 if(!p)return;
 if(['add','rename','remove'].includes(action)){let n=document.querySelector('#ws-path').value.trim();if(action==='remove'){if(Object.keys(p.files).length===1)throw Error('Keep at least one file.');if(!(await cqConfirm({title:'Delete file?',message:'Remove '+p.selected+' from this project?',confirmLabel:'Delete file',danger:true})))return;delete p.files[p.selected];p.selected=Object.keys(p.files).sort()[0];}else{workshopPathAvailable(p,n,action==='rename'?p.selected:null);if(action==='add'){if(Object.keys(p.files).length>=32)throw Error('File limit reached.');p.files[n]='';}else if(n!==p.selected){p.files[n]=p.files[p.selected];delete p.files[p.selected];if(p.entry===p.selected)p.entry=n;}p.selected=n;}dirtyWorkshop(p);render();return;}
 if(action==='clear'){p.output='';p.runStatus='Ready';render();return;}

 await saveWorkshop(p);if(action==='save'){toast('Project saved');return;}if(action==='delete'&&!(await cqConfirm({title:'Delete project?',message:'Delete this project and all saved versions? Export a ZIP first if you want a backup.',confirmLabel:'Delete project',danger:true})))return;if(action==='restore'&&!(await cqConfirm({title:'Restore version?',message:'Replace the current project files with this saved snapshot?',confirmLabel:'Restore version'})))return;
 const payload={action,id:p.id,rev:p.rev,version:document.querySelector('#ws-version')?.value,name:p.name+' copy'};if(action==='duplicate')payload.name=p.name.slice(0,75)+' copy';let d=await request('/api/workshop/action',payload);if(action==='export'){downloadWorkshop(d.zip,p.name);return;}if(action==='delete'){workshopCache.delete(p.id);workshopList=null;location.hash='workshop';return;}if(action==='duplicate'){assignWorkshop(d);workshopList=null;location.hash='workshop/'+d.id;return;}assignWorkshop(d);workshopList=null;render();toast(action==='snapshot'?'Version saved':'Version restored');
 }catch(err){workshopMessage(err.message);}finally{workshopBusy=false;if(b.isConnected)b.disabled=false;}});

// Part 8: Pixel Mentor, separate local guidance and opt-in model output.
const mentorDraft={mode:'explain',language:'general',lesson:'',question:'',code:'',error:'',model:'',consent:false};let mentorResult=null,mentorStatus=null,mentorBusy=false;
function mentorPage(){return `<div class="eyebrow">YOUR OFFLINE LEARNING COMPANION</div><section class="hero mentor-hero"><div><h1>Pixel Mentor</h1><p>Understand the next step, not just the answer. Get original offline explanations, debugging guidance, hints and practice recommendations.</p><span class="done">● Knowledge mode works without an AI model</span></div><div class="mentor-avatar" aria-hidden="true"><span>▣ ▣</span><b> &gt;_ </b></div></section><div class="lab-grid"><section class="panel editor-panel"><h2>Ask your mentor</h2><label for="mentor-mode">Assistance mode</label><select id="mentor-mode" class="field">${[['explain','Explain a concept'],['debug','Explain an error'],['review','Review my code'],['hint','Give a conceptual hint'],['practice','Recommend practice']].map(([v,n])=>`<option value="${v}" ${mentorDraft.mode===v?'selected':''}>${n}</option>`).join('')}</select><label for="mentor-language">Language</label><select id="mentor-language" class="field">${['general','python','c','cpp','java','javascript','sql','html','css','typescript','go','php','ruby','rust','csharp','kotlin','r','bash','lua','dart'].map(v=>`<option ${mentorDraft.language===v?'selected':''}>${v}</option>`).join('')}</select><label for="mentor-lesson">Lesson context (optional; sets language)</label><select id="mentor-lesson" class="field"><option value="">No lesson selected</option>${flat().map(l=>`<option value="${esc(l.id)}" ${mentorDraft.lesson===l.id?'selected':''}>${esc(l.course.title)} · ${esc(l.title)}</option>`).join('')}</select><label for="mentor-question">Question</label><textarea id="mentor-question" class="field" rows="3" maxlength="2000" placeholder="Why does binary search require sorted data?">${esc(mentorDraft.question)}</textarea><label for="mentor-code">Code (optional)</label><textarea id="mentor-code" class="field source-code mentor-source" rows="6" maxlength="24000" spellcheck="false">${esc(mentorDraft.code)}</textarea><label for="mentor-error">Console / error (optional)</label><textarea id="mentor-error" class="field" rows="3" maxlength="8000">${esc(mentorDraft.error)}</textarea><div class="actions"><button class="primary" data-mentor="ask" ${mentorBusy?'disabled':''}>Ask mentor</button><button data-mentor="clear" ${mentorBusy?'disabled':''}>Clear form</button></div><p class="small">Your form and replies stay in this page session; they are not saved to the progress database.</p></section><section class="panel"><h2>Guidance</h2><div id="mentor-response" aria-live="polite">${mentorOutput()}</div><hr><h3>Optional local AI model</h3><p>Only enable a locally installed, offline Ollama model. CodeQuest does not download models or use paid APIs. Configure Ollama to disable cloud features and do not paste credentials. This integration is optional.</p><button data-mentor="detect" ${mentorBusy?'disabled':''}>Detect local models</button><p id="mentor-model-status" class="small" role="status">${esc(mentorStatus?.message||'Not checked. Knowledge mode is ready.')}</p><label for="mentor-model">Model</label><select id="mentor-model" class="field"><option value="">Offline knowledge only</option>${(mentorStatus?.models||[]).map(m=>`<option value="${esc(m)}" ${mentorDraft.model===m?'selected':''}>${esc(m)}</option>`).join('')}</select><label class="mentor-consent"><input type="checkbox" id="mentor-consent" ${mentorDraft.consent?'checked':''}> Allow this question, selected code and error text to be sent to the local Ollama daemon.</label><p class="small">Model answers may be incorrect. No automatic execution or tools are available. Keep knowledge mode selected for low memory usage.</p></section></div>`}
function mentorOutput(){if(mentorBusy)return '<p role="status">Preparing guidance…</p>';if(!mentorResult)return '<div class="empty">Choose a mode and ask a question. Your explanation will appear here.</div>';if(mentorResult.error)return `<p class="feedback bad">${esc(mentorResult.error)}</p>`;return `<p class="small">${esc(mentorResult.notice)}</p>${mentorResult.sections.map(x=>`<div class="callout"><h3>${esc(x.title)}</h3><p class="mentor-text">${esc(x.text)}</p></div>`).join('')}${mentorResult.model_warning?`<p class="feedback bad">${esc(mentorResult.model_warning)}</p>`:''}${mentorResult.model_answer?`<div class="callout"><h3>Local model answer (unverified)</h3><p class="mentor-text">${esc(mentorResult.model_answer)}</p></div>`:''}<h3>Suggested practice</h3><div class="stack">${mentorResult.links.map(l=>`<a class="lesson-row" href="#code/${esc(l.id)}"><div><strong>${esc(l.title)}</strong><div class="small">${esc(l.reason)}</div></div><span>→</span></a>`).join('')}</div>`}
function captureMentor(){for(const k of ['mode','language','lesson','question','code','error','model']){const el=document.querySelector('#mentor-'+k);if(el)mentorDraft[k]=el.value}const check=document.querySelector('#mentor-consent');if(check)mentorDraft.consent=check.checked;}
main.addEventListener('input',e=>{if(e.target.id.startsWith('mentor-'))captureMentor()});main.addEventListener('change',e=>{if(e.target.id.startsWith('mentor-'))captureMentor()});
main.addEventListener('click',async e=>{const b=e.target.closest('[data-mentor]');if(!b||mentorBusy)return;let act=b.dataset.mentor;
 if(act==='lab'||act==='workshop'){const id=location.hash.split('/')[1];const isLab=act==='lab';const p=isLab?null:activeWorkshop();const selected=p?.selected||'';const lang=({py:'python',c:'c',h:'c',cpp:'cpp',hpp:'cpp',js:'javascript',java:'java',sql:'sql',html:'html',css:'css',ts:'typescript',go:'go',rb:'ruby',php:'php',rs:'rust',cs:'csharp',kt:'kotlin',R:'r',sh:'bash',lua:'lua',dart:'dart'})[selected.split('.').pop()]||'general';Object.assign(mentorDraft,{mode:'debug',language:isLab?coding[id].language:lang,lesson:isLab?id:'',question:'',code:document.querySelector(isLab?'#source-code':'#ws-source')?.value||'',error:document.querySelector(isLab?'#run-output':'#ws-output')?.textContent.slice(0,8000)||'',model:'',consent:false});mentorResult=null;location.hash='mentor';return;}
 captureMentor();if(act==='clear'){Object.assign(mentorDraft,{mode:'explain',language:'general',lesson:'',question:'',code:'',error:'',model:'',consent:false});mentorResult=null;render();return;}
 if(act==='ask'&&mentorDraft.model&&!mentorDraft.consent){mentorResult={error:'Check consent before sending text to the local model, or select Offline knowledge only.'};render();return;}
 mentorBusy=true;b.disabled=true;const output=document.querySelector('#mentor-response');if(act==='ask')output.innerHTML=mentorOutput();try{if(act==='detect'){mentorStatus=await request('/api/mentor/status');if(!mentorStatus.models.includes(mentorDraft.model))mentorDraft.model='';}else if(act==='ask'){mentorResult=await request('/api/mentor/ask',{...mentorDraft});mentorDraft.consent=false;}}catch(err){mentorResult={error:err.message};}finally{mentorBusy=false;if(location.hash==='#mentor')render();}
});

// Part 9: server-backed adventure, no extra XP or artificial lesson locks.
let adventureData=null, adventureLoading=false, adventureError='', adventureBusy=false;
const REGION_NAMES={bash:'Shell Outpost',lua:'Lua Lagoon',dart:'Dart Dunes',dbms:'Relational Citadel',os:'Scheduler Station','software-engineering':'Design Guild',python:'Python Forest',c:'C Caverns',cpp:'C++ Kingdom',dsa:'Algorithm Arena',java:'Java Mountains',javascript:'JavaScript City',sql:'SQL Dungeon',html:'Markup Harbor',css:'Style Gardens','data-science':'Data Observatory','machine-learning':'Model Galaxy','deep-learning':'Neural Nexus','applied-ai':'AI Archive','backend-web':'API Harbor',typescript:'TypeScript Tower',go:'Go Highlands',php:'PHP Market',ruby:'Ruby Valley',rust:'Rust Forge',csharp:'C# Citadel',kotlin:'Kotlin Peaks',r:'R Observatory'};
const SKIN_COLORS={sage:['#96C0B7','#2b5a52'],gold:['#D4DFC7','#2b5a52'],violet:['#7fa89e','#1d3a35'],ice:['#FEF6C9','#3f7a70']};
function avatar(skin){const [a,b]=SKIN_COLORS[skin]||SKIN_COLORS.sage;return `<svg class="quest-avatar" viewBox="0 0 100 100" role="img" aria-label="Pixel avatar" shape-rendering="crispEdges"><path fill="${b}" d="M15 85V65h15V48h40v17h15v20z"/><path fill="${a}" d="M25 25h50v35H25zM35 15h30v10H35zM20 68h60v10H20z"/><path fill="#FEF6C9" d="M32 35h36v23H32z"/><path fill="#1d3a35" d="M37 40h6v7h-6zM57 40h6v7h-6zM45 51h10v3H45z"/><path fill="${a}" d="M42 66h16v12H42z"/></svg>`}
function adventurePage(){let d=adventureData;return `<div class="eyebrow">YOUR PROGRAMMING ADVENTURE</div><h1>Quest hall</h1>${adventureError?`<p class="feedback bad" role="alert">${esc(adventureError)}</p><button data-adventure="refresh">Retry</button>`:''}${!d?'<div aria-busy="true"><div class="skeleton skel-hero"></div><div class="stat-grid"><div class="skeleton skel-stat"></div><div class="skeleton skel-stat"></div><div class="skeleton skel-stat"></div></div></div>':`<section class="hero adventure-hero"><div><div class="eyebrow">LEVEL ${d.level} / ${d.xp} XP</div><h2>Build your legend.</h2><p>Explore every region at your own pace. Rewards never lock lessons. First-time theory and coding completions each earn 25 XP.</p><div class="actions"><a class="button-link primary" href="#learn">Explore courses →</a><button data-adventure="refresh">Refresh activity</button></div></div>${avatar(d.profile.skin)}</section><div class="stat-grid"><div class="panel"><span class="small">CURRENT STREAK</span><strong>${d.streak} ${d.streak===1?'day':'days'}</strong></div><div class="panel"><span class="small">BEST STREAK</span><strong>${d.best_streak} ${d.best_streak===1?'day':'days'}</strong></div><div class="panel"><span class="small">LEVEL PROGRESS</span><strong>${d.xp%100}/100 XP</strong>${meter(d.xp%100,100)}</div></div><div class="section-head"><h2>Daily & weekly quests</h2><span class="small">${esc(d.day)} · local server date</span></div><div class="cards quest-cards">${[["Today's learning goal",d.daily,d.profile.goal],["Code a new solution",d.daily_coding,1],["Weekly explorer",d.weekly,d.weekly_goal]].map(([title,n,total])=>`<div class="card"><h3>${title}</h3><strong>${n}/${total}</strong>${meter(Math.min(n,total),total)}<p class="${n>=total?'done':'small'}">${n>=total?'✓ Quest complete':'In progress'}</p><a class="button-link" href="${title==='Code a new solution'?'#lab':'#learn'}">Continue →</a></div>`).join('')}</div><div class="panel quest-goal"><label for="quest-goal">Daily goal (new completions)</label><select id="quest-goal" class="field">${Array.from({length:10},(_,i)=>`<option ${d.profile.goal===i+1?'selected':''}>${i+1}</option>`).join('')}</select><button data-adventure="goal" ${adventureBusy?'disabled':''}>Save goal</button><p class="small">Weekly quests reset on Monday. Activity before v0.9 is not dated retroactively; repeats do not count.</p></div><div class="section-head"><h2>Last 14 days</h2></div><div class="panel quest-calendar">${d.calendar.map(x=>`<div class="quest-day ${x.count?'active':''}" title="${esc(x.day)}: ${x.count} completions"><small>${esc(x.day.slice(5))}</small><strong>${x.count}</strong></div>`).join('')}</div><div class="section-head"><h2>Adventure map</h2><span class="small">All regions open</span></div><div class="quest-map">${d.regions.map((r,i)=>`<article class="card quest-region"><div class="course-icon">${String(i+1).padStart(2,'0')}</div><h3>${esc(REGION_NAMES[r.id]||r.title)}</h3><p>${esc(r.title)} · ${r.mastered?'✓ Current lessons mastered':'Explore at your pace'}</p><div class="small">Theory ${r.theory}/${r.total}</div>${meter(r.theory,r.total)}<div class="small">Coding ${r.coding}/${r.total}</div>${meter(r.coding,r.total)}<details class="quest-chapters"><summary>Chapter mastery (${r.chapters.filter(c=>c.mastered).length}/${r.chapters.length})</summary>${r.chapters.map(c=>`<p class="small">${c.mastered?'✓':'◇'} ${esc(c.title)} · ${c.theory+c.coding}/${c.total*2}</p>`).join('')}</details><a class="button-link" href="#course/${esc(r.id)}">Enter region →</a></article>`).join('')}</div><div class="section-head"><h2>Boss battles</h2></div><p class="small">Existing checkpoint challenges, judged by their real test cases. No extra XP or duplicate credit.</p><div class="cards quest-cards">${d.bosses.map(b=>`<article class="card"><span class="eyebrow">${b.defeated?'✓ DEFEATED':'BOSS CHALLENGE'}</span><h3>${esc(b.title)}</h3><p>${esc(coding[b.id]?.title||b.id)}</p><a class="button-link" href="#code/${esc(b.id)}">${b.defeated?'Revisit':'Challenge'} →</a></article>`).join('')}</div><div class="section-head"><h2>Achievements</h2></div><div class="cards quest-cards">${d.badges.map(b=>`<article class="card"><span class="${b.earned?'done':'small'}">${b.earned?'◆ Earned':'◇ Not yet earned'}</span><h3>${esc(b.title)}</h3><p>${esc(b.description)}</p>${meter(b.progress,b.goal)}<div class="small">${b.progress}/${b.goal}</div></article>`).join('')}</div><div class="section-head"><h2>Avatar wardrobe</h2></div><div class="cards quest-cards">${d.skins.map(s=>`<article class="card skin-card">${avatar(s.id)}<h3>${esc(s.title)}</h3><p>${s.unlocked?'Unlocked':s.required+' XP required'}</p><button data-adventure="skin" data-skin="${esc(s.id)}" ${!s.unlocked||s.id===d.profile.skin||adventureBusy?'disabled':''}>${s.id===d.profile.skin?'Equipped':s.unlocked?'Equip':'Locked'}</button></article>`).join('')}</div>`}`}
async function loadAdventure(){if(adventureLoading)return;adventureLoading=true;adventureError='';try{adventureData=await request('/api/adventure')}catch(e){adventureError=e.message}finally{adventureLoading=false;if(location.hash==='#adventure')main.innerHTML=adventurePage()}}
main.addEventListener('click',async e=>{const b=e.target.closest('[data-adventure]');if(!b||adventureBusy)return;const a=b.dataset.adventure;if(a==='refresh'){await loadAdventure();return}adventureBusy=true;b.disabled=true;try{adventureData=await request('/api/adventure/action',{action:a,value:a==='goal'?Number(document.querySelector('#quest-goal').value):b.dataset.skin});adventureError='';toast(a==='goal'?'Daily goal saved':'Avatar equipped')}catch(e){adventureError=e.message;toast(e.message)}finally{adventureBusy=false;if(location.hash==='#adventure')main.innerHTML=adventurePage()}});

function osTrace(jobs,policy,quantum,capacity,memory){
  const used=jobs.map(()=>0), ready=[], frames=[], steps=[];
  let active=-1, slice=0, faults=0;
  const stats=jobs.map(([arrival,s])=>({arrival,burst:s.length,start:null,end:null}));
  for(let t=0;stats.some(s=>s.end===null);t++){
    stats.forEach((s,i)=>{if(s.arrival===t)ready.push(i)});
    if(active>=0 && policy==='RR' && slice===quantum){
      ready.push(active); active=-1;
    }
    if(active<0 && ready.length){
      if(policy==='SJF')ready.sort((a,b)=>stats[a].burst-stats[b].burst||stats[a].arrival-stats[b].arrival||a-b);
      active=ready.shift(); slice=0;
    }
    let page='',hit=null;
    const owner=active;
    if(active>=0){
      const s=stats[active];
      if(s.start===null)s.start=t;
      page=jobs[active][1][used[active]++];
      const at=frames.indexOf(page);
      hit=at>=0;
      if(!hit){
        faults++;
        if(frames.length===capacity)frames.shift();
        frames.push(page);
      }else if(memory==='LRU'){
        frames.splice(at,1);frames.push(page);
      }
      slice++;
      if(used[active]===s.burst){s.end=t+1;active=-1}
    }
    steps.push({owner,page,hit,frames:frames.join(''),faults});
  }
  return {steps,stats,faults};
}
function osLabMarkup(){
  return `<section class="oslab" aria-label="Scheduling simulator">
  <div class="oshead"><b>CPU &amp; memory</b><span>01 CPU · shared pages</span></div>
  <p>Each job is <strong>arrival:pages</strong>. Each character costs one tick. Job names follow input order. Page faults add no delay.</p>
  <form id="osform">
  <label>Jobs A–F<input id="osjobs" maxlength="180" value="0:ABAC 1:BC 4:AD" spellcheck="false"></label>
  <div class="osgrid">
  <label>CPU policy<select id="oscpu"><option value="RR">Round robin</option><option>FCFS</option><option>SJF</option></select></label>
  <label>Quantum<input type="number" id="osq" min="1" max="24" required value="2"></label>
  <label>Memory<select id="osmem"><option>LRU</option><option>FIFO</option></select></label>
  <label>Frames<input type="number" id="osk" min="1" max="8" required value="3"></label>
  </div><div class="osactions"><button type="submit">Run trace</button><button type="button" id="osdemo">Quantum example</button><button type="button" id="osanomaly">FIFO anomaly</button></div></form>
  <div id="osoutput" aria-live="polite"></div></section>`;
}
function osMount(root){
  const get=id=>root.querySelector('#os'+id), form=get('form'), output=get('output');
  const name=i=>i<0?'–':'ABCDEF'[i];
  function run(){
    const tokens=get('jobs').value.trim().split(/\s+/);
    if(tokens.length>6 || tokens.some(t=>!/^([0-9]|[12][0-9]|30):[A-Za-z0-9]{1,24}$/.test(t))){
      output.textContent='Use 1–6 jobs, arrival 0–30 and 1–24 letters or digits per job. Try 0:AB 2:C.';return;
    }
    const jobs=tokens.map(t=>{const [a,s]=t.split(':');return [+a,s]});
    const q=+get('q').value,k=+get('k').value,cpu=get('cpu').value,mem=get('mem').value;
    if(!Number.isInteger(q)||q<1||q>24||!Number.isInteger(k)||k<1||k>8){output.textContent='Quantum must be 1–24 and frame count 1–8.';return}
    const {steps,stats,faults}=osTrace(jobs,cpu,q,k,mem);
    const total=stats.reduce((n,s)=>n+s.burst,0);
    const compare=osTrace(jobs,cpu,q,k,mem==='FIFO'?'LRU':'FIFO');
    const mean=stats.reduce((n,s)=>n+s.end-s.arrival-s.burst,0)/stats.length;
    output.innerHTML=`<div class="osmetrics"><div>Mean wait<b>${mean.toFixed(2)}</b></div><div>${mem} faults<b>${faults} / ${total}</b></div><div>${mem==='FIFO'?'LRU':'FIFO'} faults<b>${compare.faults} / ${total}</b></div></div>
    <p>CPU timeline · select a tick to inspect it. A dash means idle.</p>
    <div class="osstrip">${steps.map((s,i)=>`<button type="button" class="osjob${s.owner}" aria-label="Tick ${i}, ${s.owner<0?'idle':name(s.owner)}"><small>${i}</small>${name(s.owner)}</button>`).join('')}</div>
    <div class="osactions"><button id="osprev">← Back</button><button id="osnext">Next →</button></div>
    <div id="osdetail"></div>
    <div class="ostable"><table><caption>Job totals · ticks</caption><thead><tr><th>Job</th><th>Start</th><th>Finish</th><th>Wait</th><th>Response</th><th>Turnaround</th></tr></thead><tbody>${stats.map((s,i)=>`<tr><th>${name(i)}</th><td>${s.start}</td><td>${s.end}</td><td>${s.end-s.arrival-s.burst}</td><td>${s.start-s.arrival}</td><td>${s.end-s.arrival}</td></tr>`).join('')}</tbody></table></div>
    <p>Workshop input</p><code>${cpu} ${q} ${k} ${mem} ${tokens.join(' ')}</code>`;
    const ticks=[...output.querySelectorAll('.osstrip button')];
    let current=0;
    function show(i){
      current=i;
      const s=steps[i];
      ticks.forEach((b,j)=>b.setAttribute('aria-pressed',i===j?'true':'false'));
      get('prev').disabled=i===0;get('next').disabled=i===steps.length-1;
      get('detail').innerHTML=`<strong>Tick ${i} · ${s.owner<0?'Idle':name(s.owner)+' reads '+s.page+' · '+(s.hit?'Hit':'Fault')}</strong>
      <div class="osframes">${Array.from({length:k},(_,j)=>'<span>'+(s.frames[j]||'–')+'</span>').join('')}</div>
      ${mem==='LRU'?'Least to most recently used':'Oldest to newest load'} · ${s.faults} faults so far`;
    }
    ticks.forEach((b,i)=>b.onclick=()=>show(i));
    get('prev').onclick=()=>show(current-1);get('next').onclick=()=>show(current+1);
    show(0);
  }
  form.onsubmit=e=>{e.preventDefault();run()};
  get('cpu').onchange=()=>{get('q').disabled=get('cpu').value!=='RR';if(get('q').disabled)get('q').value=1;run()};
  for(const id of ['jobs','q','k','mem'])get(id).onchange=run;
  function preset(jobs,k,mem){
    get('jobs').value=jobs;get('cpu').value='RR';get('q').disabled=false;get('q').value=1;get('k').value=k;get('mem').value=mem;run();
  }
  get('demo').onclick=()=>preset('0:AAA 0:BBB',1,'LRU');
  get('anomaly').onclick=()=>preset('0:123412512345',3,'FIFO');
  run();
}

function seatLab(){
 return `<section class="panel seatlab"><div class="eyebrow">BOOKING SIMULATOR · 1 SEAT</div>
 <h2>Can both buyers get a ticket?</h2><p>Both buyers read the same stock. Step through the writes and compare the receipts.</p>
 <div class="seatcols"><section><h3>Unchecked writes</h3><div id="seplain"></div></section><section><h3>Version check</h3><div id="seguard"></div></section></div>
 <p id="senote" aria-live="polite"></p><div class="actions"><button id="seprev">Back</button><button class="primary" id="senext">Next event</button><button id="sereset">Reset</button><a href="#workshop" class="button-link">My Workshop →</a></div></section>`
}
function seatMount(root){
 let step=0
 const get=id=>root.querySelector('#se'+id)
 const notes=['Predict the outcome before either buyer reads.','A reads 1 free seat at version 0.','B also reads 1 at version 0. Neither buyer has paid.','A confirms. The store changes to version 1 with zero seats free.','B writes using the old snapshot. The guarded store rejects version 0 and asks B to reload.','B sees zero on reload. In the unchecked store, two confirmations exist even though the inventory counter never went below zero.']
 function draw(){
  for(const guarded of [false,true]){
   const sold=Number(step>=3)+Number(!guarded&&step>=4)
   const a=['Waiting','Read 1','Read 1','Confirmed','Confirmed','Confirmed'][step]
   const b=step<2?'Waiting':step<4?'Read 1':!guarded?'Confirmed':step===4?'Retry':'Sold out'
   get(guarded?'guard':'plain').innerHTML=`<p>A · ${a}<br>B · ${b}</p><strong>${step<3?1:0} free · ${sold} confirmed</strong><p style="color:${sold>1?'#1d3a35':'#2b5a52'};font-weight:${sold>1?'700':'400'}">${sold>1?'Oversold by 1':'Inventory balanced'}</p>`
  }
  get('note').textContent=step+' / 5 · '+notes[step]
  get('prev').disabled=!step
  get('next').disabled=step===5
 }
 get('next').onclick=()=>{step=Math.min(5,step+1);draw()}
 get('prev').onclick=()=>{step=Math.max(0,step-1);draw()}
 get('reset').onclick=()=>{step=0;draw()}
 draw()
}

function ledgerLab(){
 return '<section class="panel"><div class="eyebrow">ORDER LEDGER · STEP THROUGH A FILE</div><h2>Which rows count as sales?</h2><label for="ledgerRows">One order per line · Letter and two digits, then a colon and up to five digits in paise</label><textarea id="ledgerRows" class="field" rows="5" maxlength="2000" style="display:block;width:100%;font-family:monospace">A01:008\nA01:8\nA01:9\nbad\nB02:15</textarea><p id="ledgerNote" aria-live="polite"></p><div class="actions"><button id="ledgerBack">Back</button><button id="ledgerNext" class="primary">Read row</button><button id="ledgerAll">Run all</button><button id="ledgerReset">Reset</button></div><h3 id="ledgerTotal"></h3><p id="ledgerStats"></p><pre id="ledgerOutput" class="codeblock"></pre><a class="button-link" href="#workshop">Open My Workshop →</a></section>'
}
function ledgerMount(root){
 const el=k=>root.querySelector('#ledger'+k)
 let n=0
 function draw(){
  const raw=el('Rows').value
  const rows=raw?raw.replace(/\n$/,'').split('\n'):[]
  n=Math.min(rows.length,Math.max(0,n))
  let seen=new Map(),total=0,dup=0,conflict=0,bad=0,reason='Read the first row to start.'
  for(const row of rows.slice(0,n)){
   let m=/^([A-Z][0-9]{2}):([0-9]{1,5})$/.exec(row)
   if(!m){bad++;reason='Invalid format. This row adds nothing to the total.';continue}
   const id=m[1], value=Number(m[2])
   if(!seen.has(id)){seen.set(id,value);total+=value;reason=id+' accepted. Add '+value+' paise.'}
   else if(seen.get(id)===value){dup++;reason=id+' is a duplicate. Its amount already counted.'}
   else{conflict++;reason=id+' conflicts. Keep the first '+seen.get(id)+' paise.'}
  }
  el('Note').textContent='Row '+n+' / '+rows.length+' · '+reason
  el('Total').textContent=seen.size+' accepted · ₹'+(total/100).toFixed(2)
  el('Stats').textContent=dup+' duplicates · '+conflict+' conflicts · '+bad+' invalid'
  el('Output').textContent=[seen.size,total,dup,conflict,bad].join(' ')
  el('Back').disabled=n===0
  el('Next').disabled=el('All').disabled=n===rows.length
 }
 el('Rows').oninput=el('Reset').onclick=()=>{n=0;draw()}
 el('Back').onclick=()=>{n--;draw()}
 el('Next').onclick=()=>{n++;draw()}
 el('All').onclick=()=>{n=Infinity;draw()}
 draw()
}

function goLab(root){
 const el=id=>root.querySelector('#go'+id),batch=el('Batch');
 let rows,seen,index,counts;
 function draw(){
  el('Totals').textContent=rows.length?index+' of '+rows.length+' · Units '+counts[0]+' · Retries '+counts[1]+' · Conflicts '+counts[2]+' · Invalid '+counts[3]:'Enter one token without spaces.';
  el('Step').disabled=el('All').disabled=index>=rows.length;
 }
 function reset(){
  rows=/^\S+$/.test(batch.value)?batch.value.split(','):[];
  seen=new Map();index=0;counts=[0,0,0,0];el('Log').replaceChildren();draw();
 }
 function step(){
  if(index>=rows.length)return;
  const row=rows[index++],m=/^([^=]+)=([+-]?\d+)$/.exec(row),n=m&&Number(m[2]);
  let label='invalid';
  if(!m||n<1||n>99)counts[3]++;
  else if(!seen.has(m[1])){seen.set(m[1],n);counts[0]+=n;label='accepted'}
  else if(seen.get(m[1])===n){counts[1]++;label='retry'}
  else{counts[2]++;label='conflict, kept '+seen.get(m[1])}
  const li=document.createElement('li');li.textContent=(row||'(empty)')+' → '+label;el('Log').append(li);draw();
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(index<rows.length)step()};el('Reset').onclick=reset;reset();
}

function rustLab(root){
 const el=k=>root.querySelector('#rs'+k),batch=el('Batch');
 let rows,i,stock,accepted,rejected,invalid;
 function draw(){
  el('Totals').textContent=rows.length?'Stock '+stock+' / 100 · Accepted '+accepted+' · Rejected '+rejected+' · Invalid '+invalid:'Enter one batch without spaces.';
  el('Meter').value=stock;
  el('Step').disabled=el('All').disabled=i===rows.length;
 }
 function reset(){
  rows=/^\S+$/.test(batch.value.trim())?batch.value.trim().split(','):[];
  i=accepted=rejected=invalid=0;stock=50;el('Log').replaceChildren();draw();
 }
 function step(){
  if(i>=rows.length)return;
  const row=rows[i++],m=/^(IN|OUT):([0-9]+)$/.exec(row),q=m&&Number(m[2]),before=stock;
  let label='invalid quantity or command';
  if(!m||q<1||q>99)invalid++;
  else{
   const next=stock+(m[1]==='IN'?q:-q);
   if(next<0||next>100){rejected++;label=next<0?'insufficient stock':'over capacity'}
   else{accepted++;stock=next;label='accepted'}
  }
  const li=document.createElement('li');li.textContent=(row||'(empty)')+' · '+before+' → '+stock+' · '+label;el('Log').append(li);draw();
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<rows.length)step()};el('Reset').onclick=reset;reset();
}

function csharpLab(root){
 const el=k=>root.querySelector('#cs'+k),batch=el('Batch');
 let rows,i,spaces,accepted,rejected,invalid;
 function draw(){
  el('Totals').textContent='Occupied '+spaces.filter(Boolean).length+' / 3 · Accepted '+accepted+' · Rejected '+rejected+' · Invalid '+invalid;
  el('Spaces').replaceChildren(...spaces.map((v,j)=>{
    const slot=document.createElement('div');
    slot.style.cssText='padding:14px 2px;text-align:center;border:2px dashed #2b5a52;border-radius:10px;';
    if(v)slot.style.background='#96C0B7';
    slot.textContent=(j+1)+' · '+(v||'Free');return slot;
  }));
  el('Step').disabled=el('All').disabled=i===rows.length;
 }
 function reset(){
  rows=batch.value.split(',');spaces=['','',''];
  i=accepted=rejected=invalid=0;el('Log').replaceChildren();draw();
 }
 function step(){
  if(i>=rows.length)return;
  const row=rows[i++],id=row[1],pos=spaces.indexOf(id),free=spaces.indexOf('');
  let label='invalid command';
  if(!/^[+-][A-Z]$/.test(row))invalid++;
  else if(row[0]==='+'){
    if(pos>=0||free<0){rejected++;label=pos>=0?'already parked':'garage full'}
    else{spaces[free]=id;accepted++;label='parked in space '+(free+1)}
  }else if(pos<0){rejected++;label='car absent'}
  else{spaces[pos]='';accepted++;label='left space '+(pos+1)}
  const li=document.createElement('li');li.textContent=(row||'(empty)')+' · '+label;el('Log').append(li);draw();
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<rows.length)step()};el('Reset').onclick=reset;reset();
}

function kotlinLab(root){
 const el=k=>root.querySelector('#kt'+k),batch=el('Batch');
 let rows,i,start,total,trips,rejected,invalid;
 function draw(){
  el('Totals').textContent='Fare '+total+' · Trips '+trips+' · Rejected '+rejected+' · Invalid '+invalid+' · '+(start?'Open at '+start:'Idle');
  el('Zones').replaceChildren(...[1,2,3,4,5].map(zone=>{
    const slot=document.createElement('div');
    slot.style.cssText='padding:12px 0;text-align:center;border:2px solid #7fa89e;border-radius:10px;';
    if(start===zone)slot.style.cssText+='background:#2b5a52;color:#FEF6C9;font-weight:bold;';
    slot.textContent='Z'+zone;return slot;
  }));
  el('Step').disabled=el('All').disabled=i===rows.length;
 }
 function reset(){
  rows=batch.value.split(',');start=null;
  i=total=trips=rejected=invalid=0;el('Log').replaceChildren();draw();
 }
 function step(){
  if(i>=rows.length)return;
  const row=rows[i++],zone=Number(row[1]);
  let label='invalid command';
  if(!/^[IO][1-5]$/.test(row))invalid++;
  else if(row[0]==='I'){
    if(start!==null){rejected++;label='already travelling from '+start}
    else{start=zone;label='entered zone '+zone}
  }else if(start===null){rejected++;label='no active trip'}
  else{const cost=10+5*Math.abs(start-zone);total+=cost;trips++;label=start+' → '+zone+' · fare '+cost;start=null}
  const li=document.createElement('li');li.textContent=(row||'(empty)')+' · '+label;el('Log').append(li);draw();
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<rows.length)step()};el('Reset').onclick=reset;reset();
}

function phpLab(root){
 const el=k=>root.querySelector('#ph'+k),batch=el('Batch');
 let rows,i,left,total,a,r,bad;
 const prices={T:49900,C:29900};
 function draw(){
  el('Totals').textContent='Paise '+total+' · Accepted '+a+' · Rejected '+r+' · Invalid '+bad;
  el('Stock').replaceChildren(...['T','C'].map(id=>{
    const box=document.createElement('div');
    box.style.cssText='padding:12px 4px;text-align:center;border:1px solid #7fa89e;border-radius:10px;';
    box.textContent=(id==='T'?'Tees':'Caps')+' left · '+left[id];return box;
  }));
  el('Step').disabled=el('All').disabled=i===rows.length;
 }
 function reset(){
  rows=batch.value.trim().split(',');left={T:2,C:1};
  i=total=a=r=bad=0;el('Log').replaceChildren();draw();
 }
 function step(){
  if(i>=rows.length)return;
  const row=rows[i++],id=row[0],qty=Number(row[2]);
  let label='invalid row';
  if(!/^[TC]:[1-9]$/.test(row))bad++;
  else if(qty>left[id]){r++;label='rejected · '+left[id]+' remaining'}
  else{left[id]-=qty;a++;total+=prices[id]*qty;label='accepted · ₹'+(prices[id]*qty/100).toFixed(2)}
  const li=document.createElement('li');li.textContent=(row||'(empty)')+' · '+label;el('Log').append(li);draw();
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<rows.length)step()};el('Reset').onclick=reset;reset();
}

function rubyLab(root){
 const el=k=>root.querySelector('#rb'+k),batch=el('Batch');
 let rows,i,active,waiting,promoted,rejected,invalid;
 function draw(){
  el('Totals').textContent='Processed '+i+' / '+rows.length+' · Promoted '+promoted+' · Rejected '+rejected+' · Invalid '+invalid;
  el('Lists').replaceChildren(...[active,waiting].map((list,j)=>{
    const box=document.createElement('div');
    box.style.cssText='padding:12px 4px;text-align:center;border:1px solid #7fa89e;border-radius:10px;overflow-wrap:anywhere';
    box.textContent=(j?'Waiting':'Borrowing')+' · '+(list.join(' → ')||'Empty');return box;
  }));
  el('Step').disabled=el('All').disabled=i===rows.length;
 }
 function reset(){
  rows=batch.value.split(',');active=[];waiting=[];
  i=promoted=rejected=invalid=0;el('Log').replaceChildren();draw();
 }
 function step(){
  if(i>=rows.length)return;
  const row=rows[i++],id=row[1];
  let label='invalid event';
  if(!/^[+-][A-Z]$/.test(row))invalid++;
  else if(row[0]==='+'){
   if(active.includes(id)||waiting.includes(id)){rejected++;label='duplicate request'}
   else if(active.length<2){active.push(id);label='borrowed a copy'}
   else{waiting.push(id);label='joined the queue'}
  }else if(!active.includes(id)){rejected++;label='no copy to return'}
  else{
   active.splice(active.indexOf(id),1);label='returned a copy';
   if(waiting.length){const next=waiting.shift();active.push(next);promoted++;label+=' · promoted '+next}
  }
  const li=document.createElement('li');li.textContent=(row||'(empty)')+' · '+label;el('Log').append(li);draw();
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<rows.length)step()};el('Reset').onclick=reset;reset();
}

function luaLab(root){
 const el=k=>root.querySelector('#lu'+k), batch=el('Batch');
 let p,e,b,v,i,route;
 function draw(){
  el('Totals').textContent='Processed '+i+' / '+route.length+' · Blocked '+b+' · Invalid '+v;
  el('Lists').style.display='block';
  el('Lists').replaceChildren();
  const line=document.createElement('div');
  line.style.cssText='display:grid;grid-template-columns:repeat(5,1fr);gap:4px;margin:12px 0';
  for(let j=0;j<5;j++){
   const cell=document.createElement('div');
   cell.style.cssText='border-radius:10px;padding:12px 0;text-align:center;border:1px solid #7fa89e;'+(j===p?'background:#2b5a52;color:#FEF6C9;font-weight:bold':'');
   cell.textContent=(j===p?'◆ ':'')+j;line.append(cell);
  }
  const meter=document.createElement('meter');meter.max=6;meter.value=e;meter.setAttribute('aria-label','Battery');
  el('Lists').append(line,meter,' Energy '+e+' / 6 · Report '+[p,e,b,v].join(' '));
  el('Step').disabled=el('All').disabled=i===route.length;
 }
 function reset(){p=2;e=6;b=v=i=0;route=Array.from(batch.value);el('Log').replaceChildren();draw()}
 function step(){
  if(i>=route.length)return;
  const k=route[i++];let label;
  if(k==='C'){e=Math.min(6,e+2);label='charge'}
  else if(k==='L'||k==='R'){
   const q=p+(k==='L'?-1:1);
   if(e===0||q<0||q>4){b++;label=e===0?'empty battery':'track edge'}
   else{p=q;e--;label='move'}
  }else{v++;label='invalid'}
  const li=document.createElement('li');li.textContent=k+' · '+label+' · square '+p+' · energy '+e;el('Log').append(li);draw()
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<route.length)step()};el('Reset').onclick=reset;reset();
}

function dartLab(root){
 const el=k=>root.querySelector('#dt'+k), batch=el('Batch');
 let sales,credit,refunds,rejected,invalid,i,commands;
 function draw(){
  el('Totals').textContent='Processed '+i+' / '+commands.length+' · Rejected '+rejected+' · Invalid '+invalid;
  const board=el('Lists');board.replaceChildren();
  for(const [name,value] of [['Tickets left',3-sales],['Credit',credit+' / 10'],['Sold',sales],['Refunded',refunds]]){
   const cell=document.createElement('div');
   cell.style.cssText='border-radius:10px;padding:10px 4px;text-align:center;border:1px solid #7fa89e';
   const amount=document.createElement('strong');amount.style.cssText='display:block;font-size:1.4em';amount.textContent=value;
   cell.append(name,amount);board.append(cell);
  }
  const report=document.createElement('code');report.style.gridColumn='1 / -1';report.textContent='Report '+[sales,credit,refunds,rejected,invalid].join(' ');board.append(report);
  el('Step').disabled=el('All').disabled=i===commands.length;
 }
 function reset(){sales=credit=refunds=rejected=invalid=i=0;commands=batch.value.split('');el('Log').replaceChildren();draw()}
 function step(){
  if(i>=commands.length)return;
  const k=commands[i++];let label;
  if(k==='1'||k==='5'){
   if(credit+Number(k)>10){rejected++;label='deposit exceeds limit'}
   else{credit+=Number(k);label='deposit'}
  }else if(k==='T'){
   if(sales>=3||credit<3){rejected++;label=sales===3?'sold out':'insufficient credit'}
   else{sales++;credit-=3;label='ticket issued'}
  }else if(k==='R'){label='refund '+credit;refunds+=credit;credit=0}
  else{invalid++;label='invalid'}
  const li=document.createElement('li');li.textContent=k+' · '+label+' · balance '+credit;el('Log').append(li);draw()
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<commands.length)step()};el('Reset').onclick=reset;reset();
}

function rLab(root){
 const el=k=>root.querySelector('#rs'+k), batch=el('Batch');
 let valid,missing,bad,total,alerts,i,fields;
 function draw(){
  el('Totals').textContent='Processed '+i+' / '+fields.length+' · Missing '+missing+' · Invalid '+bad;
  const board=el('Lists');board.replaceChildren();
  for(const [name,value] of [['Valid',valid],['Alerts',alerts],['Total',total],['Mean',valid?(total/valid).toFixed(1):'—']]){
   const cell=document.createElement('div');
   cell.style.cssText='border-radius:10px;padding:10px 4px;text-align:center;border:1px solid #7fa89e';
   const amount=document.createElement('strong');amount.style.cssText='display:block;font-size:1.4em';amount.textContent=value;
   cell.append(name,amount);board.append(cell);
  }
  const report=document.createElement('code');report.style.gridColumn='1 / -1';report.textContent='Report '+[valid,missing,bad,total,alerts].join(' ');board.append(report);
  el('Step').disabled=el('All').disabled=i===fields.length;
 }
 function reset(){valid=missing=bad=total=alerts=i=0;fields=batch.value.split(',');el('Log').replaceChildren();draw()}
 function step(){
  if(i>=fields.length)return;
  const k=fields[i++];let label;
  if(k==='NA'){missing++;label='missing'}
  else if(/^[0-9]{1,3}$/.test(k)&&Number(k)<=100){
   valid++;total+=Number(k);label='valid';
   if(Number(k)>=80){alerts++;label='alert'}
  }else{bad++;label='invalid'}
  const li=document.createElement('li');li.textContent=(k||'(empty)')+' · '+label+' · running total '+total;el('Log').append(li);draw()
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<fields.length)step()};el('Reset').onclick=reset;reset();
}

function dsLab(root){
 const el=k=>root.querySelector('#ds'+k), batch=el('Batch');
 let seen,returns,refund,gross,dup,bad,i,rows;
 function draw(){
  el('Totals').textContent='Processed '+i+' / '+rows.length+' · Duplicates '+dup+' · Invalid '+bad;
  const board=el('Lists');board.replaceChildren();
  const n=seen.size;
  for(const [name,a,b] of [['Orders returned',returns,n],['Gross refunded',refund,gross]]){
   const cell=document.createElement('div');
   cell.style.cssText='border-radius:10px;padding:10px 4px;text-align:center;border:1px solid #7fa89e';
   const amount=document.createElement('strong');amount.style.cssText='display:block;font-size:1.4em';amount.textContent=b?(100*a/b).toFixed(1)+'%':'N/A';
   const bar=document.createElement('meter');bar.setAttribute('aria-label',name);bar.max=b||1;bar.value=a;bar.style.width='88%';
   cell.append(name,amount,bar,document.createElement('br'),a+' of '+b);board.append(cell);
  }
  const report=document.createElement('code');report.style.cssText='grid-column:1/-1;white-space:normal';report.textContent='Report '+[n,returns,gross,refund,gross-refund,dup,bad].join(' ');board.append(report);
  el('Step').disabled=el('All').disabled=i===rows.length;
 }
 function reset(){seen=new Set();returns=refund=gross=dup=bad=i=0;rows=batch.value.split(',');el('Log').replaceChildren();draw()}
 function step(){
  if(i>=rows.length)return;
  const k=rows[i++],m=/^([A-Z]):([0-9]{1,3}):([KR])$/.exec(k);let label;
  if(!m){bad++;label='invalid'}
  else if(seen.has(m[1])){dup++;label='duplicate'}
  else{seen.add(m[1]);gross+=Number(m[2]);label='kept';
   if(m[3]==='R'){returns++;refund+=Number(m[2]);label='returned'}
  }
  const li=document.createElement('li');li.textContent=(k||'(empty)')+' · '+label+' · net '+(gross-refund);el('Log').append(li);draw()
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<rows.length)step()};el('Reset').onclick=reset;reset();
}

function mlLab(root){
 const el=k=>root.querySelector('#ml'+k), batch=el('Batch');
 let rows,split,i,chosen,costs,counts;
 function draw(){
  el('Totals').textContent=rows?'Processed '+i+' / '+rows.length+' · '+(chosen?'Locked cutoff '+chosen:'Validation'):'INVALID — use score:label rows on both sides of /';
  const board=el('Lists');board.replaceChildren();
  for(const t of [40,70]){
   const cell=document.createElement('div');
   cell.style.cssText='border-radius:10px;padding:12px 4px;text-align:center;border:2px solid '+(chosen===t?'#2b5a52':'#7fa89e');
   const amount=document.createElement('strong');amount.style.cssText='display:block;font-size:1.2em';amount.textContent='Cost '+costs[t];
   cell.append('Cutoff '+t,amount);board.append(cell);
  }
  const report=document.createElement('div');report.style.gridColumn='1/-1';
  const [tp,fp,tn,fn]=counts;
  report.textContent='Test · TP '+tp+' · FP '+fp+' · TN '+tn+' · FN '+fn;
  if(rows&&i===rows.length){
   const out=document.createElement('p');out.textContent='Report '+[chosen,costs[chosen],...counts,fp+3*fn].join(' ');report.append(out);
  }
  board.append(report);
  el('Step').disabled=el('All').disabled=!rows||i===rows.length;
 }
 function reset(){
  const parts=batch.value.split('/');rows=null;chosen=0;costs={40:0,70:0};counts=[0,0,0,0];i=0;
  if(parts.length===2){
   const a=parts[0].split(','),b=parts[1].split(','),both=a.concat(b);
   if(both.every(r=>/^[0-9]+:[01]$/.test(r)&&Number(r.split(':')[0])<=100)){
    rows=both.map(r=>r.split(':').map(Number));split=a.length;
   }
  }
  el('Log').replaceChildren();draw()
 }
 function step(){
  if(!rows||i>=rows.length)return;
  const [s,y]=rows[i++],li=document.createElement('li');
  if(i<=split){
   for(const t of [40,70])costs[t]+=s>=t?(y?0:1):(y?3:0);
   if(i===split)chosen=costs[40]<costs[70]?40:70;
   li.textContent='Validation '+s+':'+y+' · costs '+costs[40]+' and '+costs[70];
  }else{
   const k=s>=chosen?(y?0:1):(y?3:2);counts[k]++;
   li.textContent='Test '+s+':'+y+' · '+['true positive','false positive','true negative','false negative'][k];
  }
  el('Log').append(li);draw()
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(rows&&i<rows.length)step()};el('Reset').onclick=reset;reset();
}

function dlLab(root){
 const el=k=>root.querySelector('#dl'+k), batch=el('Batch');
 let i,steps,report;
 function draw(){
  el('Totals').textContent=steps?'Step '+i+' / 5 · '+(i===5?'Complete':steps[i][0]):'INVALID — enter six integers from −10 to 10';
  const board=el('Lists');board.replaceChildren();
  if(steps){
   for(const [j,name] of ['Hidden','Prediction','Initial loss','New loss'].entries()){
    const box=document.createElement('div');
    box.style.cssText='padding:12px 3px;text-align:center;border-radius:12px;border:1px solid #7fa89e;overflow-wrap:anywhere';
    const value=document.createElement('strong');value.style.cssText='display:block;font-size:1.2em';
    value.textContent=i>=[1,2,2,5][j]?steps.values[j]:'—';
    box.append(name,value);board.append(box);
   }
   if(i===5){
    const out=document.createElement('p');out.style.cssText='grid-column:1/-1;overflow-wrap:anywhere';out.textContent='Report '+report;board.append(out);
   }
  }
  el('Step').disabled=el('All').disabled=!steps||i===5;
 }
 function reset(){
  i=0;steps=null;el('Log').replaceChildren();
  const fields=batch.value.split(',').map(t=>t.trim());
  if(fields.length===6&&fields.every(t=>/^[+-]?[0-9]+$/.test(t)&&Math.abs(Number(t))<=10)){
   const [a,y,w,b,v,c]=fields.map(Number),z=w*a+b,h=Math.max(0,z),p=v*h+c,g=p-y,d=z>0?g*v:0;
   const grads=[d*a,d,g*h,g],next=[w,b,v,c].map((n,k)=>10*n-grads[k]);
   const [W,B,V,C]=next,newH=Math.max(0,W*a+B),q=(V*newH+10*C)/100;
   steps=[['Hidden layer','z = '+z+' · h = '+h+' · gate '+(z>0?'open':'closed')],
    ['Output','p = '+p+' · error = '+g],
    ['Backpropagation','dw, db, dv, dc = '+grads.join(', ')],
    ['Update','w, b, v, c = '+next.map(n=>n/10).join(', ')],
    ['New prediction','h = '+newH/10+' · p = '+q.toFixed(2)]];
   steps.values=[h,p,g*g/2,Number(((q-y)**2/2).toFixed(5))];
   report=[p,...grads,q.toFixed(2)].join(' ');
  }
  draw()
 }
 function step(){
  if(!steps||i>=5)return;
  const li=document.createElement('li');li.textContent=steps[i++].join(' · ');el('Log').append(li);draw()
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(steps&&i<5)step()};el('Reset').onclick=reset;reset();
}

function aiLab(root){
 const el=k=>root.querySelector('#ai'+k), batch=el('Batch');
 const docs=[['A','Size guide','size chart fit','CHECK_SIZE'],['B','Returns','return refund policy','READ_POLICY'],['C','Order tracking','track order delivery','TRACK_ORDER']];
 let i,terms,matches;
 function draw(){
  const board=el('Lists');board.replaceChildren();board.style.gridTemplateColumns='repeat(auto-fit,minmax(min(100%,155px),1fr))';
  const scores=matches.map(a=>a.length),best=Math.max(...scores);
  const winner=best>=2&&scores.indexOf(best)===scores.lastIndexOf(best)?scores.indexOf(best):-1;
  el('Totals').textContent='Step '+i+' / 3 · '+['Ready','Terms extracted','Evidence scored','Decision'][i];
  docs.forEach(([id,title,keywords],j)=>{
   const box=document.createElement('div');
   box.style.cssText='padding:12px;border:2px solid '+(i===3&&winner===j?'#2b5a52':'#7fa89e')+';border-radius:12px';
   const name=document.createElement('strong');name.textContent=id+' · '+title;box.append(name);
   const meter=document.createElement('meter');meter.max=3;meter.value=i>=2?scores[j]:0;meter.style.width='100%';meter.setAttribute('aria-label',title+' evidence');box.append(meter);
   box.append(i>=2?scores[j]+' / 3 · '+(matches[j].join(', ')||'no matches'):keywords);
   board.append(box);
  });
  if(i===3){
   const out=document.createElement('strong');out.style.cssText='grid-column:1/-1;overflow-wrap:anywhere';
   out.textContent=winner<0?'REVIEW':docs[winner][3]+' '+docs[winner][0]+' '+best;board.append(out);
  }
  el('Step').disabled=el('All').disabled=i===3;
 }
 function reset(){
  i=0;terms=new Set(batch.value.toLowerCase().match(/[a-z]+/g)||[]);
  matches=docs.map(d=>d[2].split(' ').filter(w=>terms.has(w)));
  el('Log').replaceChildren();draw();
 }
 function step(){
  if(i>=3)return;
  const scores=matches.map(a=>a.length),max=Math.max(...scores);
  const reason=max<2?'Insufficient evidence.':scores.filter(v=>v===max).length>1?'Multiple articles tied.':'Unique match. No account action taken.';
  const li=document.createElement('li');li.textContent=['Terms · '+([...terms].join(', ')||'none'),'Scores A, B, C · '+scores.join(', '),reason][i++];
  el('Log').append(li);draw();
 }
 batch.oninput=reset;el('Step').onclick=step;el('All').onclick=()=>{while(i<3)step()};el('Reset').onclick=reset;reset();
}

function warnWindows(direct=false){
 const key='cq-windows-trust-v1';
 try{if(localStorage.getItem(key)==='seen')return}catch{}
 if(document.querySelector('#win-trust-banner'))return;
 const header=document.querySelector('.workspace header');
 if(!header)return;
 const banner=document.createElement('div');
 banner.id='win-trust-banner';
 banner.className='callout';
 banner.style.cssText='margin:12px 32px 0;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap';
 const msg=document.createElement('span');
 msg.textContent=direct
  ?'Local Windows execution is active with Job Object resource limits (CPU, memory, timeout, output cap). Job Objects do not isolate files or networking — run only code you trust.'
  :'Windows execution is enabled. Review each desktop approval carefully — programs can access your files and network.';
 const btn=document.createElement('button');
 btn.type='button';btn.textContent='Dismiss';
 btn.addEventListener('click',()=>{banner.remove();try{localStorage.setItem(key,'seen')}catch{}});
 banner.append(msg,btn);
 header.after(banner);
}


// Professional UX layer: inline output diff, accessible <dialog> modals, Command Palette (Ctrl+K),
// keyboard shortcuts sheet, first-run onboarding, Reset Progress, global error recovery, and PWA SW.
function formatDiffCell(text){
 if(text===undefined)return '<span class="diff-missing">(missing line)</span>';
 if(!text)return '<span class="diff-missing">(empty)</span>';
 const m=text.match(/^(.*?)([ \t]+)$/);
 if(m)return esc(m[1])+'<span class="diff-ws" title="Trailing whitespace">'+esc(m[2].replace(/ /g,'·').replace(/\t/g,'→'))+'</span>';
 return esc(text);
}
function renderOutputDiff(actual,expected){
 const norm=s=>String(s??'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
 const got=norm(actual),exp=norm(expected);
 const max=Math.min(Math.max(got.length,exp.length),80);
 let mismatches=0,rows='';
 for(let i=0;i<max;i++){
  const same=got[i]===exp[i];
  if(!same)mismatches++;
  rows+=`<div class="diff-line${same?'':' mismatch'}"><span class="diff-ln">${i+1}</span><span class="diff-cell got">${formatDiffCell(got[i])}</span><span class="diff-cell exp">${formatDiffCell(exp[i])}</span></div>`;
 }
 const trunc=Math.max(got.length,exp.length)>80?`<div class="diff-head">Showing first 80 of ${Math.max(got.length,exp.length)} lines</div>`:'';
 return `<div class="diff-box" role="region" aria-label="Output comparison diff"><div class="diff-head"><span>Line-by-line comparison</span><span>${mismatches?mismatches+' differing line(s)':'Formatting / trailing newline difference'}</span></div><div class="diff-line diff-colhead"><span class="diff-ln">#</span><span class="diff-cell got">Your output</span><span class="diff-cell exp">Expected output</span></div>${rows}${trunc}</div>`;
}

let cqModalCleanup=null;
function getCqModal(){const d=document.querySelector('#cq-modal');return d&&typeof d.showModal==='function'?d:null;}
function closeCqModal(){const d=getCqModal();if(cqModalCleanup){const fn=cqModalCleanup;cqModalCleanup=null;fn();}if(d&&d.open)d.close();}
function openCqModal({title,bodyHtml,footHtml='',cls='',onMount=null,onClose=null}){
 const d=getCqModal();if(!d)return false;
 if(d.open)closeCqModal();
 d.className='cq-dialog'+(cls?' '+cls:'');
 d.innerHTML=`<div class="dlg-head"><h2>${esc(title)}</h2><button type="button" class="icon-btn" data-dlg-close aria-label="Close dialog">${typeof cqIcon==='function'?cqIcon('close'):'×'}</button></div><div class="dlg-body">${bodyHtml}</div>${footHtml?`<div class="dlg-foot">${footHtml}</div>`:''}`;
 cqModalCleanup=onClose;
 d.querySelector('[data-dlg-close]')?.addEventListener('click',closeCqModal);
 d.onclick=ev=>{if(ev.target===d)closeCqModal();};
 d.oncancel=()=>{if(cqModalCleanup){const fn=cqModalCleanup;cqModalCleanup=null;fn();}};
 d.showModal();
 if(onMount)onMount(d);
 return true;
}

function cqConfirm({title='Confirm action',message,confirmLabel='Confirm',cancelLabel='Cancel',danger=false}){
 const d=getCqModal();
 if(!d)return Promise.resolve(typeof confirm==='function'?confirm(message):true);
 return new Promise(resolve=>{
  let settled=false;
  const finish=val=>{if(settled)return;settled=true;closeCqModal();resolve(val);};
  openCqModal({
   title,
   bodyHtml:`<p style="margin:0;color:var(--text)">${esc(message)}</p>`,
   footHtml:`<button type="button" data-dlg-cancel>${esc(cancelLabel)}</button><button type="button" class="${danger?'danger':'primary'}" data-dlg-ok>${esc(confirmLabel)}</button>`,
   onMount:el=>{
    el.querySelector('[data-dlg-cancel]').onclick=()=>finish(false);
    el.querySelector('[data-dlg-ok]').onclick=()=>finish(true);
    el.querySelector(danger?'[data-dlg-cancel]':'[data-dlg-ok]')?.focus();
   },
   onClose:()=>{if(!settled){settled=true;resolve(false);}}
  });
 });
}

function cqConfirmResetAll(){
 openCqModal({
  title:'Reset all progress?',
  bodyHtml:`<p style="color:var(--text)">This clears all theory progress, coding submissions, notes, bookmarks, streaks, flashcards, and Workshop projects. A SQLite backup is created automatically in <code>data/backups/</code> first.</p><label class="small" for="reset-confirm-input">Type <strong>RESET</strong> to confirm</label><input id="reset-confirm-input" class="field" autocomplete="off" spellcheck="false" placeholder="RESET" style="margin-top:6px"><p id="reset-status" class="feedback bad" role="status"></p>`,
  footHtml:`<button type="button" data-dlg-cancel>Cancel</button><button type="button" class="danger" id="reset-go" disabled>Erase &amp; start fresh</button>`,
  onMount:el=>{
   const inp=el.querySelector('#reset-confirm-input'),go=el.querySelector('#reset-go'),st=el.querySelector('#reset-status');
   el.querySelector('[data-dlg-cancel]').onclick=closeCqModal;
   inp.addEventListener('input',()=>{go.disabled=inp.value.trim()!=='RESET';});
   go.onclick=async()=>{
    go.disabled=true;st.textContent='Backing up and resetting…';
    try{
     await request('/api/profile/reset',{confirm:'RESET'});
     try{localStorage.removeItem('cq-web-draft');localStorage.removeItem('cq-onboarded-v1');}catch{}
     location.hash='#home';location.reload();
    }catch(err){st.textContent=err.message;go.disabled=false;}
   };
   inp.focus();
  }
 });
}

function buildPaletteIndex(){
 const pages=[
  ['Dashboard','#home','Page'],['Courses','#learn','Page'],['Coding lab','#lab','Page'],
  ['Projects','#projects','Page'],['My Workshop','#workshop','Page'],['Web Studio','#web','Page'],
  ['Elite Academy','#elite','Page'],['Learning journeys','#journeys','Page'],['Pixel Mentor','#mentor','Page'],
  ['Quest hall','#adventure','Page'],['Practice arena','#practice','Page'],['Algorithm visualizer','#visualizer','Page'],
  ['Revision & quizzes','#revision','Page'],['Bookmarks','#bookmarks','Page'],['Progress','#progress','Page'],
  ['Settings','#settings','Page']
 ];
 const out=pages.map(([title,href,kind])=>({title,sub:'Jump to view',href,kind,key:(title+' page').toLowerCase()}));
 for(const c of courses)out.push({title:c.title,sub:c.lessons.length+' lessons · '+c.description,href:'#course/'+c.id,kind:'Course',key:(c.title+' '+c.id+' '+c.description).toLowerCase()});
 for(const j of JOURNEYS)out.push({title:j.title,sub:j.desc,href:'#journeys/'+j.id,kind:'Journey',key:(j.title+' '+j.desc).toLowerCase()});
 for(const a of ELITE_ARTICLES)out.push({title:a.title,sub:'Field guide & cheat sheet',href:'#article/'+a.id,kind:'Guide',key:(a.title+' '+a.id).toLowerCase()});
 for(const l of flat())out.push({title:l.title,sub:l.course.title+' · '+l.concept,href:'#lesson/'+l.id,kind:'Lesson',key:(l.title+' '+l.course.title+' '+l.concept+' '+l.id).toLowerCase()});
 for(const [v,n] of workshopTemplates)out.push({title:n,sub:'Workshop starter template',href:'#workshop',kind:'Template',key:(n+' '+v+' workshop').toLowerCase()});
 return out;
}

function openCommandPalette(){
 const d=getCqModal();if(!d)return;
 if(d.open)closeCqModal();
 const index=buildPaletteIndex();
 d.className='cq-dialog palette-dialog';
 d.innerHTML=`<div class="cmdk-input-wrap">${typeof cqIcon==='function'?cqIcon('search'):'⌕'}<input id="cmdk-input" type="text" placeholder="Search courses, 1,674 lessons, guides, pages…" aria-label="Search CodeQuest" autocomplete="off"><button type="button" class="icon-btn" data-dlg-close aria-label="Close search">${typeof cqIcon==='function'?cqIcon('close'):'×'}</button></div><div id="cmdk-results" class="cmdk-list" role="listbox"></div><div class="cmdk-foot"><span>↑↓ Navigate</span><span>Enter Open</span><span>Esc Close</span></div>`;
 d.onclick=ev=>{if(ev.target===d)closeCqModal();};
 d.querySelector('[data-dlg-close]').onclick=closeCqModal;
 const input=d.querySelector('#cmdk-input'),list=d.querySelector('#cmdk-results');
 let matches=[],sel=0;
 function paint(){
  const q=input.value.trim().toLowerCase();
  matches=q?index.filter(x=>q.split(/\s+/).every(tok=>x.key.includes(tok))).slice(0,40):index.filter(x=>x.kind==='Page'||x.kind==='Course').slice(0,24);
  sel=Math.min(sel,Math.max(0,matches.length-1));
  list.innerHTML=matches.length?matches.map((x,i)=>`<button type="button" class="cmdk-item" role="option" data-idx="${i}" aria-selected="${i===sel}"><div><strong>${esc(x.title)}</strong><span class="small">${esc(x.sub)}</span></div><span class="cmdk-kind">${esc(x.kind)}</span></button>`).join(''):'<div class="empty" style="margin:8px">No matching results. Try a course name, topic, or lesson title.</div>';
 }
 function pick(i){const item=matches[i];if(!item)return;closeCqModal();location.hash=item.href;}
 input.addEventListener('input',()=>{sel=0;paint();});
 input.addEventListener('keydown',ev=>{
  if(ev.key==='Escape'){ev.preventDefault();closeCqModal();return;}
  if(ev.key==='ArrowDown'){ev.preventDefault();if(matches.length){sel=(sel+1)%matches.length;paint();list.querySelector('[aria-selected=true]')?.scrollIntoView({block:'nearest'});}}
  else if(ev.key==='ArrowUp'){ev.preventDefault();if(matches.length){sel=(sel-1+matches.length)%matches.length;paint();list.querySelector('[aria-selected=true]')?.scrollIntoView({block:'nearest'});}}
  else if(ev.key==='Enter'){ev.preventDefault();pick(sel);}
 });
 list.addEventListener('click',ev=>{const b=ev.target.closest('.cmdk-item');if(b)pick(Number(b.dataset.idx));});
 d.showModal();paint();input.focus();
}

function openShortcutsModal(){
 const rows=[
  ['Open global search / command palette','Ctrl + K'],
  ['Run code in Coding Lab / Workshop','Ctrl + Enter'],
  ['Find inside code editor','Ctrl + F'],
  ['Open this keyboard shortcuts sheet','?'],
  ['Close any open dialog or palette','Esc'],
  ['Toggle Tab-to-indent vs focus mode','Settings']
 ];
 openCqModal({
  title:'Keyboard shortcuts',
  cls:'wide-dialog',
  bodyHtml:`<div class="shortcut-grid">${rows.map(([label,key])=>`<div class="shortcut-row"><span>${esc(label)}</span><kbd>${esc(key)}</kbd></div>`).join('')}</div>`,
  footHtml:`<button type="button" class="primary" data-dlg-close-foot>Done</button>`,
  onMount:el=>{el.querySelector('[data-dlg-close-foot]').onclick=closeCqModal;}
 });
}

function openOnboardingModal(){
 const tracks=[
  ['Start with Python','Best for beginners & AI/data','#course/python'],
  ['Full-stack Web','HTML, CSS, JavaScript & SQL','#journeys/fullstack'],
  ['DSA & Interviews','Algorithms & C++ problem solving','#journeys/competitive'],
  ['All 28 courses','Browse the full offline academy','#learn']
 ];
 openCqModal({
  title:'Welcome to CodeQuest',
  cls:'wide-dialog',
  bodyHtml:`<p style="color:var(--text)">Your private, offline-first programming academy is ready. Everything is unlocked from day one — <strong>28 courses</strong>, <strong>1,674 lessons</strong>, <strong>5,705 real coding tests</strong>, and local SQLite progress.</p><div class="onboard-tracks">${tracks.map(([t,s,h])=>`<a class="onboard-track" href="${h}" data-onboard-go><strong>${esc(t)}</strong><span class="small">${esc(s)}</span></a>`).join('')}</div><p class="small" style="margin:8px 0 0">Tip: Press <kbd>Ctrl + K</kbd> anytime to search every lesson, course, or guide. Press <kbd>?</kbd> for keyboard shortcuts.</p>`,
  footHtml:`<button type="button" class="primary" data-onboard-done>Start exploring</button>`,
  onMount:el=>{
   const done=()=>{try{localStorage.setItem('cq-onboarded-v1','1');}catch{}closeCqModal();};
   el.querySelector('[data-onboard-done]').onclick=done;
   el.querySelectorAll('[data-onboard-go]').forEach(a=>a.addEventListener('click',done));
  },
  onClose:()=>{try{localStorage.setItem('cq-onboarded-v1','1');}catch{}}
 });
}

function maybeShowOnboarding(){
 try{if(localStorage.getItem('cq-onboarded-v1')==='1')return;}catch{return;}
 const hasProgress=solved()>0||Object.values(codingProgress).some(p=>p.solved);
 if(hasProgress){try{localStorage.setItem('cq-onboarded-v1','1');}catch{}return;}
 openOnboardingModal();
}

function showGlobalError(message){
 const el=document.querySelector('#global-error');
 if(!el)return;
 el.hidden=false;
 el.innerHTML=`<div><strong>Unexpected error:</strong> ${esc(message||'Something went wrong.')}</div><div class="actions" style="margin:0"><button type="button" id="err-reload">Reload page</button><button type="button" id="err-dismiss">Dismiss</button></div>`;
 el.querySelector('#err-reload')?.addEventListener('click',()=>location.reload());
 el.querySelector('#err-dismiss')?.addEventListener('click',()=>{el.hidden=true;});
}

function updateTopbar(page,id){
 const titleEl=document.querySelector('#topbar-title'),crumbEl=document.querySelector('#topbar-crumb');
 if(!titleEl||!crumbEl)return;
 const map={home:['Dashboard','Local workspace'],learn:['Courses','28 mastery paths'],lab:['Coding lab','Real local execution'],projects:['Projects','Mini-projects & capstones'],workshop:['My Workshop','Multi-file IDE'],web:['Web Studio','Sandboxed live preview'],elite:['Elite Academy','Guides & simulators'],journeys:['Learning journeys','Career roadmaps'],mentor:['Pixel Mentor','Offline companion'],adventure:['Quest hall','Streaks & achievements'],practice:['Practice','Output-prediction arena'],visualizer:['Algorithm visualizer','Step-by-step traces'],revision:['Revision & quizzes','Active recall'],bookmarks:['Bookmarks','Saved lessons'],progress:['Progress','Local SQLite stats'],settings:['Settings','Preferences & backup']};
 let [t,c]=map[page||'home']||['CodeQuest','Local workspace'];
 if(page==='course'&&id){const co=courses.find(x=>x.id===id);if(co){t=co.title;c='Courses / '+co.lessons.length+' lessons';}}
 else if(page==='lesson'&&id){const l=flat().find(x=>x.id===id);if(l){t=l.title;c=l.course.title+' / Lesson';}}
 else if(page==='code'&&id){const ex=coding[id];if(ex){t=ex.title;c='Coding lab / '+ex.language;}}
 else if(page==='article'&&id){const a=ELITE_ARTICLES.find(x=>x.id===id);if(a){t=a.title;c='Elite Academy / Field guide';}}
 else if(page==='workshop'&&id){const p=workshopCache.get(id);if(p){t=p.name;c='My Workshop / Project';}}
 titleEl.textContent=t;crumbEl.textContent=c;
 if(typeof document!=='undefined'){
  document.title=page&&page!=='home'?t+' — CodeQuest':'CodeQuest — Programming Language Academy';
 }
}
function middleTruncate(name,maxLen=30){
 const s=String(name||'');
 if(s.length<=maxLen)return s;
 const dot=s.lastIndexOf('.');
 const ext=dot>0&&s.length-dot<=10?s.slice(dot):'';
 const keepEnd=Math.max(ext.length+4,8);
 const keepStart=Math.max(6,maxLen-keepEnd-1);
 if(keepStart+keepEnd+1>=s.length)return s;
 return s.slice(0,keepStart)+'…'+s.slice(s.length-keepEnd);
}
function enhanceCodeBlocks(){
 if(typeof main.querySelectorAll!=='function')return;
 main.querySelectorAll('pre.codeblock:not(.console)').forEach(pre=>{
  if(pre.parentElement?.classList?.contains('code-wrap'))return;
  const wrap=document.createElement('div');wrap.className='code-wrap';
  const btn=document.createElement('button');btn.type='button';btn.className='copy-btn';btn.textContent='Copy';btn.setAttribute('aria-label','Copy code');
  btn.addEventListener('click',async()=>{
   const text=pre.textContent||'';
   let copied=false;
   try{if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(text);copied=true;}}catch{}
   if(!copied){
    try{const ta=document.createElement('textarea');ta.value=text;ta.style.cssText='position:fixed;left:-9999px;top:0';document.body.append(ta);ta.select();copied=document.execCommand?.('copy');ta.remove();}catch{}
   }
   if(copied){btn.textContent='Copied';btn.classList.add('copied');setTimeout(()=>{btn.textContent='Copy';btn.classList.remove('copied');},1500);}
   else toast('Copy failed — select text manually');
  });
  pre.before(wrap);wrap.append(pre,btn);
 });
}
if(typeof document.addEventListener==='function'){
 document.addEventListener('click',ev=>{
  if(ev.target.closest?.('#sidebar-collapse-btn')){
   const shell=document.querySelector('.shell');
   const on=!document.documentElement.classList.contains('sidebar-collapsed');
   document.documentElement.classList.toggle('sidebar-collapsed',on);
   document.body.classList.toggle('sidebar-collapsed',on);
   shell?.classList?.toggle('collapsed',on);
   const btn=document.querySelector('#sidebar-collapse-btn');
   if(btn?.setAttribute){btn.setAttribute('aria-expanded',on?'false':'true');btn.setAttribute('title',on?'Expand sidebar':'Collapse sidebar');}
   try{localStorage.setItem('cq-sidebar-collapsed',on?'1':'0');}catch{}
   return;
  }
 });
}
if(typeof window.addEventListener==='function'){
 window.addEventListener('error',ev=>{if(ev?.message)showGlobalError(ev.message);});
 window.addEventListener('unhandledrejection',ev=>{const msg=ev?.reason?.message||String(ev?.reason||'Unhandled error');if(!msg.includes('ResizeObserver'))showGlobalError(msg);});
}
if(typeof document.addEventListener==='function'){
 document.addEventListener('keydown',ev=>{
  const tag=ev.target?.tagName;
  const inEditable=tag==='INPUT'||tag==='TEXTAREA'||tag==='SELECT'||ev.target?.isContentEditable;
  if((ev.ctrlKey||ev.metaKey)&&ev.key.toLowerCase()==='k'){ev.preventDefault();openCommandPalette();}
  else if(ev.key==='?'&&!inEditable&&!ev.ctrlKey&&!ev.metaKey&&!ev.altKey){const d=getCqModal();if(!d||!d.open){ev.preventDefault();openShortcutsModal();}}
 });
 document.addEventListener('click',ev=>{
  if(ev.target.closest('#cmdk-trigger')){openCommandPalette();return;}
  if(ev.target.closest('#shortcuts-trigger')){openShortcutsModal();return;}
  const themeBtn=ev.target.closest('[data-theme-set]');
  if(themeBtn){
   const mode=themeBtn.dataset.themeSet==='light'?'light':'dark';
   applyThemePref(mode);
   document.querySelectorAll('[data-theme-set]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.themeSet===mode)));
   toast(mode==='light'?'Light theme active':'Dark theme active');
   return;
  }
  const ui=ev.target.closest('[data-ui]')?.dataset.ui;
  if(ui==='print')window.print();
  else if(ui==='shortcuts')openShortcutsModal();
  else if(ui==='onboarding')openOnboardingModal();
  else if(ui==='palette')openCommandPalette();
  else if(ui==='reset-all')cqConfirmResetAll();
 });
 document.addEventListener('change',ev=>{
  if(ev.target.id==='opt-tab-indent'){
   try{localStorage.setItem('cq-tab-indent',ev.target.checked?'1':'0');}catch{}
   toast(ev.target.checked?'Tab now inserts 4 spaces in editors':'Tab now moves focus in editors');
  }else if(ev.target.id==='opt-reduce-effects'){
   applyReduceEffects(ev.target.checked);
   toast(ev.target.checked?'Reduce effects enabled (solid surfaces)':'Standard glass effects enabled');
  }
 });
 document.addEventListener('keydown',ev=>{
  if((ev.ctrlKey||ev.metaKey)&&ev.key==='Enter'){
   if(location.hash.startsWith('#code/')){
    const btn=document.querySelector('[data-lab="run"]');
    if(btn&&!btn.disabled){ev.preventDefault();btn.click();}
   }
  }
 });
}
if(typeof navigator!=='undefined'&&navigator.serviceWorker&&typeof location!=='undefined'&&(location.protocol==='https:'||location.hostname==='localhost'||location.hostname==='127.0.0.1'||location.hostname==='[::1]')){
 navigator.serviceWorker.register('/sw.js').then(reg=>{reg?.update?.().catch?.(()=>{});}).catch(()=>{});
}
