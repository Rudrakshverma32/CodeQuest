"""Original capstone projects. Web files are for reviewed local export, not sandbox execution."""
CAPSTONES = {
    'library': {
        'main.py': '''import sys
from catalog import Catalog
from commands import dispatch

catalog = Catalog()
for line in sys.stdin:
    if line.strip() == 'QUIT':
        break
    print(dispatch(catalog, line))
''',
        'catalog.py': '''class Catalog:
    def __init__(self):
        self.books = {}

    def add(self, key, title):
        if key in self.books:
            return 'DUPLICATE'
        self.books[key] = [title, False]
        return 'ADDED'

    def borrow(self, key):
        if key not in self.books:
            return 'MISSING'
        if self.books[key][1]:
            return 'UNAVAILABLE'
        self.books[key][1] = True
        return 'BORROWED'

    def give_back(self, key):
        if key not in self.books:
            return 'MISSING'
        if not self.books[key][1]:
            return 'NOT BORROWED'
        self.books[key][1] = False
        return 'RETURNED'

    def report(self):
        borrowed = sum(book[1] for book in self.books.values())
        return f'Total: {len(self.books)}; Borrowed: {borrowed}'
''',
        'commands.py': '''def dispatch(catalog, line):
    parts = line.strip().split(maxsplit=2)
    if not parts:
        return 'INVALID'
    op = parts[0]
    if op == 'ADD' and len(parts) == 3:
        return catalog.add(parts[1], parts[2])
    if op == 'BORROW' and len(parts) == 2:
        return catalog.borrow(parts[1])
    if op == 'RETURN' and len(parts) == 2:
        return catalog.give_back(parts[1])
    if op == 'REPORT' and len(parts) == 1:
        return catalog.report()
    return 'INVALID'
''',
        'test_catalog.py': '''import unittest
from catalog import Catalog
from commands import dispatch

class TestCatalog(unittest.TestCase):
    def test_cycle(self):
        c = Catalog()
        self.assertEqual(dispatch(c, 'ADD 1 C Programming'), 'ADDED')
        self.assertEqual(dispatch(c, 'ADD 1 Duplicate'), 'DUPLICATE')
        self.assertEqual(dispatch(c, 'BORROW 1'), 'BORROWED')
        self.assertEqual(dispatch(c, 'BORROW 1'), 'UNAVAILABLE')
        self.assertEqual(dispatch(c, 'RETURN 1'), 'RETURNED')
        self.assertEqual(dispatch(c, 'RETURN 1'), 'NOT BORROWED')
        self.assertEqual(dispatch(c, 'REPORT'), 'Total: 1; Borrowed: 0')

    def test_invalid(self):
        c = Catalog()
        for command in ('', 'ADD 1', 'REPORT extra', 'UNKNOWN'):
            self.assertEqual(dispatch(c, command), 'INVALID')
        self.assertEqual(dispatch(c, 'BORROW x'), 'MISSING')

if __name__ == '__main__':
    unittest.main(argv=['test_catalog'])
''',
        'README.md': '''# Library circulation capstone
Goal: implement a small library system with a model, command parser and tests.
Prerequisites: Python dictionaries, functions, OOP and exceptions.
Architecture: main.py -> commands.py -> catalog.py. test_catalog.py checks the logic.

## Reference starter
This template is a working baseline, not an automatically graded capstone. Study and modify each file. Select main.py as the Workshop entry and supply this input (always end with QUIT):

ADD A Data structures
BORROW A
REPORT
RETURN A
REPORT
QUIT

Expected:
ADDED
BORROWED
Total: 1; Borrowed: 1
RETURNED
Total: 1; Borrowed: 0

## Milestones
1. Trace the dictionary and command parser. Explain why duplicate IDs are rejected.
2. Add a FIND id command that prints a title and availability. Hint: check membership before indexing.
3. Add a SEARCH keyword command, case insensitive; return matches in sorted ID order. Hint: use casefold() and sorted().
4. Add tests for unknown IDs, repeated borrowing, and titles with spaces. Select test_catalog.py as the entry; inspect the test summary. Do not assume exit status alone proves tests passed.
5. After exporting, optionally implement durable JSON storage on your own trusted machine; Workshop files are ephemeral during execution. Never store private data in sample exercises.

## Review rubric
Correctness 40, edge cases 20, readable separation of responsibilities 20, tests 20. Self-assess; no automated project score.
''',
    },
    'webquiz': {
        'index.html': '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Programming quiz</title><link rel="stylesheet" href="style.css"><script defer src="quiz.js"></script></head>
<body><main><h1>Programming quiz</h1><p id="progress"></p><h2 id="question"></h2><div id="answers"></div><p id="feedback" role="status" aria-live="polite"></p><button id="next" disabled>Next</button><button id="restart">Restart</button></main></body></html>''',
        'style.css': '''*{box-sizing:border-box}body{margin:0;background:#151c2e;color:#f1f5f9;font:1rem system-ui,sans-serif;padding:2rem 1rem}main{max-width:38rem;margin:auto;padding:1.5rem;background:#243149;border:1px solid #586b91;border-radius:1rem}button{font:inherit;color:#172033;background:#e8c66b;border:0;border-radius:.5rem;padding:.75rem 1rem;margin:.3rem;cursor:pointer}#answers button{display:block;width:100%;text-align:left;margin:.5rem 0}button:disabled{opacity:.55;cursor:default}button:focus-visible{outline:3px solid #fff;outline-offset:3px}#feedback{min-height:3rem}''',
        'quiz.js': '''const questions = [
  {text:'Which structure is FIFO?', options:['Stack','Queue','Heap'], correct:1, why:'A queue removes the earliest inserted item.'},
  {text:'Which value signals an empty unique_ptr?', options:['False','42','A dangling address'], correct:0, why:'An empty unique_ptr converts to false.'},
  {text:'Which method attaches a click listener?', options:['querySelector','addEventListener','textContent'], correct:1, why:'addEventListener registers an event callback.'}
];
const el = id => document.getElementById(id);
let index = 0, score = 0, answered = false;
function render(){
  el('answers').replaceChildren(); el('feedback').textContent = '';
  el('next').disabled = true; answered = false;
  if(index === questions.length){
    el('progress').textContent = 'Complete';
    el('question').textContent = `Score: ${score}/${questions.length}`;
    return;
  }
  const q = questions[index];
  el('progress').textContent = `Question ${index+1} of ${questions.length}`;
  el('question').textContent = q.text;
  q.options.forEach((label,i)=>{
    const b = document.createElement('button'); b.textContent = label;
    b.addEventListener('click',()=>{
      if(answered)return; answered=true;
      if(i===q.correct)score++;
      el('feedback').textContent=(i===q.correct?'Correct! ':'Not quite. ')+q.why;
      for(const item of el('answers').children)item.disabled=true;
      el('next').disabled=false; el('next').focus();
    });
    el('answers').append(b);
  });
}
el('next').addEventListener('click',()=>{if(!answered)return;index++;render();el('restart').focus();});
el('restart').addEventListener('click',()=>{index=0;score=0;render();});
render();
''',
        'README.md': '''# Interactive quiz capstone (browser DOM)
A working, original baseline with HTML, CSS and JavaScript. Prerequisites: HTML, CSS, functions and closures.

Export the project ZIP, extract it into a new folder, review the files, and open index.html in a normal local browser. No internet or dependencies are required. This is NOT runnable in CodeQuest's restricted static Web Studio, and the Node runner cannot execute browser DOM APIs. Only open code you trust. Do not add external scripts or personal data.

## Architecture
index.html defines accessible regions; style.css styles the page; quiz.js holds data, state and rendering. getElementById selects nodes, createElement creates buttons, textContent inserts plain text, and addEventListener handles clicks. State (index, score, answered) prevents duplicate points. render() reflects state in the DOM.

## Milestones
1. Explain why Next is disabled before answering. Trace the state after an incorrect answer.
2. Add two original questions to the array. Hint: each object needs text, options, correct (zero-based) and why.
3. Add a progress bar using a progress element. Hint: set value and max during render.
4. Add a review screen listing incorrect questions. Hint: store indexes when answering incorrectly and reset them on restart.
5. Verify the whole flow with keyboard only, and at a narrow window width.

## Verification
Answer Queue, False, addEventListener for 3/3. Restart and answer all incorrectly for 0/3. Try repeated clicks and verify no extra score. Test Next before answering. No in-app grade: use the manual rubric (correctness 40, accessibility 20, code clarity 20, testing 20).
''',
    },
}

# Part 14 standalone full-stack educational capstone.
CAPSTONES["storefront"] = {'README.md': '# Paper & Thread — offline full-stack capstone\nA working educational storefront with HTML, CSS, browser JavaScript, Python HTTP endpoints and SQLite transactions. No accounts, personal information, real orders or payment services.\n\n## Run after exporting\nCreate this template in My Workshop, export ZIP, review all source files and extract into a new directory. Run `python server.py` (or `python3 server.py`) in that directory. Open `http://127.0.0.1:8770/`. Ctrl+C stops the server. Use `--port 8771` if needed. Python 3.10+; no packages needed. This standalone trusted demo is NOT executable inside Workshop: that sandbox intentionally blocks listening sockets. Do not launch untrusted imports or expose the server to a network. Database `store.sqlite3` is created in the exported directory; orders and stock persist. No automatic grading.\n\n## Architecture\nBrowser renders catalog and cart → GET /api/products and /api/orders → POST /api/checkout with {items:[{id,qty}]} → Python validates and recalculates total → SQLite transaction updates inventory and records order → browser refreshes. The server returns 201, 400, 404, 409, etc. Client totals are only estimates.\n\n## Milestones\n1. Read index.html and style.css; change the color palette, and verify 360px and desktop widths. Hint: grid auto-fit and media query.\n2. Trace shop.js change(), render(), checkout(). Add an accessible empty-cart message or quantity display. Use textContent, not HTML strings for data.\n3. Read store.py; explain parameterized queries and BEGIN IMMEDIATE. Add a new read-only endpoint for order details and display it. Validate IDs.\n4. Test a valid checkout and refresh after restarting. Test a stock conflict and ensure earlier stock updates roll back. Test invalid JSON, duplicate IDs, boolean quantities and client price injection.\n5. Extend with search and sorting in the browser; keep quantities and stock constraints correct. Add tests. Do not add actual payment or credentials.\n\n## Run tests\n`python -m unittest -v test_store` runs local data-layer and HTTP tests using temporary databases. Self-review: correctness 40, testing 25, accessibility 15, architecture 20. The demo has no authentication; it is not production commerce software.\n', 'index.html': '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Paper & Thread | Demo store</title><link rel="stylesheet" href="/style.css"><script defer src="/shop.js"></script></head><body><header><div><span class="kicker">CODEQUEST / FULL-STACK CAPSTONE</span><h1>Paper & Thread</h1><p>Thoughtful supplies for your next idea.</p></div><span class="pill">OFFLINE DEMO · NO PAYMENT</span></header><main><section aria-labelledby="catalog"><h2 id="catalog">Shop the collection</h2><div id="products" class="products"></div></section><aside><h2>Your cart</h2><ul id="cart"></ul><p class="total">Estimated total <strong id="total">₹0</strong></p><button id="checkout" disabled>Place demo order</button><p id="status" role="status" aria-live="polite"></p><h2>Recent demo orders</h2><ul id="orders"></ul><button id="refresh" class="secondary">Refresh catalog</button></aside></main><footer>Local SQLite storage · No accounts, real payments or personal information.</footer></body></html>\n', 'server.py': '"""Trusted exported project: run separately, never inside the learner sandbox."""\nimport argparse,json,sqlite3\nfrom http.server import BaseHTTPRequestHandler,ThreadingHTTPServer\nfrom pathlib import Path\nfrom urllib.parse import urlsplit\nfrom store import Store,OrderError\nROOT=Path(__file__).resolve().parent\n\ndef make_server(port=8770,db_path=None):\n    store=Store(db_path or ROOT/\'store.sqlite3\')\n    class Handler(BaseHTTPRequestHandler):\n        def log_message(self,*args): pass\n        def respond(self,status,data,kind=\'application/json; charset=utf-8\'):\n            if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()\n            self.send_response(status);self.send_header(\'Content-Type\',kind);self.send_header(\'Content-Length\',str(len(data)));self.send_header(\'Cache-Control\',\'no-store\');self.send_header(\'X-Content-Type-Options\',\'nosniff\');self.send_header(\'Content-Security-Policy\',"default-src \'self\'; script-src \'self\'; style-src \'self\'; connect-src \'self\'; object-src \'none\'; base-uri \'none\'; frame-ancestors \'none\'; form-action \'self\'");self.end_headers();self.wfile.write(data)\n        def allowed(self):\n            host=self.headers.get(\'Host\');origin=self.headers.get(\'Origin\')\n            return host in (f\'localhost:{self.server.server_port}\',f\'127.0.0.1:{self.server.server_port}\') and (not origin or origin==\'http://\'+host)\n        def do_GET(self):\n            if not self.allowed():return self.respond(403,{\'error\':\'Invalid host or origin.\'})\n            path=urlsplit(self.path).path\n            if path==\'/api/products\':return self.respond(200,store.products())\n            if path==\'/api/orders\':return self.respond(200,store.orders())\n            assets={\'/\':(\'index.html\',\'text/html\'),\'/style.css\':(\'style.css\',\'text/css\'),\'/shop.js\':(\'shop.js\',\'text/javascript\')}\n            if path in assets:\n                file,kind=assets[path];return self.respond(200,(ROOT/file).read_bytes(),kind+\'; charset=utf-8\')\n            return self.respond(405 if path==\'/api/checkout\' else 404,{\'error\':\'Method not allowed.\' if path==\'/api/checkout\' else \'Not found.\'})\n        def do_POST(self):\n            if not self.allowed():return self.respond(403,{\'error\':\'Invalid host or origin.\'})\n            path=urlsplit(self.path).path\n            if path!=\'/api/checkout\':return self.respond(405 if path in (\'/api/products\',\'/api/orders\') else 404,{\'error\':\'Unknown write route.\'})\n            if self.headers.get_content_type()!=\'application/json\':return self.respond(415,{\'error\':\'Expected JSON.\'})\n            try:\n                size=int(self.headers.get(\'Content-Length\',\'0\'))\n                if not 0<size<=4096:return self.respond(400,{\'error\':\'Invalid body length.\'})\n                order=store.checkout(json.loads(self.rfile.read(size)));self.respond(201,order)\n            except OrderError as e:self.respond(e.status,{\'error\':str(e)})\n            except (ValueError,UnicodeError):self.respond(400,{\'error\':\'Invalid JSON.\'})\n            except sqlite3.Error:self.respond(503,{\'error\':\'Database unavailable; try again.\'})\n    return ThreadingHTTPServer((\'127.0.0.1\',port),Handler)\n\nif __name__==\'__main__\':\n    p=argparse.ArgumentParser();p.add_argument(\'--port\',type=int,default=8770);args=p.parse_args();server=make_server(args.port)\n    print(f\'Demo storefront: http://127.0.0.1:{server.server_port}/ (Ctrl+C to stop)\',flush=True)\n    try:server.serve_forever()\n    except KeyboardInterrupt:pass\n    finally:server.server_close()\n', 'shop.js': "'use strict';\nconst el=id=>document.getElementById(id);let products=[],cart=new Map(),busy=false;\nconst money=n=>'₹'+n;\nasync function request(path,options){const r=await fetch(path,options);const body=await r.json();if(!r.ok)throw Error(body.error||'Request failed');return body;}\nfunction node(tag,text,cls){const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;return n;}\nfunction change(id,delta){if(busy)return;const p=products.find(x=>x.id===id);if(!p)return;const qty=Math.max(0,Math.min(p.stock,(cart.get(id)||0)+delta));if(qty)cart.set(id,qty);else cart.delete(id);render();}\nfunction render(){el('products').replaceChildren();el('cart').replaceChildren();let sum=0;for(const p of products){const card=node('article','','product');const art=node('div',['▤','✎','▧'][p.id-1]||'◇','art');art.setAttribute('aria-hidden','true');card.append(art,node('h3',p.name),node('p',money(p.price)),node('p',p.stock+' available'));const add=node('button','Add '+p.name);add.disabled=busy||(cart.get(p.id)||0)>=p.stock;add.onclick=()=>change(p.id,1);card.append(add);el('products').append(card);const qty=cart.get(p.id)||0;if(qty){sum+=qty*p.price;const row=node('li','');row.append(node('span',p.name+' × '+qty));const remove=node('button','−');remove.setAttribute('aria-label','Remove one '+p.name);remove.disabled=busy;remove.onclick=()=>change(p.id,-1);row.append(remove);el('cart').append(row);}}if(!cart.size)el('cart').append(node('li','Your cart is empty.'));el('total').textContent=money(sum);el('checkout').disabled=busy||!cart.size;el('refresh').disabled=busy;}\nasync function load(){products=await request('/api/products');for(const [id,q] of cart){const p=products.find(x=>x.id===id);if(!p||!p.stock)cart.delete(id);else cart.set(id,Math.min(q,p.stock));}render();const orders=await request('/api/orders');el('orders').replaceChildren(...orders.map(o=>node('li','Order #'+o.id+' · '+money(o.total))));if(!orders.length)el('orders').append(node('li','No orders yet.'));}\nasync function refresh(){if(busy)return;busy=true;render();try{await load();el('status').textContent='Catalog refreshed.';}catch(e){el('status').textContent=e.message;}finally{busy=false;render();}}\nasync function checkout(){if(busy||!cart.size)return;busy=true;render();try{const order=await request('/api/checkout',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:[...cart].map(([id,qty])=>({id,qty}))})});cart.clear();el('status').textContent='Demo order #'+order.id+' placed · '+money(order.total);try{await load();}catch(e){el('status').textContent+='; catalog refresh failed.';}}catch(e){el('status').textContent=e.message;}finally{busy=false;render();}}\nel('checkout').addEventListener('click',checkout);el('refresh').addEventListener('click',refresh);refresh();\n", 'store.py': '"""Demo storefront data layer. Prices are integer rupees; no real payment."""\nimport sqlite3\nfrom contextlib import closing\n\nclass OrderError(ValueError):\n    def __init__(self, message, status=400):\n        super().__init__(message); self.status=status\n\nclass Store:\n    def __init__(self, path):\n        self.path=path\n        with closing(self.connect()) as db, db:\n            db.executescript(\'\'\'CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY,name TEXT NOT NULL,price INTEGER NOT NULL CHECK(price>=0),stock INTEGER NOT NULL CHECK(stock>=0));\n            CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY,total INTEGER NOT NULL);\n            CREATE TABLE IF NOT EXISTS order_items(order_id INTEGER REFERENCES orders(id),product_id INTEGER REFERENCES products(id),qty INTEGER NOT NULL CHECK(qty>0),price INTEGER NOT NULL,PRIMARY KEY(order_id,product_id));\'\'\')\n            db.executemany(\'INSERT OR IGNORE INTO products VALUES(?,?,?,?)\',[(1,\'Notebook\',120,8),(2,\'Pen set\',60,12),(3,\'Canvas pouch\',180,5)])\n    def connect(self):\n        db=sqlite3.connect(self.path,timeout=5);db.row_factory=sqlite3.Row;db.execute(\'PRAGMA foreign_keys=ON\');return db\n    def products(self):\n        with closing(self.connect()) as db: return [dict(r) for r in db.execute(\'SELECT * FROM products ORDER BY id\')]\n    def orders(self):\n        with closing(self.connect()) as db: return [dict(r) for r in db.execute(\'SELECT id,total FROM orders ORDER BY id DESC LIMIT 20\')]\n    def checkout(self, body):\n        if not isinstance(body,dict) or set(body)!={\'items\'} or not isinstance(body[\'items\'],list) or not 1<=len(body[\'items\'])<=3: raise OrderError(\'Provide one to three cart items.\')\n        items={}\n        for row in body[\'items\']:\n            if not isinstance(row,dict) or set(row)!={\'id\',\'qty\'} or type(row[\'id\']) is not int or type(row[\'qty\']) is not int or not 1<=row[\'qty\']<=20 or row[\'id\'] in items: raise OrderError(\'Invalid or duplicate item.\')\n            if not 1<=row[\'id\']<=3: raise OrderError(\'Unknown product.\',404)\n            items[row[\'id\']]=row[\'qty\']\n        with closing(self.connect()) as db, db:\n            db.execute(\'BEGIN IMMEDIATE\');total=0; lines=[]\n            for ident,qty in items.items():\n                row=db.execute(\'SELECT price FROM products WHERE id=?\',(ident,)).fetchone()\n                if row is None: raise OrderError(\'Unknown product.\',404)\n                if db.execute(\'UPDATE products SET stock=stock-? WHERE id=? AND stock>=?\',(qty,ident,qty)).rowcount!=1: raise OrderError(\'Not enough stock. Refresh and try again.\',409)\n                total+=row[\'price\']*qty;lines.append((ident,qty,row[\'price\']))\n            order=db.execute(\'INSERT INTO orders(total) VALUES(?)\',(total,)).lastrowid\n            db.executemany(\'INSERT INTO order_items VALUES(?,?,?,?)\',[(order,*line) for line in lines])\n            return {\'id\':order,\'total\':total}\n', 'style.css': '*{box-sizing:border-box}body{margin:0;background:#f7f4ed;color:#26342e;font:16px/1.5 system-ui,sans-serif}header,main,footer{max-width:1100px;margin:auto;padding:24px}header{display:flex;gap:20px;justify-content:space-between;align-items:center;border-bottom:1px solid #d6ddd1;flex-wrap:wrap}h1{font:700 clamp(2rem,6vw,3.5rem)/1.05 Georgia,serif;margin:8px 0}h2{font-size:1.25rem}p{margin:8px 0}.kicker{font-size:.75rem;font-weight:bold;letter-spacing:.13em}.pill{background:#e1ebdf;padding:.5rem .9rem;border-radius:24px;font-size:.75rem;font-weight:700}main{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:24px}.products{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:12px}.product,aside{background:white;border:1px solid #d6ddd1;border-radius:14px;padding:16px}.art{height:130px;display:grid;place-items:center;background:#e2e8d8;border-radius:8px;font-size:3rem}.product:nth-child(2) .art{background:#f5e5c9}.product:nth-child(3) .art{background:#eadad0}h3{margin-bottom:4px}button{border:0;border-radius:8px;background:#28563d;color:white;font:inherit;font-weight:600;padding:10px 14px;cursor:pointer}button:disabled{opacity:.45;cursor:default}button:focus-visible{outline:3px solid #c77e25;outline-offset:3px}.product button,#checkout{width:100%;margin-top:10px}.secondary{color:#28563d;background:#e1ebdf}ul{padding:0;list-style:none}li{display:flex;gap:8px;align-items:center;justify-content:space-between;border-bottom:1px solid #eee;padding:8px 0;flex-wrap:wrap}li button{padding:3px 10px}.total{display:flex;justify-content:space-between;border-top:2px solid #d6ddd1;padding-top:12px}#status{min-height:3em;color:#284a35}footer{color:#5c685e;font-size:.9rem}@media(max-width:720px){main{grid-template-columns:1fr}header,main,footer{padding:16px}}\n', 'test_store.py': "import unittest,tempfile,json,threading,urllib.request,urllib.error\nfrom pathlib import Path\nfrom store import Store,OrderError\nfrom server import make_server\n\nclass StoreTests(unittest.TestCase):\n    def setUp(self): self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'db';self.s=Store(self.path)\n    def tearDown(self):self.tmp.cleanup()\n    def test_persistence(self):\n        self.assertEqual(self.s.checkout({'items':[{'id':1,'qty':2}]}),{'id':1,'total':240});s=Store(self.path);self.assertEqual(s.products()[0]['stock'],6);self.assertEqual(s.orders(),[{'id':1,'total':240}])\n    def test_atomic_rollback(self):\n        before=self.s.products();\n        with self.assertRaises(OrderError) as e:self.s.checkout({'items':[{'id':1,'qty':1},{'id':3,'qty':20}]})\n        self.assertEqual(e.exception.status,409);self.assertEqual(self.s.products(),before);self.assertEqual(self.s.orders(),[])\n    def test_validation(self):\n        for body in ({'items':[{'id':1,'qty':True}]},{'items':[{'id':1,'qty':1,'price':1}]},{'items':[{'id':1,'qty':1},{'id':1,'qty':1}]},{'items':[]},{'items':[{'id':99,'qty':1}]},[]):\n            with self.subTest(body=body),self.assertRaises(OrderError):self.s.checkout(body)\n        self.assertEqual(self.s.orders(),[])\n    def test_http(self):\n        s=make_server(0,self.path);t=threading.Thread(target=s.serve_forever,daemon=True);t.start();base=f'http://127.0.0.1:{s.server_port}';opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))\n        def req(path,body=None,headers=None):\n            h={'Content-Type':'application/json'};h.update(headers or {});r=urllib.request.Request(base+path,data=json.dumps(body).encode() if body is not None else None,headers=h)\n            try:\n                with opener.open(r,timeout=5) as res:return res.status,res.read()\n            except urllib.error.HTTPError as e:return e.code,e.read()\n        try:\n            self.assertEqual(req('/')[0],200);self.assertEqual(req('/shop.js')[0],200);self.assertEqual(req('/api/products')[0],200);self.assertEqual(req('/api/checkout',{'items':[{'id':2,'qty':2}]})[0],201);self.assertEqual(json.loads(req('/api/orders')[1])[0]['total'],120);self.assertEqual(req('/api/checkout',{'items':[{'id':2,'qty':20}]})[0],409);self.assertEqual(req('/api/products',headers={'Host':'evil.test'})[0],403);self.assertEqual(req('/api/checkout',{'items':[{'id':1,'qty':1}]},{'Origin':'http://evil.test'})[0],403);self.assertEqual(req('/store.sqlite3')[0],404)\n        finally:s.shutdown();s.server_close();t.join()\nif __name__=='__main__':unittest.main()\n"}

CAPSTONES["systems"] = {'main.py': 'from simulator import fcfs, fifo\nmode=input().strip()\nif mode == "fcfs":\n    print("Waiting:", *fcfs(list(map(int,input().split()))))\nelif mode == "fifo":\n    print("Faults:", fifo(int(input()),list(map(int,input().split()))))\nelse:\n    print("Unknown mode")\n', 'simulator.py': 'from collections import deque\n\ndef fcfs(bursts):\n    if any(b<=0 for b in bursts): raise ValueError("Positive bursts required")\n    elapsed=0; waiting=[]\n    for b in bursts:\n        waiting.append(elapsed); elapsed+=b\n    return waiting\n\ndef validate(capacity, refs):\n    if not 1<=capacity<=128 or any(x<0 for x in refs):\n        raise ValueError("Invalid capacity or reference")\n\ndef fifo(capacity, refs):\n    validate(capacity, refs)\n    frames=deque(); faults=0\n    for page in refs:\n        if page in frames: continue\n        faults+=1\n        if len(frames)==capacity: frames.popleft()\n        frames.append(page)\n    return faults\n\n', 'test_simulator.py': "import unittest\nfrom simulator import fcfs,fifo\nclass SimTests(unittest.TestCase):\n    def test_fcfs(self):\n        self.assertEqual(fcfs([3,2,4]),[0,3,5]);self.assertEqual(fcfs([]),[])\n        with self.assertRaises(ValueError):fcfs([0])\n    def test_fifo(self):\n        self.assertEqual(fifo(3,[1,2,3,1,4,2]),4);self.assertEqual(fifo(1,[1,1,2,1]),3);self.assertEqual(fifo(2,[]),0)\n    def test_invalid(self):\n        for fn in (fifo,):\n            with self.assertRaises(ValueError):fn(0,[1])\n            with self.assertRaises(ValueError):fn(2,[-1])\nif __name__=='__main__':unittest.main()\n", 'README.md': '# Systems lab: scheduling and memory\nThis is a deterministic Python simulation, not a real operating system or hardware emulator. All FCFS jobs arrive at zero; FIFO starts empty.\n\nRun main.py in Workshop with one of these inputs (each on separate lines):\n\nfcfs / 3 2 4 → Waiting: 0 3 5\n\nfifo / 3 / 1 2 3 1 4 2 → Faults: 4\n\nExport and run python -m unittest -v test_simulator for three unit tests.\n\nMilestones: trace the reference list by hand; implement LRU as a separate pure function; add arrival times to FCFS; compare fault counts.\n\nReview rubric: correct edge cases (40%), clear function interfaces (25%), independent tests (25%), documentation (10%). No external packages.\n'}

# Part 16: original multi-file CSV reporting capstone.
CAPSTONES['csv-report'] = {
 'main.py': '''import csv
from report import summarize
try:
    n=int(input())
    if not 0<=n<=1000: raise ValueError('Invalid count')
    rows=[input() for _ in range(n)]
    for category,total in summarize(rows):
        print(f"{category}: {total}")
except (ValueError, EOFError, csv.Error):
    print("Invalid data")
''',
 'report.py': '''import csv

def summarize(lines):
    totals={}
    for row in csv.reader(lines, strict=True):
        if len(row)!=2 or not row[0].strip():
            raise ValueError("Expected category,quantity")
        category,qty=row[0].strip(),int(row[1])
        if qty<0: raise ValueError("Negative quantity")
        totals[category]=totals.get(category,0)+qty
    return sorted(totals.items(),key=lambda item:(-item[1],item[0]))
''',
 'test_report.py': '''import unittest
from report import summarize
class ReportTests(unittest.TestCase):
    def test_totals(self):
        self.assertEqual(summarize(['pen,2','book,4','pen,3']), [('pen',5),('book',4)])
    def test_ties_and_quotes(self):
        self.assertEqual(summarize(['z,2','"a, b",2']), [('a, b',2),('z',2)])
    def test_empty(self): self.assertEqual(summarize([]),[])
    def test_invalid(self):
        for row in ['pen,-1','pen,abc','pen',' ,2']:
            with self.assertRaises(ValueError): summarize([row])
if __name__=='__main__':unittest.main()
''',
 'README.md': '''# CSV report generator
Run main.py in Workshop. Input row count then category,quantity rows (one record per line). Example: 3 / pen,2 / book,4 / pen,3. Output pen: 5 and book: 4, ranked by total then category. The project accepts quoted commas and nonnegative integer quantities. CSV fields cannot span input lines in this exercise.

Milestones: trace the totals dictionary; add a minimum-quantity filter; add a total summary; export and run `python -m unittest -v test_report`; add a test for repeated categories. Review rubric: correct parsing 30%, aggregation 30%, edge cases 25%, clarity 15%. No dependencies. No automatic capstone grading.
'''}

# Part 18: C mastery capstone. One main() and independently testable modules.
CAPSTONES['c-inventory'] = {
    'inventory.h': r'''#ifndef CQ_INVENTORY_H
#define CQ_INVENTORY_H
#include <stddef.h>
#define INVENTORY_CAPACITY 32
#define MAX_QTY 100000
typedef struct { int id, qty; } Item;
typedef struct { Item items[INVENTORY_CAPACITY]; size_t count; } Inventory;
typedef enum { OK, DUPLICATE, MISSING, INSUFFICIENT, FULL, INVALID } Status;
Status inventory_add(Inventory *, int id, int qty);
Status inventory_remove(Inventory *, int id, int qty);
long inventory_total(const Inventory *);
const char *status_text(Status);
int inventory_selftest(void);
#endif
''',
    'inventory.c': r'''#include "inventory.h"
static size_t find(const Inventory *inv, int id) {
    for (size_t i=0; i<inv->count; ++i)
        if (inv->items[i].id==id) return i;
    return inv->count;
}
static int valid(const Inventory *inv, int id, int qty) {
    return inv && inv->count<=INVENTORY_CAPACITY &&
           id>0 && qty>=0 && qty<=MAX_QTY;
}
Status inventory_add(Inventory *inv, int id, int qty) {
    if (!valid(inv,id,qty)) return INVALID;
    if (find(inv,id)!=inv->count) return DUPLICATE;
    if (inv->count==INVENTORY_CAPACITY) return FULL;
    inv->items[inv->count++]=(Item){id,qty};
    return OK;
}
Status inventory_remove(Inventory *inv, int id, int qty) {
    if (!valid(inv,id,qty)) return INVALID;
    size_t i=find(inv,id);
    if (i==inv->count) return MISSING;
    if (inv->items[i].qty<qty) return INSUFFICIENT;
    inv->items[i].qty-=qty;
    return OK;
}
long inventory_total(const Inventory *inv) {
    long total=0;
    for(size_t i=0;i<inv->count;++i) total+=inv->items[i].qty;
    return total;
}
const char *status_text(Status status) {
    switch(status) {
        case OK:return "OK";case DUPLICATE:return "DUPLICATE";
        case MISSING:return "MISSING";case INSUFFICIENT:return "INSUFFICIENT";
        case FULL:return "FULL";default:return "INVALID";
    }
}
''',
    'inventory_tests.c': r'''#include "inventory.h"
int inventory_selftest(void) {
    Inventory inv={0};
    if(inventory_total(&inv)!=0) return 0;
    if(inventory_add(&inv,1,10)!=OK) return 0;
    if(inventory_add(&inv,1,20)!=DUPLICATE) return 0;
    if(inventory_remove(&inv,2,1)!=MISSING) return 0;
    if(inventory_remove(&inv,1,11)!=INSUFFICIENT) return 0;
    if(inventory_total(&inv)!=10) return 0;
    if(inventory_remove(&inv,1,3)!=OK) return 0;
    if(inventory_total(&inv)!=7) return 0;
    if(inventory_add(&inv,0,3)!=INVALID) return 0;
    if(inventory_remove(&inv,1,-1)!=INVALID) return 0;
    for(int id=2;id<=INVENTORY_CAPACITY;++id)
        if(inventory_add(&inv,id,0)!=OK) return 0;
    if(inventory_add(&inv,INVENTORY_CAPACITY+1,1)!=FULL) return 0;
    return inv.count==INVENTORY_CAPACITY && inventory_total(&inv)==7;
}
''',
    'main.c': r'''#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <limits.h>
#include <string.h>
#include "inventory.h"

static int parse_int(const char *s,int *out) {
    if(!s) return 0;
    char *end;
    errno=0;
    long v=strtol(s,&end,10);
    if(end==s || *end || errno==ERANGE || v<INT_MIN || v>INT_MAX) return 0;
    *out=(int)v;
    return 1;
}
int main(void) {
    Inventory inv={0};
    char line[128];
    while(fgets(line,sizeof line,stdin)) {
        if(!strchr(line,'\n') && !feof(stdin)) {
            int ch;while((ch=getchar())!='\n' && ch!=EOF) {}
            puts("INVALID");continue;
        }
        char *op=strtok(line," \t\r\n");
        if(!op) continue;
        char *a=strtok(NULL," \t\r\n");
        char *b=strtok(NULL," \t\r\n");
        char *extra=strtok(NULL," \t\r\n");
        if(!a && !strcmp(op,"Q")) break;
        if(!a && !strcmp(op,"TEST")) {puts(inventory_selftest()?"PASS":"FAIL");continue;}
        if(!a && !strcmp(op,"T")) {printf("%ld\n",inventory_total(&inv));continue;}
        int id,qty;
        if(extra || !parse_int(a,&id) || !parse_int(b,&qty)) {puts("INVALID");continue;}
        if(!strcmp(op,"A")) puts(status_text(inventory_add(&inv,id,qty)));
        else if(!strcmp(op,"R")) puts(status_text(inventory_remove(&inv,id,qty)));
        else puts("INVALID");
    }
    return ferror(stdin)?1:0;
}
''',
    'README.md': '''# Inventory engine — C applied mastery capstone

A working reference baseline for learning how professional C programs split responsibilities. Study the API, then independently rebuild it; do not just copy the reference.

Architecture: main.c (bounded text parser) → inventory.h (public contract) → inventory.c (business logic); inventory_tests.c exercises invariants without changing the live inventory. No persistent storage or concurrency is implied.

## Workshop
Create a C inventory engine template in My Workshop, select main.c, and supply:
A 1 10
A 2 4
R 1 3
T
TEST
Q

Expected:
OK
OK
OK
11
PASS

Commands: A id qty creates a unique record; R id qty decreases stock only if enough exists; T reports total; TEST runs a separate independent self-test; Q quits. ID must be positive and quantities 0..100000; at most 32 records. Invalid input never mutates inventory. Lines longer than the parser limit are rejected. Store is intentionally in memory for each run.

## Independent rebuild and rubric (100 points)
- 20: correct record model, invariants and API contracts.
- 20: bounded, validated parsing and no unchecked integer conversion.
- 20: add/remove/report logic, including full, missing, duplicate, insufficient and invalid requests.
- 20: independent tests for zero, maximum, invalid syntax, EOF, duplicate, capacity and failure-preserves-state.
- 20: maintainable module boundaries, useful names, useful compiler warnings, documented limitations and a review of lifetime/ownership.

Aim for 85+ and no memory-safety or failed-state mutation defect before advancing.
After export and reviewing trusted sources, optional native build:
gcc -std=c17 -Wall -Wextra -Wpedantic -Wconversion main.c inventory.c inventory_tests.c -o inventory
Optional GCC/Clang sanitizer development build, where supported:
gcc -std=c17 -g -fsanitize=address,undefined main.c inventory.c inventory_tests.c -o inventory-debug

Do not weaken sandbox or OS security to run tools. Workshop uses its own isolated C17 build; compiler flags and debugger are external activities. For extension: design a versioned portable file format; test truncated and malformed files before accepting changes; compare linear scan with a hash table and then implement an owned dynamic buffer. Review with another programmer for real production readiness.
'''
}

# Part 19: C++17 applied mastery capstone.
CAPSTONES['cpp-task-tracker'] = {
    'tracker.hpp': r'''#ifndef CQ_TASK_TRACKER_HPP
#define CQ_TASK_TRACKER_HPP
#include <map>
#include <vector>
#include <utility>
#include <cstddef>

enum class Result { Ok, Duplicate, Missing, Already, Full, Invalid };

class Tracker {
    struct Task { int priority; bool done; };
    std::map<int, Task> tasks_;
public:
    static constexpr std::size_t capacity = 64;
    Result add(int id, int priority);
    Result complete(int id);
    std::pair<std::size_t,std::size_t> counts() const;
    std::vector<std::pair<int,int>> pending() const;
};
const char* text(Result result);
bool self_test();
#endif
''',
    'tracker.cpp': r'''#include "tracker.hpp"
#include <algorithm>

Result Tracker::add(int id,int priority) {
    if(id<=0 || priority<0 || priority>9) return Result::Invalid;
    if(tasks_.find(id)!=tasks_.end()) return Result::Duplicate;
    if(tasks_.size()>=capacity) return Result::Full;
    tasks_.emplace(id,Task{priority,false});
    return Result::Ok;
}
Result Tracker::complete(int id) {
    if(id<=0) return Result::Invalid;
    auto it=tasks_.find(id);
    if(it==tasks_.end()) return Result::Missing;
    if(it->second.done) return Result::Already;
    it->second.done=true;
    return Result::Ok;
}
std::pair<std::size_t,std::size_t> Tracker::counts() const {
    std::size_t done=0;
    for(const auto& [id,task]:tasks_) if(task.done) ++done;
    return {tasks_.size(),done};
}
std::vector<std::pair<int,int>> Tracker::pending() const {
    std::vector<std::pair<int,int>> result;
    for(const auto& [id,t]:tasks_) if(!t.done) result.emplace_back(id,t.priority);
    std::sort(result.begin(),result.end(),[](const auto&a,const auto&b){
        return a.second!=b.second?a.second>b.second:a.first<b.first;
    });
    return result;
}
const char* text(Result r) {
    switch(r) {
        case Result::Ok: return "OK";
        case Result::Duplicate:return "DUPLICATE";
        case Result::Missing:return "MISSING";
        case Result::Already:return "ALREADY";
        case Result::Full:return "FULL";
        default:return "INVALID";
    }
}
''',
    'tracker_tests.cpp': r'''#include "tracker.hpp"
bool self_test() {
    Tracker t;
    if(t.counts()!=std::make_pair(std::size_t{0},std::size_t{0}))return false;
    if(t.add(0,1)!=Result::Invalid || t.add(1,10)!=Result::Invalid)return false;
    if(t.complete(0)!=Result::Invalid || t.complete(3)!=Result::Missing)return false;
    if(t.add(2,5)!=Result::Ok || t.add(1,5)!=Result::Ok || t.add(3,9)!=Result::Ok)return false;
    if(t.add(1,1)!=Result::Duplicate)return false;
    if(t.pending()!=std::vector<std::pair<int,int>>{{3,9},{1,5},{2,5}})return false;
    if(t.complete(3)!=Result::Ok || t.complete(3)!=Result::Already)return false;
    if(t.pending()!=std::vector<std::pair<int,int>>{{1,5},{2,5}})return false;
    if(t.counts()!=std::make_pair(std::size_t{3},std::size_t{1}))return false;
    // Value semantics: the copied tracker has independent containers.
    Tracker copy=t;
    if(copy.complete(1)!=Result::Ok || t.counts().second!=1)return false;
    for(int id=4;id<=static_cast<int>(Tracker::capacity);++id)
        if(t.add(id,0)!=Result::Ok)return false;
    return t.add(100,0)==Result::Full && t.counts().first==Tracker::capacity;
}
''',
    'main.cpp': r'''#include "tracker.hpp"
#include <iostream>
#include <sstream>
#include <string>

// Read bounded records; if a line is too long, consume to newline and reject it.
static bool bounded_line(std::istream& in,std::string& line,bool& too_long) {
    line.clear();too_long=false;
    char ch;bool any=false;
    while(in.get(ch)) {
        any=true;
        if(ch=='\n')return true;
        if(line.size()<127)line.push_back(ch);else too_long=true;
    }
    return any;
}
static bool no_more(std::istringstream& in) {
    std::string extra;return !(in>>extra);
}
int main() {
    Tracker tracker;
    std::string line;
    bool oversized=false;
    while(bounded_line(std::cin,line,oversized)) {
        if(oversized){std::cout<<"INVALID\n";continue;}
        std::istringstream in(line);
        std::string op; if(!(in>>op))continue;
        if(op=="A") {
            int id,p;
            if(!(in>>id>>p)||!no_more(in)){std::cout<<"INVALID\n";continue;}
            std::cout<<text(tracker.add(id,p))<<'\n';
        } else if(op=="D") {
            int id;
            if(!(in>>id)||!no_more(in)){std::cout<<"INVALID\n";continue;}
            std::cout<<text(tracker.complete(id))<<'\n';
        } else if(!no_more(in)) {
            std::cout<<"INVALID\n";
        } else if(op=="T") {
            auto [all,done]=tracker.counts();std::cout<<all<<' '<<done<<'\n';
        } else if(op=="P") {
            const auto pending=tracker.pending();
            if(pending.empty())std::cout<<"EMPTY";
            else {
                bool first=true;
                for(const auto& [id,priority]:pending){
                    if(!first)std::cout<<' ';
                    first=false;std::cout<<id<<':'<<priority;
                }
            }
            std::cout<<'\n';
        } else if(op=="TEST") {
            std::cout<<(self_test()?"PASS":"FAIL")<<'\n';
        } else if(op=="Q") {
            break;
        } else {
            std::cout<<"INVALID\n";
        }
    }
    return std::cin.bad()?1:0;
}
''',
    'README.md': '''# C++17 Task Tracker — applied mastery capstone

This working reference is a learning baseline, not a production task manager. Rebuild it independently after studying the interface.

## Architecture
tracker.hpp: public API, enum results, private map of task records.
tracker.cpp: domain operations with invariants (positive ID, priority 0..9, maximum 64 tasks).
tracker_tests.cpp: independent tests, including copy semantics, ties and capacity.
main.cpp: bounded line parser, rejects trailing content and malformed integers.

## Workshop
Create the C++ task tracker template. Select main.cpp and run with this input:

A 1 3
A 2 9
A 3 9
P
D 2
T
P
TEST
Q

Expected:
OK
OK
OK
2:9 3:9 1:3
OK
3 1
3:9 1:3
PASS

## Command contract
A id priority creates a task, rejects duplicate IDs.
D id completes a task once; MISSING or ALREADY for failed operations.
T prints total and completed counts.
P prints pending ID:priority pairs in descending priority and ascending ID for ties.
TEST runs self-tests on a separate tracker.
Q quits. Empty lines ignored. Lines beyond 127 bytes rejected. Store is in memory per run.

## Independent rubric (100 points)
- 20: encapsulated class, enum status and validated fields.
- 20: input bounds, complete-token parsing, failure-preserving state.
- 20: correct transitions, counts and deterministic ordering.
- 20: independent tests (empty, duplicate, missing, repeated, capacity, tie, copy).
- 20: clean modules, const correctness, warnings and documented ownership.
Aim for 85+ without known memory-safety or invalid-state mutation defects.

After exporting and reviewing trusted code, optional local builds:
g++ -std=c++17 -Wall -Wextra -Wpedantic -Wconversion main.cpp tracker.cpp tracker_tests.cpp -o tracker
g++ -std=c++17 -g -fsanitize=address,undefined main.cpp tracker.cpp tracker_tests.cpp -o tracker-debug

The Workshop uses its own bounded C++17 runner; external build flags/debuggers are separate. Do not weaken OS or sandbox security. Extend this project with a versioned file format and atomic validation of imported records; measure map vs unordered_map workloads; consider an undo history with clear value semantics. Real persistence, GUI, threads and production hardening are not included.
'''
}

# Part 20: Python core applied capstone — study log analytics.
CAPSTONES['python-study-log'] = {
    'model.py': '''from dataclasses import dataclass
from enum import Enum
from collections import Counter
import re
import json

class Result(Enum):
    OK="OK"
    DUPLICATE="DUPLICATE"
    MISSING="MISSING"
    INVALID="INVALID"
    FULL="FULL"

@dataclass(frozen=True)
class Session:
    id: int
    topic: str
    minutes: int

class StudyLog:
    capacity=64
    def __init__(self):
        self._sessions: dict[int,Session]={}

    @staticmethod
    def valid(s: Session)->bool:
        return (type(s.id) is int and 1<=s.id<=999999 and
                isinstance(s.topic,str) and bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,19}",s.topic)) and
                type(s.minutes) is int and 1<=s.minutes<=600)

    def add(self,s: Session)->Result:
        if not self.valid(s):return Result.INVALID
        if s.id in self._sessions:return Result.DUPLICATE
        if len(self._sessions)>=self.capacity:return Result.FULL
        self._sessions[s.id]=s
        return Result.OK

    def remove(self,i: int)->Result:
        if type(i) is not int or not 1<=i<=999999:return Result.INVALID
        if i not in self._sessions:return Result.MISSING
        del self._sessions[i]
        return Result.OK

    def totals(self)->tuple[int,int]:
        return len(self._sessions),sum(s.minutes for s in self._sessions.values())

    def by_topic(self)->list[tuple[str,int]]:
        counts=Counter()
        for s in self._sessions.values():counts[s.topic]+=s.minutes
        return sorted(counts.items())

    def dumps(self)->str:
        rows=[{"id":s.id,"topic":s.topic,"minutes":s.minutes} for s in sorted(self._sessions.values(),key=lambda s:s.id)]
        return json.dumps(rows,separators=(",",":"),ensure_ascii=True)

    def load(self,text: str)->Result:
        # Atomic replacement: validate into a separate candidate first.
        if not isinstance(text,str) or len(text)>8192:return Result.INVALID
        try:
            rows=json.loads(text)
            if not isinstance(rows,list) or len(rows)>self.capacity:return Result.INVALID
            candidate=StudyLog()
            for row in rows:
                if not isinstance(row,dict) or set(row)!={"id","topic","minutes"}:return Result.INVALID
                if candidate.add(Session(**row))!=Result.OK:return Result.INVALID
        except (ValueError,TypeError,RecursionError):
            return Result.INVALID
        self._sessions=candidate._sessions
        return Result.OK
''',
    'commands.py': '''import re
from model import StudyLog,Session

def number(token: str, maximum: int)->int|None:
    if not re.fullmatch(r"[0-9]{1,6}",token):return None
    n=int(token)
    return n if 1<=n<=maximum else None

def execute(log: StudyLog,line: str)->str|None:
    if len(line)>127:return "INVALID"
    fields=line.split()
    if not fields:return None
    op,*args=fields
    if op=="A" and len(args)==3:
        i=number(args[0],999999);m=number(args[2],600)
        if i is None or m is None:return "INVALID"
        return log.add(Session(i,args[1],m)).value
    if op=="R" and len(args)==1:
        i=number(args[0],999999)
        return "INVALID" if i is None else log.remove(i).value
    if op=="T" and not args:
        return "{} {}".format(*log.totals())
    if op=="G" and not args:
        return "\\n".join(f"{topic} {minutes}" for topic,minutes in log.by_topic()) or "EMPTY"
    if op=="JSON" and not args:
        return log.dumps()
    return "INVALID"
''',
    'tests_log.py': '''import unittest
from model import StudyLog,Session,Result
from commands import execute

class StudyLogTests(unittest.TestCase):
    def test_transitions(self):
        log=StudyLog()
        self.assertEqual(log.totals(),(0,0))
        self.assertEqual(log.add(Session(1,"python",30)),Result.OK)
        self.assertEqual(log.add(Session(1,"dsa",50)),Result.DUPLICATE)
        self.assertEqual(log.add(Session(2,"python",20)),Result.OK)
        self.assertEqual(log.add(Session(3,"c",10)),Result.OK)
        self.assertEqual(log.by_topic(),[("c",10),("python",50)])
        self.assertEqual(log.remove(1),Result.OK)
        self.assertEqual(log.remove(1),Result.MISSING)
        self.assertEqual(log.totals(),(2,30))

    def test_validation(self):
        log=StudyLog()
        for line in ("A 0 python 5","A 1 python 0","A 1 python 601","A 1 bad! 1","A 1 python 2 extra","R -1","X"*128):
            self.assertEqual(execute(log,line),"INVALID")
        self.assertEqual(log.totals(),(0,0))

    def test_capacity(self):
        log=StudyLog()
        for i in range(1,65):self.assertEqual(log.add(Session(i,"x",1)),Result.OK)
        self.assertEqual(log.add(Session(65,"x",1)),Result.FULL)
        self.assertEqual(log.totals(),(64,64))

    def test_json_atomicity(self):
        log=StudyLog();log.add(Session(2,"python",15))
        before=log.dumps()
        for bad in ('bad','[{"id":true,"topic":"a","minutes":5}]','[{"id":1,"topic":"a","minutes":0}]','[{"id":1,"topic":"a","minutes":2},{"id":1,"topic":"b","minutes":4}]'):
            self.assertEqual(log.load(bad),Result.INVALID)
            self.assertEqual(log.dumps(),before)
        clone=StudyLog()
        self.assertEqual(clone.load(before),Result.OK)
        self.assertEqual(clone.dumps(),before)
        clone.remove(2)
        self.assertEqual(log.totals(),(1,15))

def self_test()->bool:
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(StudyLogTests)
    result=unittest.TestResult();suite.run(result)
    return result.wasSuccessful()
''',
    'main.py': '''from model import StudyLog
from commands import execute
from tests_log import self_test
import sys

def main():
    log=StudyLog()
    while True:
        line=sys.stdin.readline(129)
        if not line:break
        if len(line)>128 or (len(line)==128 and not line.endswith("\\n")):
            # Drain the rest of an oversized record in bounded chunks.
            while line and not line.endswith("\\n"):
                line=sys.stdin.readline(129)
            print("INVALID");continue
        line=line.rstrip("\\r\\n")
        if line=="Q":break
        if line=="TEST":
            print("PASS" if self_test() else "FAIL");continue
        out=execute(log,line)
        if out is not None:print(out)

if __name__=="__main__":main()
''',
    'README.md': '''# Study log & analytics — Python mastery capstone

A bounded, offline reference program for learning modular Python. Rebuild it independently.

## Structure
model.py: frozen Session record, typed status enum, StudyLog dictionary, grouped totals and validated JSON round-trip.
commands.py: pure command parser, range validation and display.
tests_log.py: independent unittest suite including state-preservation and capacity.
main.py: bounded input loop and composition.

## Workshop
Choose Python study log, select main.py. Example:
A 1 python 30
A 2 dsa 20
A 3 python 10
G
T
R 2
T
TEST
Q

Expected:
OK
OK
OK
dsa 20
python 40
3 60
OK
2 40
PASS

A id topic minutes: add unique session (ID 1..999999, topic ASCII identifier 1..20, duration 1..600).
R id: remove record or MISSING. T: count and total minutes. G: sorted grouped report or EMPTY. JSON: deterministic JSON report. TEST: independent tests; Q exits. At most 64 records, 127 characters per command. The JSON loader is exercised by self-tests but is not exposed as a command. Data lives in memory per run; there is no persistent account or real personal data.

## Rubric (100)
20: immutable record model, typed statuses and private dictionary.
20: bounded parser and validation before mutation.
20: correct totals, grouped output and duplicate/missing behavior.
20: independent tests for boundaries, malformed input, capacity and atomic import.
20: module design, annotations, readability and clear limitations.
Aim for at least 85 and no known state-corruption defects. Export and run `python -m unittest tests_log.py` on a trusted local interpreter. Extend it with a reviewed persistence format and atomic file replacement, a CSV report and an external static checker; do not store sensitive student information in logs.
'''
}

CAPSTONES['dsa-route-planner'] = {
 'graph.py': '''"""Validated directed weighted graph and deterministic Dijkstra."""
import heapq

class Graph:
    def __init__(self, n):
        if type(n) is not int or not 1 <= n <= 100:
            raise ValueError("vertex count")
        self.n = n
        self.adj = [[] for _ in range(n)]
        self.edges = 0

    def vertex(self, u):
        if type(u) is not int or not 0 <= u < self.n:
            raise ValueError("vertex")
        return u

    def add(self, u, v, w):
        self.vertex(u); self.vertex(v)
        if type(w) is not int or not 0 <= w <= 1000:
            raise ValueError("weight")
        if self.edges >= 1000:
            raise ValueError("capacity")
        self.adj[u].append((v, w))
        self.edges += 1

    def shortest(self, source):
        self.vertex(source)
        dist = [None] * self.n
        prev = [None] * self.n
        dist[source] = 0
        heap = [(0, source)]
        while heap:
            cost, u = heapq.heappop(heap)
            if cost != dist[u]:
                continue
            for v,w in sorted(self.adj[u]):
                nd = cost + w
                if dist[v] is None or nd < dist[v]:
                    dist[v], prev[v] = nd, u
                    heapq.heappush(heap, (nd, v))
        return dist, prev

    def route(self, source, target):
        self.vertex(target)
        dist, prev = self.shortest(source)
        if dist[target] is None:
            return None
        path = []
        v = target
        while v is not None:
            path.append(v)
            v = prev[v]
        return dist[target], list(reversed(path))
''',
 'commands.py': '''"""Bounded terminal commands; validate before changing state."""
from graph import Graph

class Planner:
    def __init__(self):
        self.graph = None

    def dispatch(self, line):
        if len(line) > 128:
            return "INVALID"
        p = line.split()
        try:
            if len(p) == 2 and p[0] == "N":
                graph = Graph(int(p[1]))
                self.graph = graph
                return "OK"
            if self.graph is None:
                return "NO GRAPH"
            if len(p) == 4 and p[0] == "E":
                self.graph.add(*map(int, p[1:]))
                return "OK"
            if len(p) == 3 and p[0] == "R":
                route = self.graph.route(*map(int, p[1:]))
                if route is None:
                    return "UNREACHABLE"
                distance, path = route
                return f"{distance}: " + " ".join(map(str, path))
            if len(p) == 2 and p[0] == "D":
                dist, _ = self.graph.shortest(int(p[1]))
                return " ".join("INF" if x is None else str(x) for x in dist)
        except ValueError:
            return "INVALID"
        return "INVALID"
''',
 'tests_routes.py': '''"""Independent small-graph oracle and explicit boundary tests."""
import unittest
from graph import Graph
from commands import Planner

def bellman_reference(n, edges, source):
    d = [None] * n
    d[source] = 0
    for _ in range(n - 1):
        for u,v,w in edges:
            if d[u] is not None and (d[v] is None or d[u] + w < d[v]):
                d[v] = d[u] + w
    return d

class RouteTests(unittest.TestCase):
    def test_stale_and_tie(self):
        g = Graph(4)
        for e in ((0,3,9),(0,2,1),(0,1,1),(1,3,2),(2,3,2),(1,2,0)):
            g.add(*e)
        self.assertEqual(g.route(0,3),(3,[0,1,3]))
        self.assertEqual(g.route(3,0),None)
        self.assertEqual(g.route(0,0),(0,[0]))

    def test_validation(self):
        p = Planner()
        self.assertEqual(p.dispatch("R 0 0"),"NO GRAPH")
        self.assertEqual(p.dispatch("N 2"),"OK")
        self.assertEqual(p.dispatch("E 0 1 -1"),"INVALID")
        self.assertEqual(p.dispatch("E 0 2 7"),"INVALID")
        self.assertEqual(p.dispatch("N 0"),"INVALID")
        self.assertEqual(p.dispatch("D 0"),"0 INF")
        self.assertEqual(p.dispatch("E 0 1 3"),"OK")
        self.assertEqual(p.dispatch("R 0 1"),"3: 0 1")

    def test_capacity_and_parallel(self):
        g = Graph(2)
        for i in range(1000):
            g.add(0,1,10 if i else 0)
        with self.assertRaises(ValueError):
            g.add(0,1,1)
        self.assertEqual(g.edges,1000)
        self.assertEqual(g.route(0,1),(0,[0,1]))

    def test_exhaustive_small_oracle(self):
        candidates = [(u,v,(u+2*v)%4) for u in range(3) for v in range(3) if u != v]
        for mask in range(1 << len(candidates)):
            edges = [e for j,e in enumerate(candidates) if mask & (1<<j)]
            g = Graph(3)
            for e in edges:
                g.add(*e)
            for source in range(3):
                self.assertEqual(g.shortest(source)[0],bellman_reference(3,edges,source))
                for target in range(3):
                    route = g.route(source,target)
                    if route is None:
                        self.assertIsNone(bellman_reference(3,edges,source)[target])
                        continue
                    d,path = route
                    self.assertEqual(path[0],source)
                    self.assertEqual(path[-1],target)
                    self.assertEqual(len(path),len(set(path)))
                    self.assertEqual(d,sum(min(w for a,b,w in edges if a==u and b==v) for u,v in zip(path,path[1:])))
''',
 'main.py': '''"""Use one command per line. Q exits; TEST runs independent reference checks."""
import io
import sys
import unittest
from commands import Planner
from tests_routes import RouteTests

def main():
    planner = Planner()
    while True:
        line = sys.stdin.readline(130)
        if not line:
            break
        if len(line) == 130 and not line.endswith("\\n"):
            while line and not line.endswith("\\n"):
                line = sys.stdin.readline(130)
            print("INVALID")
            continue
        line = line.rstrip("\\r\\n")
        if line == "Q":
            break
        if line == "TEST":
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(RouteTests)
            result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
            print("PASS" if result.wasSuccessful() else "FAIL")
        else:
            print(planner.dispatch(line))

if __name__ == "__main__":
    main()
''',
 'README.md': '''# DSA route planner — mastery capstone
A trusted local synthetic directed graph demo, not live navigation. Select main.py in
My Workshop. Use N vertex-count, E from to weight, R from to, D source, TEST or Q.
N replaces the current graph only if valid. Vertices are 0..n-1, n=1..100, weights
0..1000, up to 1000 edges, each command at most 128 characters. Parallel edges allowed.

Example input:
N 4
E 0 1 2
E 1 3 3
E 0 3 10
R 0 3
D 0
Q

Expected output:
OK
OK
OK
OK
5: 0 1 3
0 2 INF 5

Algorithms: adjacency list, priority queue, Dijkstra, predecessor reconstruction.
Sorted neighbor pairs and (distance,vertex) heap provide deterministic ties; strict
relaxation prevents predecessor cycles even with zero-weight edges. A separate
Bellman–Ford oracle compares distances for all 64 possible three-node directed
edge subsets with fixed weights, and checks path endpoints/weight. This is bounded
testing, not a universal proof. Dijkstra with sorted adjacency costs
O(V + E log(E+1)) plus output; space O(V+E).

Milestones: rebuild the graph class from scratch; validate commands before mutation;
trace stale entries and disconnected vertices; compare Dijkstra against the oracle;
add labels or a multi-source query, and write new tests. Run TEST or select
tests_routes.py externally with python -m unittest tests_routes -v.
Rubric (100): public input validation 20, graph representation and invariants 20,
shortest path correctness and reconstruction 30, independent tests and complexity 20,
readability and documentation 10. Aim for 85+ with no known incorrect routes.
Self-assessed educational challenge, not a production or certification system.
'''
}

CAPSTONES['java-inventory'] = {
'Product.java': '''public record Product(int id, String name, int quantity, int cents) {
    public Product {
        if (id < 1 || id > 10000 || name == null || !name.matches("[A-Za-z0-9_-]{1,30}")
                || quantity < 0 || quantity > 10000 || cents < 0 || cents > 1_000_000) {
            throw new IllegalArgumentException("invalid product");
        }
    }
    public Product withQuantity(int q) { return new Product(id, name, q, cents); }
}
''',
'Inventory.java': '''import java.util.*;
public final class Inventory {
    private final NavigableMap<Integer, Product> products = new TreeMap<>();
    private long revenueCents;
    public boolean add(Product p) {
        Objects.requireNonNull(p);
        if (products.size() >= 100 || products.containsKey(p.id())) return false;
        products.put(p.id(), p);
        return true;
    }
    public boolean restock(int id, int qty) {
        Product p = products.get(id);
        if (p == null || qty <= 0 || qty > 10000 - p.quantity()) return false;
        products.put(id, p.withQuantity(p.quantity()+qty));
        return true;
    }
    public OptionalLong sell(int id, int qty) {
        Product p = products.get(id);
        if (p == null || qty <= 0 || qty > p.quantity()) return OptionalLong.empty();
        long total = (long)p.cents() * qty;
        // Strict overflow guard: calculate all changes before committing either.
        if (Long.MAX_VALUE - revenueCents < total) return OptionalLong.empty();
        Product next = p.withQuantity(p.quantity()-qty);
        products.put(id, next);
        revenueCents += total;
        return OptionalLong.of(total);
    }
    public List<Product> snapshot() { return List.copyOf(products.values()); }
    public long revenueCents() { return revenueCents; }
    public long stock() { return products.values().stream().mapToLong(Product::quantity).sum(); }
}
''',
'Commands.java': '''import java.util.*;
public final class Commands {
    private final Inventory inventory;
    public Commands(Inventory inventory) { this.inventory = Objects.requireNonNull(inventory); }
    public String dispatch(String line) {
        if (line.length() > 128 || line.isBlank()) return "INVALID";
        String[] a = line.trim().split("\\s+");
        try {
            return switch (a[0]) {
                case "A" -> a.length == 5 && inventory.add(new Product(
                    Integer.parseInt(a[1]), a[2], Integer.parseInt(a[3]), Integer.parseInt(a[4]))) ? "OK" : "INVALID";
                case "R" -> a.length == 3 && inventory.restock(Integer.parseInt(a[1]),Integer.parseInt(a[2])) ? "OK" : "INVALID";
                case "S" -> {
                    if (a.length != 3) yield "INVALID";
                    OptionalLong sale=inventory.sell(Integer.parseInt(a[1]), Integer.parseInt(a[2]));
                    yield sale.isPresent() ? "OK " + sale.getAsLong() : "INVALID";
                }
                case "T" -> a.length == 1 ? inventory.stock() + " " + inventory.revenueCents() : "INVALID";
                case "L" -> a.length == 1 ? list() : "INVALID";
                default -> "INVALID";
            };
        } catch (IllegalArgumentException e) { return "INVALID"; }
    }
    private String list() {
        List<Product> rows=inventory.snapshot();
        if (rows.isEmpty()) return "EMPTY";
        StringJoiner out=new StringJoiner("\\n");
        for (Product p: rows) out.add(p.id()+" "+p.name()+" "+p.quantity()+" "+p.cents());
        return out.toString();
    }
}
''',
'InventoryTests.java': '''import java.util.*;
public final class InventoryTests {
    private static void check(boolean b) { if (!b) throw new AssertionError("check failed"); }
    public static void run() {
        transitions(); validation(); capacity(); boundaries();
    }
    static void transitions() {
        Inventory i=new Inventory();
        check(i.add(new Product(2,"pen",5,150)));
        check(i.add(new Product(1,"book",3,500)));
        check(!i.add(new Product(1,"duplicate",1,1)));
        check(i.snapshot().get(0).id()==1);
        List<Product> before=i.snapshot();
        check(i.sell(2,7).isEmpty());
        check(i.snapshot().equals(before)&&i.revenueCents()==0);
        check(i.sell(2,2).orElseThrow()==300);
        check(i.stock()==6&&i.revenueCents()==300);
        check(i.restock(2,2)&&i.stock()==8);
        check(before.get(1).quantity()==5);
        try { before.clear(); throw new AssertionError("mutable snapshot"); }
        catch(UnsupportedOperationException expected) {}
    }
    static void validation() {
        Commands c=new Commands(new Inventory());
        check(c.dispatch("A 0 x 2 50").equals("INVALID"));
        check(c.dispatch("A 1 bad! 2 50").equals("INVALID"));
        check(c.dispatch("A 1 x -1 50").equals("INVALID"));
        check(c.dispatch("A 1 x 1 1000001").equals("INVALID"));
        check(c.dispatch("A 1 x 5 50").equals("OK"));
        check(c.dispatch("S 1 -1").equals("INVALID"));
        check(c.dispatch("S 9 1").equals("INVALID"));
        check(c.dispatch("T").equals("5 0"));
        check(c.dispatch("S 1 5").equals("OK 250"));
        check(c.dispatch("L").equals("1 x 0 50"));
        check(c.dispatch("R 1 2").equals("OK"));
        check(c.dispatch("T").equals("2 250"));
    }
    static void capacity() {
        Inventory i=new Inventory();
        for(int k=1;k<=100;k++)check(i.add(new Product(k,"p",0,0)));
        check(!i.add(new Product(101,"p",0,0)));
        check(i.snapshot().size()==100);
    }
    static void boundaries() {
        Inventory i=new Inventory();
        check(i.add(new Product(1,"max",10000,1000000)));
        check(!i.restock(1,1));
        check(i.sell(1,10000).orElseThrow()==10_000_000_000L);
        check(i.stock()==0&&i.revenueCents()==10_000_000_000L);
        check(i.sell(1,1).isEmpty());
        check(i.restock(1,10000));
        check(i.sell(1,10000).orElseThrow()==10_000_000_000L);
        check(i.revenueCents()==20_000_000_000L);
    }
    public static void main(String[] args) {
        run();
        System.out.println("PASS");
    }
}
''',
'Main.java': '''import java.util.*;
public class Main {
    public static void main(String[] args) {
        Commands c = new Commands(new Inventory());
        try (Scanner s = new Scanner(System.in)) {
            while (s.hasNextLine()) {
                String line=s.nextLine();
                if (line.equals("Q")) break;
                if (line.equals("TEST")) {
                    try {
                        InventoryTests.run();
                        System.out.println("PASS");
                    } catch (AssertionError e) { System.out.println("FAIL"); }
                } else System.out.println(c.dispatch(line));
            }
        }
    }
}
''',
'README.md': '''# Java inventory service — mastery capstone
A local in-memory educational domain service in Java 21. Select root Main.java
in My Workshop (isolated Java compiler), or export reviewed source, compile
javac -proc:none *.java and run java Main in a trusted JDK environment.
There are no database writes, external dependencies, user accounts or real orders.
Each line is at most 128 characters. IDs 1..10000; at most 100 products; quantities
0..10000; unit price in integer cents 0..1000000. Product names: 1..30 ASCII word,
dash or underscore characters. Commands:
A id name quantity cents (add)
R id quantity (restock positive amount)
S id quantity (sell positive amount and print OK sale_cents)
L (list sorted by ID, or EMPTY)
T (print stock count and revenue cents)
TEST (run explicit domain checks without changing current state)
Q (quit)

Example:
A 2 pen 5 150
A 1 book 3 500
S 2 2
T
L
Q

Output:
OK
OK
OK 300
6 300
1 book 3 500
2 pen 3 150

Inventory owns the TreeMap; Product is an immutable record; snapshots are immutable.
Validation precedes change, sales use long cents, and invalid/duplicate operations
leave state unchanged. The demo is single-threaded, in-memory and not a production
transactional service. Run TEST, or java InventoryTests after trusted external
compilation. The four checks cover transitions, validation, capacity, and price/stock
boundaries. Extend by adding product search, immutable order history, discount strategy,
or reviewed persistence and independent tests. Self-assess: validation 20, state
invariants 25, correct sales/report 25, independent tests 20, modularity and clarity
10. Target at least 85 without known state-corruption bugs.
'''
}

def campus_page(title,active,body):
    links = ' '.join('<a href="'+path+'"'+(' aria-current="page"' if active==path else '')+'>'+name+'</a>' for path,name in [('index.html','Overview'),('schedule.html','Schedule')])
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | Campus Code Day</title>
  <link rel="stylesheet" href="site.css">
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header><strong>Code Day / 01</strong><nav aria-label="Event">{links}</nav></header>
<main id="content">
{body}
</main>
<footer>Computing club · Student centre · Free entry</footer>
</body>
</html>
'''

CAPSTONES['html-campus']={
'index.html':campus_page('Overview','index.html','''  <p class="stamp">16 January · Room 204</p>
  <h1>Campus Code Day</h1>
  <p>Bring an idea. Leave with a page you can share.</p>
  <a class="cta" href="schedule.html#sessions">Explore the sessions →</a>
  <article>
    <h2>Java lab</h2>
    <p>At <time datetime="10:00">10 am</time> we will build a tiny inventory tracker in pairs. Bring a laptop or join a partner.</p>
  </article>
  <details><summary>Can I attend without coding experience?</summary>
    <p>Yes. Start with the HTML session. A mentor will help you open a text editor and create your first document.</p>
  </details>'''),
'schedule.html':campus_page('Schedule','schedule.html','''  <p class="stamp">16 January · Room 204</p>
  <h1>Schedule</h1>
  <table id="sessions">
    <caption>Morning sessions in local time</caption>
    <thead><tr><th scope="col">Start</th><th scope="col">Session</th><th scope="col">Level</th></tr></thead>
    <tbody>
      <tr><th scope="row"><time datetime="09:00">9 am</time></th><td>HTML</td><td>First steps</td></tr>
      <tr><th scope="row"><time datetime="10:00">10 am</time></th><td>Java lab</td><td>Intermediate</td></tr>
    </tbody>
  </table>
  <h2>Plan your morning</h2>
  <p>Practice only. Your choice stays on this page and reserves no seat.</p>
  <form>
    <fieldset><legend>Pick a session</legend>
      <input type="radio" id="web" name="session" value="html"><label for="web">HTML</label>
      <input type="radio" id="java" name="session" value="java"><label for="java">Java lab</label>
    </fieldset>
    <button type="reset">Clear choice</button>
  </form>
  <a href="index.html">Back to overview</a>'''),
'site.css':'''*{box-sizing:border-box}
body{margin:auto;max-width:54rem;padding:0 5%;background:#fbf7ee;color:#192b3d;font:1.1rem/1.6 system-ui,sans-serif}
header,nav{display:flex;align-items:center;gap:1rem;flex-wrap:wrap}
header{justify-content:space-between;padding:1.4rem 0;border-bottom:2px solid}
main{padding:2rem 0}
a{color:#095855;text-underline-offset:.25em}
[aria-current]{font-weight:bold;text-decoration-thickness:.18em}
.skip{position:absolute;top:-8rem}.skip:focus{top:0;background:white;padding:.5rem}
:focus-visible{outline:3px solid #b13c10;outline-offset:4px}
h1{font-size:clamp(2.2rem,8vw,5rem);letter-spacing:-.055em;line-height:1;margin:.25em 0}
.stamp,caption{font-weight:bold;color:#994218;text-align:left}
.cta,button{background:#095855;color:white;display:inline-block;padding:.7rem 1rem;border:0;border-radius:.4rem;font:inherit;cursor:pointer}
article,form{background:white;padding:1.25rem;margin:2rem 0;border-left:.4rem solid #f69b63}
h2{margin-top:0}summary{cursor:pointer;font-weight:bold}
table{width:100%;border-collapse:collapse;overflow-wrap:anywhere;table-layout:fixed}
th,td{padding:.5rem .2rem;text-align:left;border-bottom:1px solid #84918f}
fieldset{min-width:0;margin:0 0 1rem}label{margin-right:1rem}
footer{border-top:2px solid;padding:1rem 0}
''',
'README.md':'''# Campus Code Day
Export and extract all files together. Open index.html offline. Compare this worked example with your independent build.
1. Tab to the skip link and activate it. The next link should take you to the schedule table.
2. Navigate by headings, then read the table with a screen reader. Check the time and column for each cell.
3. Click each label. Use arrow keys to switch sessions. Clear the choice. No booking is sent.
4. Follow both return links and expand the FAQ using the keyboard. Zoom to 200% and check that no content disappears.
5. Add a third session to the schedule and controls. Test unique IDs and write down the before and after results.
'''}

def threadly(stylesheet):
    cards=''
    for slug,name,fabric,fit,color,price in [
        ('dune','Dune','Cotton poplin','Relaxed','#b85632',899),
        ('tide','Tide','Linen blend','Regular','#215d65',1199),
        ('fern','Fern','Cotton jersey','Oversized','#677845',999)]:
        cards+=f'''
      <article class="card">
        <svg viewBox="0 0 260 210" width="260" height="210" role="img" aria-label="{name} short-sleeve T-shirt" xmlns="http://www.w3.org/2000/svg">
          <rect width="260" height="210" fill="#ede8de"></rect>
          <path fill="{color}" d="M104 24Q130 48 156 24L191 37 227 85 194 109 178 88V185H82V88L66 109 33 85 69 37Z"></path>
          <path fill="none" stroke="#fff" stroke-opacity=".55" d="M98 27Q130 63 162 27M83 177H177M139 71h26v25l-13 6-13-6Z"></path>
        </svg>
        <h3>{name}</h3>
        <p>{fabric} · {fit} fit</p>
        <strong>₹{price}</strong>
        <a href="#sizes">Find my size for {name}</a>
      </article>'''
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>THREADLY · The everyday collection</title>
  <link rel="stylesheet" href="{stylesheet}">
</head>
<body>
<a class="skip" href="#main">Skip to collection</a>
<header><strong>THREADLY</strong><nav aria-label="Store"><a href="#collection">Collection</a><a href="#sizes">Size guide</a></nav></header>
<main id="main">
  <p class="label">01 / Everyday tees</p>
  <h1>Find your fit.</h1>
  <p>Compare the fabric, check the cut and measure a tee you already love.</p>
  <section id="collection">
    <h2>Three everyday cuts</h2>
    <div class="products">{cards}
    </div>
  </section>
  <section id="sizes">
    <h2>Size guide</h2>
    <p>Measure your chest around the fullest part. Choose a size by body measurement. The cut determines the extra room in the garment.</p>
    <table>
      <caption>Body measurements in centimetres</caption>
      <thead><tr><th scope="col">Size</th><th scope="col">Chest</th></tr></thead>
      <tbody><tr><th scope="row">S</th><td>86–91</td></tr><tr><th scope="row">M</th><td>92–97</td></tr><tr><th scope="row">L</th><td>98–103</td></tr></tbody>
    </table>
    <details><summary>Between sizes?</summary><p>For a roomier fit choose the larger size. Oversized styles already add extra room.</p></details>
  </section>
</main>
<footer>THREADLY · Practice catalog · Sample measurements and prices</footer>
</body>
</html>
'''

CAPSTONES['css-threadly']={
'index.html':threadly('site.css'),
'starter.html':threadly('practice.css'),
'practice.css':'''/* Make a single column work first. Then add responsive tracks,
focus styles, long text handling and a print layout. */
*{box-sizing:border-box}
svg{max-width:100%;height:auto}
''',
'site.css':'''*{box-sizing:border-box}
:root{--ink:#173d37;--paper:#faf8f2;--line:#b6c6bd;--accent:#913d21}
body{margin:auto;max-width:74rem;background:var(--paper);color:var(--ink);padding:0 5%;font-family:system-ui, sans-serif;line-height:1.55;overflow-wrap:anywhere}
header, nav{display:flex;flex-wrap:wrap;align-items:center;gap:1rem}
header{justify-content:space-between;padding-block:1.4rem;border-bottom:1px solid var(--line)}
header strong{letter-spacing:0.15em}
a{color:var(--ink);text-underline-offset:0.25em;display:inline-block;padding-block:0.6rem}
a:hover{color:var(--accent)}
.skip{position:absolute;top:-10rem;background:white}
.skip:focus{top:0}
:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.label{margin-top:3rem;color:var(--accent);font-weight:700}
h1{margin:0;font-family:Georgia, serif;font-size:clamp(2.6rem, 1rem + 8vw, 7rem);line-height:1.05;letter-spacing:-0.045em}
section{margin-block:3rem}
.products{display:grid;gap:1.25rem;grid-template-columns:repeat(auto-fit, minmax(min(100%, 16rem), 1fr))}
.card{display:flex;flex-direction:column;min-width:0;background:white;border:1px solid var(--line);border-radius:0.8rem;padding:1rem}
svg{display:block;width:100%;height:auto;border-radius:0.4rem}
h3{font-size:1.5rem;margin:0.7rem 0 0}
.card p{margin:0 0 1rem}
.card strong{margin-top:auto;margin-bottom:0.6rem}
.card a{background:var(--ink);color:white;text-align:center;border-radius:0.4rem;padding:0.8rem}
.card a:hover{background:var(--accent)}
@media (prefers-reduced-motion: no-preference){.card a{transition:background-color 180ms ease}}
#sizes{max-width:42rem}
table{width:100%;border-collapse:collapse}
caption, th, td{text-align:left;padding:0.6rem;border-bottom:1px solid var(--line)}
summary{cursor:pointer;font-weight:700;padding-block:1rem}
footer{border-top:1px solid var(--line);padding-block:2rem}
@media print{body{background:white;color:black}nav, .skip, .card a{display:none}.products{display:block}.card{break-inside:avoid}svg{width:9rem}}
''',
'README.md':'''# THREADLY · independent CSS project
Export and extract the ZIP. Open starter.html and edit practice.css. Refresh after each change. Leave site.css closed until you have a working design. Open index.html for a worked comparison. All illustrations are inline. This is an offline practice catalog.

## Acceptance checks
1. At 320px every fabric, fit, price and size link remains readable without sideways page scrolling.
2. At 1280px all three cards share a row. Double a product name and confirm the actions still align.
3. Navigate with Tab and Enter. Test skip navigation, every size link, visible focus and the expandable advice.
4. Zoom to 200%, try reduced motion and check print preview. Record the browser and any failures.
5. Add a fourth item and explain your minimum track width, the auto margin and one cascade decision. Repeat after a week without the reference.
'''}

def threadly_cart_page(script):
    page=threadly('site.css').replace('The everyday collection','Cart studio').replace('</nav>','<a href="#cart">Bag (<span id="count">0</span>)</a></nav>')
    for sku,name in [('dune','Dune'),('tide','Tide'),('fern','Fern')]:
        link=f'<a href="#sizes">Find my size for {name}</a>'
        page=page.replace(link,f'''<form data-sku="{sku}">
          <label>Size for {name}
            <select name="size"><option>S</option><option selected>M</option><option>L</option></select>
          </label>
          <button type="submit">Add {name} to bag</button>
        </form>
        <a href="#sizes">Size guide</a>''')
    return page.replace('<section id="sizes">','''<section id="cart">
    <h2>Your bag</h2>
    <p>Free delivery from ₹1,500. Up to five per style and size.</p>
    <p id="notice" role="status"></p>
    <ul id="lines"></ul>
    <p id="summary" aria-live="polite"></p>
    <button id="clear" type="button">Clear bag</button>
    <p id="memory"></p>
    <small>Practice only. No payment or order is sent.</small>
  </section>
  <section id="sizes">''').replace('</body>',f'<script src="{script}"></script>\n<script src="view.js"></script>\n</body>')

CAPSTONES['js-threadly']={
'index.html':threadly_cart_page('cart.js'),
'starter.html':threadly_cart_page('practice.js'),
'site.css':CAPSTONES['css-threadly']['site.css']+'''
button, select{font:inherit;color:inherit;border:1px solid var(--ink);border-radius:.4rem;padding:.6rem;background:white}
button{cursor:pointer;background:var(--ink);color:white}
button:hover{background:var(--accent)}
button:disabled{opacity:.6;cursor:default}
button:focus-visible,select:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.card form{display:grid;gap:.75rem;margin:1rem 0}
.card a{background:white;color:var(--ink);text-decoration:underline}
.card a:hover{color:white}
#cart{background:white;border:1px solid var(--line);padding:1rem;border-radius:1rem}
#lines{list-style:none;padding:0}
#lines li{display:flex;align-items:center;gap:.6rem;flex-wrap:wrap;padding-block:.75rem;border-bottom:1px solid var(--line)}
#lines span{flex:1 1 14rem}
#summary{font-weight:bold}
#memory{font-size:.9rem}
@media print{button,form{display:none}}
''',
'cart.js':''' "use strict";
const Cart = (() => {
  const prices = {dune:89900, tide:119900, fern:99900};
  const valid = (sku,size) => typeof sku==="string" &&
    Object.hasOwn(prices,sku) && ["S","M","L"].includes(size);

  function change(rows,sku,size,delta) {
    if (!valid(sku,size) || !Number.isInteger(delta)) return rows;
    const line = rows.find(r => r.sku===sku && r.size===size);
    const qty = (line?.qty ?? 0) + delta;
    if (qty<0 || qty>5 || delta===0) return rows;
    if (!line) return [...rows,{sku,size,qty}];
    if (qty===0) return rows.filter(r => r!==line);
    return rows.map(r => r===line ? {...r,qty} : r);
  }

  function totals(rows) {
    const subtotal = rows.reduce((sum,r) => sum + prices[r.sku]*r.qty,0);
    const delivery = subtotal>0 && subtotal<150000 ? 5000 : 0;
    return [subtotal,delivery,subtotal+delivery];
  }

  function restore(text) {
    try {
      const saved = JSON.parse(text);
      if (saved?.v!==1 || !Array.isArray(saved.rows) || saved.rows.length>9) return [];
      const seen = new Set(), output=[];
      for (const {sku,size,qty} of saved.rows) {
        const key = sku+":"+size;
        if (!valid(sku,size) || !Number.isInteger(qty) || qty<1 || qty>5 || seen.has(key)) return [];
        seen.add(key);
        output.push({sku,size,qty});
      }
      return output;
    } catch { return []; }
  }
  return {change,totals,restore};
})();
if (typeof module!=="undefined") module.exports=Cart;
''',
'practice.js':''' "use strict";
// Edit this file. Open starter.html or run node main.js practice.
const Cart = {
  change(rows,sku,size,delta) {
    // Return a new list for a valid update. Preserve rows on rejection.
    return rows;
  },
  totals(rows) {
    // Return [subtotal,delivery,total] in paise.
    return [0,0,0];
  },
  restore(text) {
    // Validate a v1 JSON document before accepting any rows.
    return [];
  }
};
if (typeof module!=="undefined") module.exports=Cart;
''',
'view.js':''' "use strict";
const byId = id => document.getElementById(id);
const storageKey = "codequest.threadly.v1";
const money = n => "₹"+(n/100).toFixed(2);
let rows=[];
function storageWarning(){
  byId("memory").textContent="Storage unavailable. Your changes may only last until you close this page.";
}
try { rows=Cart.restore(localStorage.getItem(storageKey)); }
catch { storageWarning(); }

function render() {
  const lines=byId("lines");
  lines.replaceChildren();
  for (const {sku,size,qty} of rows) {
    const li=document.createElement("li");
    const label=document.createElement("span");
    label.textContent=sku.toUpperCase()+" / "+size+" × "+qty;
    li.append(label);
    for (const [text,delta] of [["−",-1],["+",1],["Remove",-qty]]) {
      const b=document.createElement("button");
      b.type="button";
      b.textContent=text;
      const action=text==="+"?"Increase":text==="−"?"Decrease":"Remove";
      b.setAttribute("aria-label",action+" "+sku+" "+size);
      b.dataset.id=sku+"-"+size+"-"+action;
      Object.assign(b.dataset,{sku,size,delta:String(delta)});
      li.append(b);
    }
    lines.append(li);
  }
  const [sub,fee,total]=Cart.totals(rows);
  byId("count").textContent=rows.reduce((n,r)=>n+r.qty,0);
  byId("summary").textContent=rows.length ?
    "Items "+money(sub)+" · Delivery "+money(fee)+" · Total "+money(total) : "Your bag is empty.";
  byId("clear").disabled=!rows.length;
}
function commit(next,focusId) {
  if (next===rows) {
    byId("notice").textContent="No change. Check the limit of five per style and size.";
    return;
  }
  rows=next;
  byId("notice").textContent="Bag updated.";
  try { localStorage.setItem(storageKey,JSON.stringify({v:1,rows})); }
  catch { storageWarning(); }
  render();
  if (focusId) {
    const buttons=[...byId("lines").querySelectorAll("button")];
    (buttons.find(b=>b.dataset.id===focusId) ?? buttons[0] ?? document.querySelector("form button")).focus();
  }
}
for (const form of document.querySelectorAll("form[data-sku]")) {
  form.addEventListener("submit",event=>{
    event.preventDefault();
    commit(Cart.change(rows,form.dataset.sku,new FormData(form).get("size"),1));
  });
}
byId("lines").addEventListener("click",event=>{
  const b=event.target.closest("button[data-delta]");
  if (!b || !byId("lines").contains(b)) return;
  const {sku,size,delta,id}=b.dataset;
  commit(Cart.change(rows,sku,size,Number(delta)),id);
});
byId("clear").addEventListener("click",()=>commit([],"clear"));
render();
''',
'main.js':''' "use strict";
const assert=require("node:assert/strict");
const {change,totals,restore}=require(process.argv[2]==="practice"?"./practice.js":"./cart.js");
const one=change([],"dune","M",1);
assert.deepEqual(one,[{sku:"dune",size:"M",qty:1}]);
const two=change(one,"dune","M",1);
assert.deepEqual(totals([]),[0,0,0]);
assert.deepEqual(totals(one),[89900,5000,94900]);
assert.deepEqual(totals(two),[179800,0,179800]);
assert.equal(one[0].qty,1);
const sizes=change(one,"dune","L",1);
assert.equal(sizes.length,2);
assert.deepEqual(change(sizes,"dune","L",-1),one);
assert.deepEqual(change(one,"dune","M",-1),[]);
assert.equal(change(one,"dune","M",4)[0].qty,5);
for (const d of [5,-2,0,1.5]) assert.equal(change(one,"dune","M",d),one);
assert.equal(change(one,"bad","M",1),one);
assert.equal(change(one,"tide","XL",1),one);
assert.deepEqual(totals(change(one,"fern","S",1)),[189800,0,189800]);
const save=rows=>JSON.stringify({v:1,rows});
assert.deepEqual(restore(save(sizes)),sizes);
assert.deepEqual(restore(save([{...one[0],price:0}])),one);
for(const text of ["bad","null",'{"v":2,"rows":[]}',save([...one,...one]),save([null]),save([{...one[0],qty:6}]),save([{...one[0],sku:"bad"}])]) {
  assert.deepEqual(restore(text),[]);
}
console.log("PASS");
''',
'README.md':'''# THREADLY cart studio

Extract all files into the same folder. Open starter.html and edit practice.js. The starter deliberately leaves the bag empty until you implement it. Open index.html to see the reference version. Both pages share a local practice storage key when the browser allows it. Clear the bag before switching versions. There are no orders, payments or network calls.

## Build from the contract

- change(rows, sku, size, delta) takes an array of {sku,size,qty} objects. Keep separate rows for each size S, M or L. Accept integer changes that leave 0 to 5 items. Remove a row at zero. Append new rows in selection order. Return the original array for invalid or zero changes. Keep earlier states intact.
- totals(rows) returns [subtotal,delivery,total] in paise. Dune costs 89900, Tide 119900 and Fern 99900. Charge 5000 once for positive subtotals below 150000. An empty bag costs zero.
- restore(text) reads {"v":1,"rows":[{"sku":"dune","size":"M","qty":1}]}. Accept only known lowercase styles, valid sizes and integer quantities 1 to 5. Reject duplicate pairs and malformed saves by returning []. Discard any extra fields including prices.

## Verify

Run node main.js practice in the extracted folder. A failure before implementing practice.js is expected. Run node main.js or select main.js inside Workshop to test cart.js. To check the practice file in Workshop, change the require line in a copy of main.js to require("./practice.js").

In a browser add Dune M and check ₹949 including delivery. Add Dune L and check ₹1798 with free delivery. Refresh when storage is permitted. Increase M to five, attempt a sixth, then remove L. Check the keyboard focus and live total. Clear the bag. If local file storage is unavailable, try the same page from a local static server.

Finally rebuild view.js in a copy using only the markup and the contract. Add a filter without destroying the bag. Record failures and fixes in a short test log.
'''}

CAPSTONES['ts-inventory']={
'model.ts':'''export const sizes = ["S","M","L"] as const;
export type Size = typeof sizes[number];
export type Stock = Readonly<Record<Size,number>>;
export type Command = Readonly<{id:string; size:Size; delta:number}>;
export type Status = "accepted" | "invalid" | "duplicate" | "limit";
export interface State {
  readonly stock: Stock;
  readonly seen: ReadonlySet<string>;
}
export function initial():State {
  return {stock:{S:0,M:0,L:0}, seen:new Set<string>()};
}
export type Step = (state:State, input:unknown) => [State,Status];
''',
'ledger.ts':'''import type {Command,Size,State,Step} from "./model";

function isSize(v:unknown):v is Size {
  return v==="S" || v==="M" || v==="L";
}
function decode(input:unknown):Command|null {
  if (!input || typeof input!=="object" || Array.isArray(input)) return null;
  if (!("id" in input && "size" in input && "delta" in input)) return null;
  const {id,size,delta}=input;
  if (typeof id!=="string" || !id.trim() || !isSize(size)) return null;
  if (typeof delta!=="number" || !Number.isSafeInteger(delta) || delta===0) return null;
  return {id:id.trim(),size,delta};
}
export const step:Step=(state,input)=>{
  const cmd=decode(input);
  if (!cmd) return [state,"invalid"];
  if (state.seen.has(cmd.id)) return [state,"duplicate"];
  const qty=state.stock[cmd.size]+cmd.delta;
  if (qty<0 || qty>5) return [state,"limit"];
  const next:State={
    stock:{...state.stock,[cmd.size]:qty},
    seen:new Set(state.seen).add(cmd.id)
  };
  return [next,"accepted"];
};
''',
'practice.ts':'''import type {Step} from "./model";
// Implement the contract from README.md. Keep the old state intact.
export const step:Step=(state,input)=>{
  return [state,"invalid"];
};
''',
'checks.ts':'''import {initial} from "./model";
import type {Step,Status} from "./model";

export function verify(step:Step):void {
  let state=initial();
  function check(raw:unknown,expected:Status,stock:number[]){
    const previous=state;
    const before=JSON.stringify([previous.stock,[...previous.seen]]);
    const [next,status]=step(state,raw);
    if (status!==expected) throw Error("Expected "+expected+" but got "+status);
    if (JSON.stringify([previous.stock,[...previous.seen]])!==before)
      throw Error("Original state changed");
    if (status!=="accepted" && next!==previous) throw Error("Rejection replaced state");
    const {S,M,L}=next.stock;
    if (JSON.stringify([S,M,L])!==JSON.stringify(stock)) throw Error("Check stock after "+JSON.stringify(raw));
    state=next;
  }
  for (const value of [null,[],{},true,{id:" ",size:"S",delta:2},
      {id:"a",size:"XL",delta:1},{id:"a",size:"S",delta:"2"},
      {id:"a",size:"S",delta:0},{id:"a",size:"S",delta:1.5}])
    check(value,"invalid",[0,0,0]);
  check({id:"a",size:"M",delta:5},"accepted",[0,5,0]);
  check({id:" a ",size:"S",delta:1},"duplicate",[0,5,0]);
  check({id:"b",size:"M",delta:1},"limit",[0,5,0]);
  check({id:"b",size:"M",delta:-5},"accepted",[0,0,0]);
  check({id:"c",size:"L",delta:-1},"limit",[0,0,0]);
  check({id:"c",size:"L",delta:2},"accepted",[0,0,2]);
  check({id:"d",size:"S",delta:3},"accepted",[3,0,2]);
  check({id:"d",size:"S",delta:3},"duplicate",[3,0,2]);
}
''',
'main.ts':'''import {step} from "./ledger";
import {initial} from "./model";
import {verify} from "./checks";

// To test your implementation change "./ledger" above to "./practice".
const text:string=require("fs").readFileSync(0,"utf8").trim();
if (!text) {
  verify(step);
  console.log("PASS");
} else {
  let state=initial();
  for (const line of text.split(/\\r?\\n/)) {
    let raw:unknown;
    try { raw=JSON.parse(line); } catch { raw=null; }
    const [next,status]=step(state,raw);
    state=next;
    console.log(status,state.stock.S,state.stock.M,state.stock.L);
  }
}
''',
'globals.d.ts':'''declare function require(name:"fs"):{readFileSync(fd:0,format:"utf8"):string};
declare const console:{log(...args:unknown[]):void};
''',
'tsconfig.json':'''{"compilerOptions":{"strict":true,"skipLibCheck":true,"target":"ES2020","module":"commonjs","lib":["ES2020"],"noEmitOnError":true,"outDir":"out"},"include":["*.ts"]}
''',
'sample.txt':'''{"id":"r1","size":"M","delta":3}
{"id":"r1","size":"M","delta":3}
{"id":"r2","size":"M","delta":-4}
{"id":"r2","size":"L","delta":1}
''',
'README.md':'''# THREADLY · typed inventory

A single style has three independent stock levels. This is a terminal project. In CodeQuest Workshop choose main.ts and run with empty input to check the reference. For local use install Node and TypeScript 5.9, extract the folder and run tsc -p . followed by node out/main.js < sample.txt in a POSIX shell. To run checks use node out/main.js < /dev/null or send end of input.

## Build independently

Read model.ts and checks.ts. Change the import in main.ts from ./ledger to ./practice. Implement practice.ts and run with empty input until PASS. The untouched starter should fail. Compare ledger.ts only afterwards.

1. Receive unknown input. Accept an object with a trimmed nonempty string ID, size S, M or L and a nonzero safe integer delta. Ignore extra fields. Reject malformed records as invalid.
2. If the normalized ID has already succeeded, return duplicate. Stock must remain in 0 through 5 per size. Reject an out-of-range result as limit. Rejected IDs can be retried.
3. Construct fresh stock and a fresh set for accepted changes. Preserve the original object on rejection. Never mutate historical records.
4. Check sample.txt. Expected lines are accepted 0 3 0, duplicate 0 3 0, limit 0 3 0 and accepted 0 3 1. Each run starts empty.
5. Add tests for malformed lines, whitespace IDs and independent sizes. Extend the model to multiple styles without mixing quantities. Explain how you would persist events and balances together.
'''}

CAPSTONES['sql-threadly']={'schema.sql': 'CREATE TABLE students(name TEXT,score INTEGER,team TEXT);\n'
               'CREATE TABLE customers(id INTEGER PRIMARY KEY,name TEXT NOT NULL,city TEXT,referrer INTEGER '
               'REFERENCES customers);\n'
               'CREATE TABLE products(id INTEGER PRIMARY KEY,name TEXT NOT NULL,category TEXT,price INTEGER '
               'CHECK(price>=0),stock INTEGER CHECK(stock>=0));\n'
               'CREATE TABLE orders(id INTEGER PRIMARY KEY,customer_id INTEGER REFERENCES customers,day TEXT NOT '
               'NULL,status TEXT NOT NULL);\n'
               'CREATE TABLE items(order_id INTEGER REFERENCES orders,product_id INTEGER REFERENCES products,qty '
               'INTEGER CHECK(qty>0),unit_price INTEGER CHECK(unit_price>=0),PRIMARY KEY(order_id,product_id));\n'
               'CREATE TABLE returns(order_id INTEGER,product_id INTEGER,qty INTEGER CHECK(qty>0),PRIMARY '
               'KEY(order_id,product_id),FOREIGN KEY(order_id,product_id) REFERENCES items);\n'
               'CREATE TABLE inventory(sku TEXT PRIMARY KEY NOT NULL,qty INTEGER NOT NULL '
               "CHECK(typeof(qty)='integer' AND qty BETWEEN 0 AND 100));\n",
 'dataA.sql': 'INSERT INTO "students" VALUES(\'Asha\',80,\'red\');\n'
              'INSERT INTO "students" VALUES(\'Dev\',65,\'blue\');\n'
              'INSERT INTO "students" VALUES(\'Mira\',95,\'red\');\n'
              'INSERT INTO "students" VALUES(\'Ravi\',70,\'blue\');\n'
              'INSERT INTO "customers" VALUES(1,\'Asha\',\'Delhi\',NULL);\n'
              'INSERT INTO "customers" VALUES(2,\'Dev\',\'Ambala\',1);\n'
              'INSERT INTO "customers" VALUES(3,\'Mira\',\'Delhi\',1);\n'
              'INSERT INTO "customers" VALUES(4,\'Ravi\',NULL,2);\n'
              'INSERT INTO "customers" VALUES(5,\'Noor\',\'Pune\',NULL);\n'
              'INSERT INTO "products" VALUES(1,\'Dune\',\'tee\',899,6);\n'
              'INSERT INTO "products" VALUES(2,\'Tide\',\'tee\',1199,0);\n'
              'INSERT INTO "products" VALUES(3,\'Fern\',\'tee\',999,3);\n'
              'INSERT INTO "products" VALUES(4,\'Loom\',\'bag\',499,8);\n'
              'INSERT INTO "products" VALUES(5,\'Pearl\',\'cap\',499,2);\n'
              'INSERT INTO "products" VALUES(6,\'Reed\',\'bag\',799,0);\n'
              'INSERT INTO "orders" VALUES(11,1,\'2026-01-02\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(12,2,\'2026-01-03\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(13,1,\'2026-01-11\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(14,3,\'2026-02-01\',\'cancelled\');\n'
              'INSERT INTO "orders" VALUES(15,4,\'2026-02-03\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(16,2,\'2026-02-03\',\'pending\');\n'
              'INSERT INTO "items" VALUES(11,1,2,850);\n'
              'INSERT INTO "items" VALUES(11,4,1,499);\n'
              'INSERT INTO "items" VALUES(12,2,1,1199);\n'
              'INSERT INTO "items" VALUES(13,3,1,999);\n'
              'INSERT INTO "items" VALUES(13,1,1,899);\n'
              'INSERT INTO "items" VALUES(14,5,2,499);\n'
              'INSERT INTO "items" VALUES(15,4,3,450);\n'
              'INSERT INTO "items" VALUES(16,3,1,999);\n'
              'INSERT INTO "returns" VALUES(11,1,1);\n'
              'INSERT INTO "returns" VALUES(15,4,1);\n'
              'INSERT INTO "inventory" VALUES(\'S\',2);\n'
              'INSERT INTO "inventory" VALUES(\'M\',5);\n'
              'INSERT INTO "inventory" VALUES(\'L\',0);\n',
 'dataB.sql': 'INSERT INTO "students" VALUES(\'Asha\',78,\'blue\');\n'
              'INSERT INTO "students" VALUES(\'Ira\',100,\'green\');\n'
              'INSERT INTO "students" VALUES(\'Raj\',80,\'green\');\n'
              'INSERT INTO "students" VALUES(\'Dev\',20,\'red\');\n'
              'INSERT INTO "customers" VALUES(1,\'Asha\',\'Delhi\',NULL);\n'
              'INSERT INTO "customers" VALUES(2,\'Dev\',\'Ambala\',1);\n'
              'INSERT INTO "customers" VALUES(3,\'Mira\',\'Delhi\',1);\n'
              'INSERT INTO "customers" VALUES(4,\'Ravi\',NULL,2);\n'
              'INSERT INTO "customers" VALUES(5,\'Noor\',\'Pune\',NULL);\n'
              'INSERT INTO "customers" VALUES(6,\'Ira\',\'Pune\',3);\n'
              'INSERT INTO "products" VALUES(1,\'Dune\',\'tee\',1000,1);\n'
              'INSERT INTO "products" VALUES(2,\'Tide\',\'tee\',1199,0);\n'
              'INSERT INTO "products" VALUES(3,\'Fern\',\'tee\',999,3);\n'
              'INSERT INTO "products" VALUES(4,\'Loom\',\'bag\',499,8);\n'
              'INSERT INTO "products" VALUES(5,\'Pearl\',\'cap\',499,2);\n'
              'INSERT INTO "products" VALUES(6,\'Reed\',\'bag\',799,0);\n'
              'INSERT INTO "products" VALUES(7,\'Rose\',\'scarf\',250,10);\n'
              'INSERT INTO "orders" VALUES(11,1,\'2026-01-02\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(12,2,\'2026-01-03\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(13,1,\'2026-01-11\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(14,3,\'2026-02-01\',\'cancelled\');\n'
              'INSERT INTO "orders" VALUES(15,4,\'2026-02-03\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(16,2,\'2026-02-03\',\'pending\');\n'
              'INSERT INTO "orders" VALUES(17,6,\'2026-03-05\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(18,1,\'2026-03-08\',\'pending\');\n'
              'INSERT INTO "items" VALUES(11,1,2,850);\n'
              'INSERT INTO "items" VALUES(11,4,1,499);\n'
              'INSERT INTO "items" VALUES(12,2,1,1199);\n'
              'INSERT INTO "items" VALUES(13,3,1,999);\n'
              'INSERT INTO "items" VALUES(13,1,1,899);\n'
              'INSERT INTO "items" VALUES(14,5,2,499);\n'
              'INSERT INTO "items" VALUES(15,4,3,450);\n'
              'INSERT INTO "items" VALUES(16,3,1,999);\n'
              'INSERT INTO "items" VALUES(17,7,4,250);\n'
              'INSERT INTO "items" VALUES(17,2,1,1000);\n'
              'INSERT INTO "items" VALUES(18,1,2,899);\n'
              'INSERT INTO "returns" VALUES(17,7,4);\n'
              'INSERT INTO "inventory" VALUES(\'S\',0);\n'
              'INSERT INTO "inventory" VALUES(\'M\',4);\n'
              'INSERT INTO "inventory" VALUES(\'L\',7);\n',
 'dataC.sql': 'INSERT INTO "students" VALUES(\'Zed\',99,\'red\');\n'
              'INSERT INTO "students" VALUES(\'Jia\',72,\'red\');\n'
              'INSERT INTO "students" VALUES(\'Ali\',79,\'blue\');\n'
              'INSERT INTO "customers" VALUES(1,\'Lee\',NULL,NULL);\n'
              'INSERT INTO "customers" VALUES(2,\'Tara\',\'Pune\',NULL);\n'
              'INSERT INTO "customers" VALUES(3,\'Neel\',\'Pune\',2);\n'
              'INSERT INTO "products" VALUES(1,\'Cove\',\'bag\',300,0);\n'
              'INSERT INTO "products" VALUES(2,\'Sky\',\'cap\',300,1);\n'
              'INSERT INTO "products" VALUES(3,\'Lake\',\'tee\',1200,5);\n'
              'INSERT INTO "orders" VALUES(21,2,\'2026-03-01\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(22,2,\'2026-03-02\',\'paid\');\n'
              'INSERT INTO "orders" VALUES(23,1,\'2026-03-02\',\'pending\');\n'
              'INSERT INTO "items" VALUES(21,2,1,250);\n'
              'INSERT INTO "items" VALUES(22,1,1,250);\n'
              'INSERT INTO "items" VALUES(23,3,2,1100);\n'
              'INSERT INTO "inventory" VALUES(\'S\',8);\n'
              'INSERT INTO "inventory" VALUES(\'M\',0);\n'
              'INSERT INTO "inventory" VALUES(\'L\',1);\n',
 'report.sql': '-- Produce id, net units and net revenue for every product, ordered by id.\n'
               '-- Include only paid orders. Use the historical price. Count each return once.\n'
               '-- Replace this starter and run main.py with input CHECK.\n'
               'SELECT id, 0 AS units, 0 AS revenue FROM products ORDER BY id;\n',
 'solution.sql': 'WITH paid_lines AS (\n'
                 '    SELECT i.product_id, i.unit_price, i.qty - COALESCE(r.qty, 0) AS kept\n'
                 '    FROM orders AS o\n'
                 '    JOIN items AS i ON i.order_id = o.id\n'
                 '    LEFT JOIN returns AS r\n'
                 '      ON r.order_id = i.order_id AND r.product_id = i.product_id\n'
                 "    WHERE o.status = 'paid'\n"
                 ')\n'
                 'SELECT p.id, COALESCE(SUM(a.kept), 0), COALESCE(SUM(a.kept * a.unit_price), 0)\n'
                 'FROM products AS p\n'
                 'LEFT JOIN paid_lines AS a ON a.product_id = p.id\n'
                 'GROUP BY p.id\n'
                 'ORDER BY p.id;\n',
 'controls.sql': 'CREATE VIEW paid_orders AS\n'
                 "SELECT id, customer_id, day FROM orders WHERE status='paid';\n"
                 '\n'
                 'CREATE TRIGGER validate_return BEFORE INSERT ON returns\n'
                 'WHEN NEW.qty > (SELECT qty FROM items\n'
                 '                WHERE order_id=NEW.order_id AND product_id=NEW.product_id)\n'
                 'BEGIN\n'
                 "    SELECT RAISE(ABORT, 'too many returned units');\n"
                 'END;\n'
                 '\n'
                 'CREATE TRIGGER validate_return_change BEFORE UPDATE ON returns\n'
                 'WHEN NEW.qty > (SELECT qty FROM items\n'
                 '                WHERE order_id=NEW.order_id AND product_id=NEW.product_id)\n'
                 'BEGIN\n'
                 "    SELECT RAISE(ABORT, 'too many returned units');\n"
                 'END;\n',
 'index.sql': 'CREATE INDEX by_status_day ON orders(status, day, id);\n',
 'transfer.sql': 'BEGIN;\n'
                 "UPDATE inventory SET qty=qty+2 WHERE sku='L'\n"
                 "  AND EXISTS(SELECT 1 FROM inventory WHERE sku='S' AND qty>=2);\n"
                 "UPDATE inventory SET qty=qty-2 WHERE sku='S' AND qty>=2;\n"
                 'COMMIT;\n',
 'main.py': '"""Run with Python 3. Use CHECK on stdin for the learner query."""\n'
            'from pathlib import Path\n'
            'import sqlite3,sys\n'
            'def read(name):\n'
            "    return Path(__file__).with_name(name).read_text(encoding='utf8')\n"
            'def fresh(case):\n'
            "    db=sqlite3.connect(':memory:',isolation_level=None)\n"
            "    db.execute('PRAGMA foreign_keys=ON')\n"
            "    for name in ('schema.sql','controls.sql','data'+case+'.sql'):\n"
            '        db.executescript(read(name))\n'
            '    return db\n'
            'def expected(db):\n'
            '    # Calculate each product independently without using the report join.\n'
            '    paid={r[0] for r in db.execute("SELECT id FROM orders WHERE status=\'paid\'")}\n'
            "    refunds={(o,p):q for o,p,q in db.execute('SELECT * FROM returns')}\n"
            "    totals={p:[0,0] for p, in db.execute('SELECT id FROM products ORDER BY id')}\n"
            "    for o,p,n,price in db.execute('SELECT * FROM items'):\n"
            '        if o in paid:\n'
            '            kept=n-refunds.get((o,p),0)\n'
            '            totals[p][0]+=kept\n'
            '            totals[p][1]+=kept*price\n'
            '    return [(p,n,v) for p,(n,v) in totals.items()]\n'
            'def reject(db,stmt):\n'
            '    try: db.execute(stmt)\n'
            '    except sqlite3.IntegrityError: return\n'
            "    raise AssertionError('Expected a constraint failure for '+stmt)\n"
            'def check(db,case,query):\n'
            '    wanted=expected(db)\n'
            '    got=db.execute(query).fetchall()\n'
            '    if wanted!=got:\n'
            "        print('Review dataset',case,'expected',wanted,'received',got)\n"
            '        return False\n'
            "    print(case,'net sales',sum(r[2] for r in got),'units',sum(r[1] for r in got))\n"
            "    if case=='A':\n"
            '        assert got==[(1,2,1749),(2,1,1199),(3,1,999),(4,3,1399),(5,0,0),(6,0,0)]\n'
            '        reject(db,"INSERT INTO returns VALUES(11,4,2)")\n'
            '        reject(db,"UPDATE returns SET qty=9 WHERE order_id=11")\n'
            '        reject(db,"INSERT INTO returns VALUES(999,1,1)")\n'
            '        reject(db,"UPDATE inventory SET qty=-1 WHERE sku=\'S\'")\n'
            '        stmt="EXPLAIN QUERY PLAN SELECT id FROM orders WHERE status=? AND day>=? ORDER BY day,id"\n'
            "        args=('paid','2026-01-01')\n"
            "        for phase in ('Before','After'):\n"
            "            if phase=='After':db.executescript(read('index.sql'))\n"
            '            print(phase,[r[3] for r in db.execute(stmt,args)])\n'
            "    prior=dict(db.execute('SELECT * FROM inventory'))\n"
            "    db.executescript('BEGIN; DELETE FROM inventory; ROLLBACK;')\n"
            "    assert dict(db.execute('SELECT * FROM inventory'))==prior\n"
            "    db.executescript(read('transfer.sql'))\n"
            "    if prior['S']>=2:\n"
            "        prior['S']-=2\n"
            "        prior['L']+=2\n"
            "    assert dict(db.execute('SELECT * FROM inventory'))==prior\n"
            '    return True\n'
            "mode=sys.argv[1] if len(sys.argv)>1 else ('' if sys.stdin.isatty() else sys.stdin.read().strip())\n"
            "query=read('report.sql' if mode.upper()=='CHECK' else 'solution.sql')\n"
            "for case in 'ABC':\n"
            '    db=fresh(case)\n'
            '    ok=check(db,case,query)\n'
            '    db.close()\n'
            '    if not ok:sys.exit(1)\n'
            "print('PASS')\n",
 'README.md': '# THREADLY sales audit\n'
              '\n'
              'Use Python 3 with its built-in SQLite support. All runs build independent in-memory databases and '
              'discard them. No server or installed packages are needed.\n'
              '\n'
              '1. Open schema.sql and dataA.sql. Identify the two columns that uniquely locate a return. The '
              'training model uses one cumulative return per line and treats historical sale lines as immutable. '
              'The triggers enforce return limits when a return is inserted or changed.\n'
              '2. Write report.sql independently. Include every product exactly once, sorted by ID. Output id, '
              'units retained and rupees retained. Exclude pending and cancelled orders. Use the unit price from '
              'each order line. After one Dune unit is returned on order 11, the remaining Dune sales are 850 + '
              '899.\n'
              '3. Run python main.py CHECK or run main.py in Workshop with CHECK as input. The starter should '
              'fail. Inspect the first mismatch. Each dataset has an independent Python calculation. Empty input '
              'runs the worked solution. Compare solution.sql after your attempt.\n'
              '4. Study controls.sql. Add a test that rejects an excessive refund. Explain the difference between '
              'the foreign key check and the quantity trigger. Views simplify reuse and do not store a separate '
              'copy of the sales.\n'
              '5. Trace transfer.sql. Dataset B has no S units so neither balance may change. Reverse the updates '
              'in a copy and explain why the changed balance can mislead the second statement.\n'
              '6. Inspect the before and after plans printed for dataset A. Try an index with day before status. '
              'Explain whether the plan uses a scan, a search or a temporary sort. Timings on six rows cannot '
              'establish a production speedup.\n'
              '7. Extend the report by category and by month. Verify both totals equal 5346 rupees on A. Add a '
              'second test for a product with no sales.\n'
              '\n'
              'The lab and this project use SQLite. Other SQL engines can differ in date functions, types, upsert '
              'syntax and plan output.\n'}

CAPSTONES["dbms-campus"] = {'schema.sql': "PRAGMA foreign_keys=ON;\nCREATE TABLE student(id TEXT PRIMARY KEY NOT NULL);\nCREATE TABLE offering(id TEXT PRIMARY KEY NOT NULL, capacity INTEGER NOT NULL CHECK(capacity>=0),\n remaining INTEGER NOT NULL CHECK(remaining BETWEEN 0 AND capacity));\nCREATE TABLE enrollment(student TEXT NOT NULL REFERENCES student(id),\n offering TEXT NOT NULL REFERENCES offering(id), PRIMARY KEY(student,offering));\nCREATE INDEX by_course ON enrollment(offering,student);\nCREATE VIEW audit AS SELECT o.id, o.capacity, o.remaining, count(e.student) AS booked\n FROM offering o LEFT JOIN enrollment e ON o.id=e.offering GROUP BY o.id,o.capacity,o.remaining;\nINSERT INTO student VALUES('Dev'),('Mira'),('Asha');\nINSERT INTO offering VALUES('DB',1,1),('OS',2,2);\n", 'practice.py': 'def reserve(db, student, course, fail=False):\n    # Implement the contract in README.md. Leave the connection open.\n    raise NotImplementedError("Complete practice.py first")\n', 'solution.py': 'def reserve(db, student, course, fail=False):\n    # Each call owns a fresh transaction on an idle connection.\n    with db:\n        db.execute("BEGIN IMMEDIATE")\n        pair = (student, course)\n        if db.execute("SELECT 1 FROM enrollment WHERE student=? AND offering=?", pair).fetchone():\n            return "duplicate"\n        changed = db.execute("UPDATE offering SET remaining=remaining-1 WHERE id=? AND remaining>0", (course,))\n        if not changed.rowcount:\n            return "unavailable"\n        if fail:\n            raise RuntimeError("simulated interruption")\n        db.execute("INSERT INTO enrollment VALUES(?,?)", pair)\n        return "booked"\n', 'main.py': 'import sqlite3, sys\nfrom pathlib import Path\nmode = sys.argv[1] if len(sys.argv)>1 else ("" if sys.stdin.isatty() else sys.stdin.read().strip())\nif mode.upper()=="CHECK":\n    from practice import reserve\nelse:\n    from solution import reserve\n\ndef connect():\n    db=sqlite3.connect("file:campus?mode=memory&cache=shared",uri=True,isolation_level=None,timeout=0)\n    db.execute("PRAGMA foreign_keys=ON")\n    return db\n\ndef audit(db):\n    rows=db.execute("SELECT * FROM audit ORDER BY id").fetchall()\n    assert len(rows)==2 and all(c==r+b for _,c,r,b in rows),rows\n    assert not db.execute("PRAGMA foreign_key_check").fetchall()\n    return rows\n\na,b=connect(),connect()\na.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))\nstart=audit(a)\nfor student,error in [("Mira",RuntimeError),("Unknown",sqlite3.IntegrityError)]:\n    try:\n        reserve(a,student,"OS",student=="Mira")\n    except error as exc:\n        if isinstance(exc,NotImplementedError): raise\n    else: raise AssertionError("Expected failure for "+student)\n    assert not a.in_transaction and audit(b)==start\nprint("Rollback and foreign keys passed")\n# Deliberately interleave the last-seat requests. The second writer must retry.\na.execute("BEGIN IMMEDIATE")\na.execute("UPDATE offering SET remaining=remaining-1 WHERE id=\'DB\' AND remaining>0")\ntry:\n    reserve(b,"Dev","DB")\nexcept sqlite3.OperationalError as exc:\n    assert "lock" in str(exc).lower(),exc\nelse: raise AssertionError("Expected a locked writer")\na.execute("INSERT INTO enrollment VALUES(\'Mira\',\'DB\')")\na.commit()\nassert reserve(b,"Dev","DB")=="unavailable"\nassert reserve(b,"Mira","DB")=="duplicate"\nassert reserve(a,"Dev","OS")=="booked"\nassert reserve(b,"Dev","OS")=="duplicate"\nassert reserve(b,"Asha","OS")=="booked"\nassert reserve(a,"Mira","OS")=="unavailable"\nassert audit(b)==[("DB",1,0,1),("OS",2,0,2)]\nassert a.execute("SELECT * FROM enrollment ORDER BY student").fetchall()==[("Asha","OS"),("Dev","OS"),("Mira","DB")]\nprint("Final seat, retry and capacity passed",audit(a))\ncopy=sqlite3.connect(":memory:")\na.backup(copy)\nassert audit(copy)==audit(a)\nprint("Restore passed")\ncopy.close()\na.close()\nb.close()\nprint("PASS")\n', 'README.md': '# Campus registration\n\nUse Python 3 with SQLite shared in-memory databases. In this directory run `python main.py` for the reference demonstration. Run `python main.py CHECK` for your work. In Workshop select main.py and supply CHECK as input. The starter deliberately fails until implemented. Each run starts fresh.\n\n1. Draw Student, Offering and Enrollment. Explain why the pair key allows Dev to take two courses. Identify the rule that requires an audit across tables.\n2. Implement reserve in practice.py. Each call starts on an idle connection with foreign keys enabled. Begin an immediate write transaction. Return duplicate for an existing pair even when full. Otherwise decrement only if seats remain. Return unavailable for a missing or full offering. After decrement, raise RuntimeError when fail is true. Insert the enrollment and return booked on success. Commit successes and roll back exceptions. Propagate errors, including foreign key and lock errors. Keep the connection open.\n3. Predict what the second writer sees when the first writer has reserved the last DB seat without committing. Run CHECK. The harness controls the interleaving and retries once after commit. It uses two connections in one process. Production contention and crash recovery need separate tests.\n4. Check both offerings in the audit view. Explain why counting a child column matters for an empty course. Delete the index in a copy and compare EXPLAIN QUERY PLAN for a course lookup. Small fixtures can favor scans.\n5. Extend with cancellation. Return a seat only when a row was deleted. Test two cancellations, two different offerings, and a rollback between delete and credit. Verify the restored copy also contains exactly the original enrollment pairs.\n'}

CAPSTONES["webapi-orders"] = {'test_browser.py': '"""Optional UI check with Playwright and Chromium installed."""\nimport threading,tempfile,shutil\nfrom pathlib import Path\nfrom playwright.sync_api import sync_playwright,expect\nfrom server import build\n\nwith tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:\n    server=build(Path(tmp)/"orders.db")\n    t=threading.Thread(target=server.serve_forever,daemon=True)\n    t.start()\n    browser=p.chromium.launch(executable_path=shutil.which("chromium") or None)\n    try:\n        page=browser.new_page(viewport={"width":360,"height":800})\n        errors=[]\n        page.on("pageerror",lambda e:errors.append(str(e)))\n        page.goto("http://127.0.0.1:"+str(server.server_port))\n        stock=page.locator("#stock")\n        result=page.locator("#result")\n        expect(stock).to_contain_text("3 left")\n        for width in (360,768,1366):\n            page.set_viewport_size({"width":width,"height":800})\n            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")\n        def send(code):\n            page.get_by_role("button",name="Send order").click()\n            expect(result).to_contain_text("HTTP "+str(code))\n        send(201)\n        expect(stock).to_contain_text("2 left")\n        send(200)\n        page.locator("#qty").fill("2")\n        send(409)\n        expect(result).to_contain_text("key_conflict")\n        page.get_by_role("button",name="New key").click()\n        send(201)\n        expect(stock).to_contain_text("0 left")\n        page.get_by_role("button",name="New key").click()\n        send(409)\n        expect(result).to_contain_text("stock")\n        assert not errors, errors\n        print("PASS order UI, creation, replay, conflict, new key, out-of-stock")\n    finally:\n        browser.close()\n        server.shutdown()\n        t.join()\n        server.server_close()\n', 'schema.sql': "CREATE TABLE IF NOT EXISTS product(\n sku TEXT PRIMARY KEY NOT NULL,\n price INTEGER NOT NULL CHECK(price>=0),\n stock INTEGER NOT NULL CHECK(stock>=0)\n);\nCREATE TABLE IF NOT EXISTS orders(\n id INTEGER PRIMARY KEY,\n request_key TEXT UNIQUE NOT NULL,\n sku TEXT NOT NULL REFERENCES product(sku),\n qty INTEGER NOT NULL CHECK(qty BETWEEN 1 AND 5),\n price INTEGER NOT NULL CHECK(price>=0)\n);\nINSERT OR IGNORE INTO product VALUES('TEE',49900,3),('BAG',85000,1);\n", 'server.py': '"""Local teaching service. Single demo customer, no real purchases."""\nfrom http.server import BaseHTTPRequestHandler,ThreadingHTTPServer\nfrom pathlib import Path\nfrom contextlib import closing\nimport json,re,sqlite3,sys\nfrom store import connect, setup, catalog\n\nclass Handler(BaseHTTPRequestHandler):\n    def reply(self,status,data,**headers):\n        html=isinstance(data,bytes)\n        payload=data if html else json.dumps(data).encode()\n        self.send_response(status)\n        self.send_header("Content-Type","text/html; charset=utf-8" if html else "application/json")\n        self.send_header("Content-Length",str(len(payload)))\n        self.send_header("Cache-Control","no-store")\n        for k,v in headers.items():\n            self.send_header(k,str(v))\n        self.end_headers()\n        self.wfile.write(payload)\n\n    def do_GET(self):\n        if self.path=="/":\n            return self.reply(200,Path(__file__).with_name("index.html").read_bytes())\n        if self.path=="/orders":\n            return self.reply(405,{"error":"method"},Allow="POST")\n        with closing(connect(self.server.path)) as db:\n            if self.path=="/products":\n                return self.reply(200,catalog(db))\n            m=re.fullmatch(r"/orders/([1-9][0-9]{0,17})",self.path)\n            if m:\n                row=db.execute("SELECT id,sku,qty,price*qty FROM orders WHERE id=?",(int(m[1]),)).fetchone()\n                if row:\n                    return self.reply(200,dict(zip(("id","sku","qty","total_paise"),row)))\n        self.reply(404,{"error":"missing"})\n\n    def do_POST(self):\n        if self.path=="/products":\n            return self.reply(405,{"error":"method"},Allow="GET")\n        if self.path!="/orders":\n            return self.reply(404,{"error":"missing"})\n        if self.headers.get_content_type()!="application/json":\n            return self.reply(415,{"error":"media"})\n        lengths=self.headers.get_all("Content-Length",[])\n        if self.headers.get("Transfer-Encoding") or len(lengths)!=1 or not re.fullmatch("[0-9]{1,9}",lengths[0]):\n            return self.reply(400,{"error":"length"})\n        n=int(lengths[0])\n        if n>4096:\n            return self.reply(413,{"error":"size"})\n        keys=self.headers.get_all("Idempotency-Key",[])\n        if len(keys)!=1 or not re.fullmatch("[A-Za-z0-9_-]{1,48}",keys[0]):\n            return self.reply(400,{"error":"key"})\n        try:\n            raw=self.rfile.read(n)\n            if len(raw)!=n:\n                raise ValueError()\n            body=json.loads(raw.decode("utf-8"))\n        except (ValueError,RecursionError):\n            return self.reply(400,{"error":"json"})\n        try:\n            with closing(connect(self.server.path)) as db:\n                status,data=self.server.create(db,keys[0],body)\n        except sqlite3.OperationalError:\n            return self.reply(503,{"error":"database_unavailable"})\n        extra={"Location":"/orders/"+str(data["id"])} if status==201 else {}\n        self.reply(status,data,**extra)\n\ndef build(path,port=0,practice=False):\n    if practice:\n        from practice import create\n    else:\n        from solution import create\n    with closing(connect(path)) as db:\n        setup(db)\n    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)\n    server.path=path\n    server.create=create\n    return server\n\nif __name__=="__main__":\n    with build(Path(__file__).with_name("demo.sqlite3"),8765,"--practice" in sys.argv) as server:\n        print("Open http://127.0.0.1:8765/ and press Ctrl+C to stop.",flush=True)\n        try: server.serve_forever()\n        except KeyboardInterrupt: pass\n', 'store.py': 'from pathlib import Path\nimport sqlite3\n\ndef connect(path=":memory:"):\n    db=sqlite3.connect(path, timeout=3, isolation_level=None)\n    db.execute("PRAGMA foreign_keys=ON")\n    return db\n\ndef setup(db):\n    db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))\n\ndef catalog(db):\n    return [{"sku":s,"price_paise":p,"stock":n}\n            for s,p,n in db.execute("SELECT sku,price,stock FROM product ORDER BY sku")]\n', 'test_http.py': 'import json,sys,threading,tempfile,unittest\nfrom concurrent.futures import ThreadPoolExecutor\nfrom pathlib import Path\nfrom http.client import HTTPConnection\nfrom server import build\npractice="--practice" in sys.argv\nif practice: sys.argv.remove("--practice")\n\nclass Orders(unittest.TestCase):\n    def setUp(self):\n        self.temp=tempfile.TemporaryDirectory()\n        self.path=Path(self.temp.name)/"test.db"\n        self.start()\n    def start(self):\n        self.server=build(self.path,practice=practice)\n        self.t=threading.Thread(target=self.server.serve_forever,args=(0.03,),daemon=True)\n        self.t.start()\n    def stop(self):\n        self.server.shutdown()\n        self.t.join()\n        self.server.server_close()\n    def tearDown(self):\n        self.stop()\n        self.temp.cleanup()\n    def call(self,method="POST",path="/orders",key="one",body=None,mime="application/json"):\n        data=json.dumps({"sku":"TEE","qty":1}) if body is None else body\n        conn=HTTPConnection("127.0.0.1",self.server.server_port,timeout=6)\n        try:\n            conn.request(method,path,data if method=="POST" else None,\n                         {"Content-Type":mime,"Idempotency-Key":key})\n            r=conn.getresponse()\n            raw=r.read()\n            self.assertEqual(int(r.getheader("Content-Length")),len(raw))\n            return r.status,json.loads(raw),dict(r.getheaders())\n        finally: conn.close()\n    def test_routes(self):\n        self.assertEqual(self.call("GET","/products")[0],200)\n        self.assertEqual(self.call("GET","/orders")[2]["Allow"],"POST")\n        self.assertEqual(self.call("POST","/products")[0],405)\n        self.assertEqual(self.call("GET","/orders/90")[0],404)\n    def test_validation(self):\n        for kw,status in [({"mime":"text/plain"},415),({"body":"{"},400),({"body":"x"*4097},413),\n                          ({"key":""},400),({"body":\'{"sku":"TEE","qty":true}\'},422),\n                          ({"body":\'{"sku":"Z","qty":1}\'},404)]:\n            self.assertEqual(self.call(**kw)[0],status)\n        self.assertEqual(self.call()[0],201)\n    def test_restart(self):\n        status,receipt,headers=self.call()\n        self.assertEqual(status,201)\n        self.stop()\n        self.start()\n        self.assertEqual(self.call("GET",headers["Location"])[:2],(200,receipt))\n        self.assertEqual(self.call()[:2],(200,receipt))\n        self.assertEqual(self.call(body=\'{"sku":"TEE","qty":2}\')[1]["error"],"key_conflict")\n        self.assertEqual(self.call("GET","/products")[1][1]["stock"],2)\n    def race(self,keys):\n        gate=threading.Barrier(2,timeout=5)\n        def send(key):\n            gate.wait()\n            return self.call(key=key,body=\'{"sku":"BAG","qty":1}\')[:2]\n        with ThreadPoolExecutor(2) as pool:\n            replies=list(pool.map(send,keys))\n        self.assertEqual(self.call("GET","/products")[1][0]["stock"],0)\n        return sorted(replies,key=lambda r:r[0])\n    def test_last_unit(self):\n        self.assertEqual([s for s,d in self.race(["a","b"])],[201,409])\n    def test_concurrent_retry(self):\n        a,b=self.race(["same","same"])\n        self.assertEqual((a[0],b[0]),(200,201))\n        self.assertEqual(a[1],b[1])\nif __name__=="__main__":unittest.main(verbosity=2)\n', 'practice.py': 'def create(db, key, body, fail=False):\n    # Follow README.md. Return (status_code, response_dictionary).\n    # Keep db open for the caller.\n    raise NotImplementedError("Complete practice.py, then run CHECK again.")\n', 'solution.py': 'def create(db, key, body, fail=False):\n    if type(body) is not dict or set(body) != {"sku", "qty"}:\n        return 422, {"error":"fields"}\n    sku, qty = body["sku"], body["qty"]\n    if type(sku) is not str or type(qty) is not int or not 1 <= qty <= 5:\n        return 422, {"error":"values"}\n    # Hold the writer slot across the key check, reservation and receipt.\n    with db:\n        db.execute("BEGIN IMMEDIATE")\n        previous = db.execute(\n            "SELECT id,sku,qty,price FROM orders WHERE request_key=?", (key,)\n        ).fetchone()\n        if previous:\n            if previous[1:3] != (sku, qty):\n                return 409, {"error":"key_conflict"}\n            return 200, receipt(previous)\n        row = db.execute("SELECT price FROM product WHERE sku=?", (sku,)).fetchone()\n        if not row:\n            return 404, {"error":"unknown_sku"}\n        updated = db.execute(\n            "UPDATE product SET stock=stock-? WHERE sku=? AND stock>=?", (qty,sku,qty)\n        )\n        if not updated.rowcount:\n            return 409, {"error":"stock"}\n        if fail:\n            raise RuntimeError("interrupted")\n        order = db.execute(\n            "INSERT INTO orders(request_key,sku,qty,price) VALUES(?,?,?,?)",\n            (key,sku,qty,row[0])\n        )\n        return 201, receipt((order.lastrowid,sku,qty,row[0]))\n\ndef receipt(row):\n    i,sku,qty,price = row\n    return {"id":i,"sku":sku,"qty":qty,"total_paise":price*qty}\n', 'main.py': 'import sys\nfrom store import connect, setup, catalog\nmode=sys.argv[1] if len(sys.argv)>1 else ("" if sys.stdin.isatty() else sys.stdin.read().strip())\nif mode.upper()=="CHECK":\n    from practice import create\nelse:\n    from solution import create\n\ndb=connect()\nsetup(db)\ndef order(sku="TEE",qty=1):\n    return {"sku":sku,"qty":qty}\n\nbefore=catalog(db)\nfor value in [None,[],{},dict(order(),price=1)]:\n    assert create(db,"bad",value)==(422,{"error":"fields"})\nfor q in [True,False,2.0,-1,0,6,"2"]:\n    assert create(db,"bad",order(qty=q))==(422,{"error":"values"})\nassert create(db,"bad",order(12))==(422,{"error":"values"})\nassert create(db,"bad",order("NONE"))==(404,{"error":"unknown_sku"})\nassert create(db,"bad",order(qty=4))==(409,{"error":"stock"})\nassert before==catalog(db) and not db.in_transaction\nprint("Validation and unavailable stock passed")\ntry:\n    create(db,"lost",order(),fail=True)\nexcept RuntimeError as e:\n    assert str(e)=="interrupted"\nelse:\n    raise AssertionError("Expected interruption")\nassert not db.in_transaction and catalog(db)==before\nassert db.execute("SELECT count(*) FROM orders").fetchone()==(0,)\nprint("Rollback passed")\ncode,first=create(db,"bad",order(qty=3))\nassert code==201 and first=={"id":1,"sku":"TEE","qty":3,"total_paise":149700}\ndb.execute("UPDATE product SET price=90000 WHERE sku=\'TEE\'")\nassert create(db,"bad",order(qty=3))==(200,first)\nassert create(db,"bad",order(qty=2))==(409,{"error":"key_conflict"})\nassert create(db,"bad",order("BAG",3))==(409,{"error":"key_conflict"})\nassert create(db,"lost",order("BAG"))==(201,{"id":2,"sku":"BAG","qty":1,"total_paise":85000})\nassert [p["stock"] for p in catalog(db)]==[0,0]\nassert db.execute("SELECT count(*),sum(price*qty) FROM orders").fetchone()==(2,234700)\nassert not db.in_transaction\ndb.close()\nprint("Retry, price history and stock reconciliation passed")\nprint("PASS")\n', 'README.md': '# THREADLY order API\n\nThis is a local exercise for one fictional customer. Use Python 3.10+ with SQLite. No packages, remote accounts or payments are required. All local callers share the same identity, keys and data. Keep the service on loopback and use fictional data. It has no authentication or production hardening.\n\n## First attempt\n\n1. Read schema.sql and main.py. Write create in practice.py. The connection has foreign keys enabled and uses explicit transaction control. The adapter supplies a validated request key.\n2. In CodeQuest Workshop run main.py with CHECK as input. In an extracted copy run `python main.py CHECK`. The starter deliberately raises an error until completed. Empty input runs the reference checks. Keep assertions enabled.\n3. Export and extract the ZIP for network tests. Run `python test_http.py --practice` for your solution or `python test_http.py` for the reference. Each test builds a temporary database and opens a temporary localhost port. Workshop runs the offline tests only.\n4. Start `python server.py --practice` or `python server.py` for the reference. Open http://127.0.0.1:8765/ in a recent browser. Send the same order twice. Change quantity without changing the key. Now create a new key. Compare stock and receipts. Stop with Ctrl+C. The demo.sqlite3 file persists across starts. Extract another copy to start fresh.\n\n## Service contract\n\nReturn a pair of HTTP status and JSON-ready dictionary. Error bodies have one field named error with the code below.\n\n- Require an object containing exactly sku and qty, else 422 fields. Require a string SKU and an integer quantity from 1 through 5, excluding booleans, else 422 values.\n- Begin an immediate SQLite transaction before looking up the key. Return the stored receipt with 200 for an exact replay, or 409 key_conflict if SKU or quantity changed. Use the original price even if catalog prices change.\n- Return 404 unknown_sku for a missing product. Guard the decrement by sufficient stock. Return 409 stock if unavailable. Failed requests leave the key unused.\n- After decrement, if fail is true raise RuntimeError("interrupted"). Roll back all effects on errors. Save a new order with its price and return 201 and the receipt. End the transaction on every return and leave the connection open.\n- Receipt fields are id, sku, qty and total_paise. The adapter sets Location on creation. GET /products lists stock. GET /orders/1 reads the first receipt if present. POST /orders accepts application/json up to 4096 bytes and an Idempotency-Key of 1–48 ASCII letters, digits, underscores or hyphens.\n\n## Extend\n\nAdd cancellation in a separate copy. Credit stock once and retain the original receipt. Test two cancellations, interruption after the credit and a repeated order request. Before supporting multiple customers, scope keys and receipt reads to a verified caller. Explain why a body field is insufficient proof of identity.\n\nOptional browser test with Playwright and Chromium installed: run `python test_browser.py` for the reference UI. These packages are unnecessary for the service and HTTP checks.\n', 'index.html': '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>THREADLY · Order lab</title>\n<style>\n*{box-sizing:border-box}body{margin:0;background:#f7f5ed;color:#183b32;font:16px/1.55 system-ui}\nmain{max-width:820px;margin:auto;padding:5vh 5vw}header{display:flex;justify-content:space-between;align-items:center;letter-spacing:.12em;border-bottom:1px solid #8a9f92;padding:12px 0;font-size:.84rem}\nh1{font:clamp(2.2rem,6vw,4rem)/1.1 Georgia;margin:32px 0 12px}p{margin:0 0 22px}\nform,section{background:white;border:1px solid #d5dace;padding:20px;border-radius:14px;margin:14px 0}\n.row{display:flex;gap:16px;flex-wrap:wrap}label{flex:1;min-width:110px;font-size:.9rem;font-weight:600}input,select,button{font:inherit;width:100%;padding:11px;border:1px solid #abc0b4;border-radius:8px;color:inherit;background:#fff;margin-top:6px}button{background:#164e40;color:#fff;cursor:pointer;flex:1;min-width:130px}button+button{background:#e1efdf;color:#164e40}button:disabled{opacity:.5}pre{white-space:pre-wrap;overflow-wrap:anywhere;margin-bottom:0}small{font-weight:700;letter-spacing:.1em}section{background:#163e35;color:#f5f6df}#stock{font-weight:600}output{display:block}\n</style>\n<main><header><b>THREADLY</b><span>LOCAL DEMO</span></header>\n<h1>Order lab</h1><p>Reserve a product, then replay the request with the same key. Watch the stock and response change. No payment is taken.</p>\n<output id="stock" aria-live="polite">Loading stock…</output>\n<form><div class="row"><label>Product<select id="sku"><option>TEE</option><option>BAG</option></select></label><label>Quantity<input id="qty" type="number" min="1" max="5" required value="1"></label></div>\n<label>Request key<input id="key" required maxlength="48" pattern="[A-Za-z0-9_\\-]+"></label>\n<div class="row"><button type="submit">Send order</button><button type="button" id="fresh">New key</button></div></form>\n<section><small>POST /orders</small><pre id="result" aria-live="polite">Ready for a request.</pre></section>\n<p>201 creates an order. 200 replays the saved receipt. Try changing the quantity under a used key to see a 409 conflict.</p></main>\n<script>\nconst el=id=>document.getElementById(id);\nfunction fresh(){el(\'key\').value=crypto.randomUUID()}\nasync function refresh(){\n try{const r=await fetch(\'/products\');if(!r.ok)throw Error();const p=await r.json();el(\'stock\').textContent=p.map(i=>i.sku+\' · ₹\'+(i.price_paise/100).toFixed(2)+\' · \'+i.stock+\' left\').join(\'    /    \')}\n catch{el(\'stock\').textContent=\'Stock unavailable. Check the local server.\'}\n}\nel(\'fresh\').onclick=fresh;\ndocument.querySelector(\'form\').onsubmit=async e=>{\n e.preventDefault();const btn=e.submitter;btn.disabled=true;\n try{const r=await fetch(\'/orders\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\',\'Idempotency-Key\':el(\'key\').value},body:JSON.stringify({sku:el(\'sku\').value,qty:Number(el(\'qty\').value)})});\n el(\'result\').textContent=\'HTTP \'+r.status+\'\\n\'+JSON.stringify(await r.json(),null,2);await refresh()}\n catch{el(\'result\').textContent=\'No response. Retry with the same key.\'}\n finally{btn.disabled=false}\n};fresh();refresh()\n</script></html>\n'}

CAPSTONES["os-studio"] = {'lab.css': '.oslab{--mint:#91f3cf;background:#102132;color:#e5f2fa;border:1px solid #385268;padding:clamp(12px,3vw,26px);border-radius:18px;margin:18px 0;font:15px/1.5 system-ui,sans-serif;min-width:0;overflow-wrap:anywhere}\n.oslab *{box-sizing:border-box}\n.oslab .oshead,.oslab .osactions,.oslab .osstrip,.oslab .osframes{display:flex;flex-wrap:wrap;align-items:center;gap:8px}\n.oslab .oshead{justify-content:space-between;color:var(--mint)}\n.oslab .oshead b{font-size:1.4rem}\n.oslab p,.oslab label,.oslab small{color:#c7dbe8}\n.oslab label{display:block;font-size:.92rem;min-width:0}\n.oslab .osgrid,.oslab .osmetrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(130px,100%),1fr));gap:10px;margin:12px 0}\n.oslab input,.oslab select,.oslab button{border:1px solid #45617a;border-radius:9px;background:#1a3247;color:#fff;font:inherit;padding:9px 12px;min-width:0}\n.oslab input,.oslab select{display:block;width:100%;margin-top:4px}\n.oslab button{width:auto;cursor:pointer;font-weight:600}\n.oslab button[type=submit]{background:var(--mint);color:#142d36}\n.oslab button:hover,.oslab :focus-visible{outline:2px solid #97f6db;outline-offset:2px}\n.oslab :disabled{opacity:.5;cursor:default}\n.oslab .osmetrics>div,#osdetail{background:#172e41;border-radius:10px;padding:12px}\n.oslab .osmetrics b{display:block;color:var(--mint);font-size:1.35rem}\n.oslab .osstrip{margin:12px 0;gap:6px;max-height:220px;overflow:auto;padding:5px}\n.oslab .osstrip button{border:0;border-bottom:4px solid #7189a0;padding:5px;width:43px;line-height:1.4}\n.oslab .osstrip small{display:block;font-size:11px}\n.oslab .osstrip .osjob0{border-color:#93f9d5}.oslab .osstrip .osjob1{border-color:#ffc881}.oslab .osstrip .osjob2{border-color:#bfadff}.oslab .osstrip .osjob3{border-color:#82caff}.oslab .osstrip .osjob4{border-color:#ffaebe}.oslab .osstrip .osjob5{border-color:#d9f384}\n.oslab .osstrip [aria-pressed=true]{outline:2px solid white;background:#375570}\n.oslab .osframes span{background:#234a56;color:var(--mint);padding:6px 12px;border-radius:6px;font:700 18px monospace}\n.oslab .osframes,#osdetail{margin:10px 0}\n.oslab .ostable{overflow-x:auto}\n.oslab table{width:100%;border-collapse:collapse;text-align:left;font-size:14px}\n.oslab caption{text-align:left;color:var(--mint);font-weight:bold}\n.oslab th,.oslab td{padding:8px;border-bottom:1px solid #324b60}\n.oslab code{white-space:pre-wrap;color:#ffd18e}\n', 'practice.py': 'def schedule(jobs, policy, quantum):\n    # Return a list of zero-based job indices. Use None for an idle tick.\n    raise NotImplementedError("Implement schedule in practice.py")\n\ndef pages(refs, capacity, policy):\n    # Return a list of (hit_boolean, frame_order_string) after each access.\n    raise NotImplementedError("Implement pages in practice.py")\n', 'solution.py': '"""One processor, zero dispatch cost, one shared page label per service tick."""\nfrom collections import deque\n\ndef schedule(jobs, policy, quantum):\n    pending = sorted(range(len(jobs)), key=lambda i: (jobs[i][0], i))\n    ready = deque()\n    used = [0] * len(jobs)\n    ticks = []\n\n    def admit():\n        while pending and jobs[pending[0]][0] <= len(ticks):\n            ready.append(pending.pop(0))\n\n    while ready or pending:\n        admit()\n        if not ready:\n            ticks.append(None)\n            continue\n        if policy == "SJF":\n            i = min(ready, key=lambda j: (len(jobs[j][1]), jobs[j][0], j))\n            ready.remove(i)\n        else:\n            i = ready.popleft()\n        left = len(jobs[i][1]) - used[i]\n        run = min(left, quantum) if policy == "RR" else left\n        ticks.extend([i] * run)\n        used[i] += run\n        # At a slice boundary, admit new arrivals before requeueing.\n        admit()\n        if used[i] < len(jobs[i][1]):\n            ready.append(i)\n    return ticks\n\ndef pages(refs, capacity, policy):\n    frames = []\n    history = []\n    for p in refs:\n        hit = p in frames\n        if not hit:\n            if len(frames) == capacity:\n                frames.pop(0)\n            frames.append(p)\n        elif policy == "LRU":\n            frames.remove(p)\n            frames.append(p)\n        history.append((hit, "".join(frames)))\n    return history\n', 'lab.js': 'function osTrace(jobs,policy,quantum,capacity,memory){\n  const used=jobs.map(()=>0), ready=[], frames=[], steps=[];\n  let active=-1, slice=0, faults=0;\n  const stats=jobs.map(([arrival,s])=>({arrival,burst:s.length,start:null,end:null}));\n  for(let t=0;stats.some(s=>s.end===null);t++){\n    stats.forEach((s,i)=>{if(s.arrival===t)ready.push(i)});\n    if(active>=0 && policy===\'RR\' && slice===quantum){\n      ready.push(active); active=-1;\n    }\n    if(active<0 && ready.length){\n      if(policy===\'SJF\')ready.sort((a,b)=>stats[a].burst-stats[b].burst||stats[a].arrival-stats[b].arrival||a-b);\n      active=ready.shift(); slice=0;\n    }\n    let page=\'\',hit=null;\n    const owner=active;\n    if(active>=0){\n      const s=stats[active];\n      if(s.start===null)s.start=t;\n      page=jobs[active][1][used[active]++];\n      const at=frames.indexOf(page);\n      hit=at>=0;\n      if(!hit){\n        faults++;\n        if(frames.length===capacity)frames.shift();\n        frames.push(page);\n      }else if(memory===\'LRU\'){\n        frames.splice(at,1);frames.push(page);\n      }\n      slice++;\n      if(used[active]===s.burst){s.end=t+1;active=-1}\n    }\n    steps.push({owner,page,hit,frames:frames.join(\'\'),faults});\n  }\n  return {steps,stats,faults};\n}\nfunction osLabMarkup(){\n  return `<section class="oslab" aria-label="Scheduling simulator">\n  <div class="oshead"><b>CPU &amp; memory</b><span>01 CPU · shared pages</span></div>\n  <p>Each job is <strong>arrival:pages</strong>. Each character costs one tick. Job names follow input order. Page faults add no delay.</p>\n  <form id="osform">\n  <label>Jobs A–F<input id="osjobs" maxlength="180" value="0:ABAC 1:BC 4:AD" spellcheck="false"></label>\n  <div class="osgrid">\n  <label>CPU policy<select id="oscpu"><option value="RR">Round robin</option><option>FCFS</option><option>SJF</option></select></label>\n  <label>Quantum<input type="number" id="osq" min="1" max="24" required value="2"></label>\n  <label>Memory<select id="osmem"><option>LRU</option><option>FIFO</option></select></label>\n  <label>Frames<input type="number" id="osk" min="1" max="8" required value="3"></label>\n  </div><div class="osactions"><button type="submit">Run trace</button><button type="button" id="osdemo">Quantum example</button><button type="button" id="osanomaly">FIFO anomaly</button></div></form>\n  <div id="osoutput" aria-live="polite"></div></section>`;\n}\nfunction osMount(root){\n  const get=id=>root.querySelector(\'#os\'+id), form=get(\'form\'), output=get(\'output\');\n  const name=i=>i<0?\'–\':\'ABCDEF\'[i];\n  function run(){\n    const tokens=get(\'jobs\').value.trim().split(/\\s+/);\n    if(tokens.length>6 || tokens.some(t=>!/^([0-9]|[12][0-9]|30):[A-Za-z0-9]{1,24}$/.test(t))){\n      output.textContent=\'Use 1–6 jobs, arrival 0–30 and 1–24 letters or digits per job. Try 0:AB 2:C.\';return;\n    }\n    const jobs=tokens.map(t=>{const [a,s]=t.split(\':\');return [+a,s]});\n    const q=+get(\'q\').value,k=+get(\'k\').value,cpu=get(\'cpu\').value,mem=get(\'mem\').value;\n    if(!Number.isInteger(q)||q<1||q>24||!Number.isInteger(k)||k<1||k>8){output.textContent=\'Quantum must be 1–24 and frame count 1–8.\';return}\n    const {steps,stats,faults}=osTrace(jobs,cpu,q,k,mem);\n    const total=stats.reduce((n,s)=>n+s.burst,0);\n    const compare=osTrace(jobs,cpu,q,k,mem===\'FIFO\'?\'LRU\':\'FIFO\');\n    const mean=stats.reduce((n,s)=>n+s.end-s.arrival-s.burst,0)/stats.length;\n    output.innerHTML=`<div class="osmetrics"><div>Mean wait<b>${mean.toFixed(2)}</b></div><div>${mem} faults<b>${faults} / ${total}</b></div><div>${mem===\'FIFO\'?\'LRU\':\'FIFO\'} faults<b>${compare.faults} / ${total}</b></div></div>\n    <p>CPU timeline · select a tick to inspect it. A dash means idle.</p>\n    <div class="osstrip">${steps.map((s,i)=>`<button type="button" class="osjob${s.owner}" aria-label="Tick ${i}, ${s.owner<0?\'idle\':name(s.owner)}"><small>${i}</small>${name(s.owner)}</button>`).join(\'\')}</div>\n    <div class="osactions"><button id="osprev">← Back</button><button id="osnext">Next →</button></div>\n    <div id="osdetail"></div>\n    <div class="ostable"><table><caption>Job totals · ticks</caption><thead><tr><th>Job</th><th>Start</th><th>Finish</th><th>Wait</th><th>Response</th><th>Turnaround</th></tr></thead><tbody>${stats.map((s,i)=>`<tr><th>${name(i)}</th><td>${s.start}</td><td>${s.end}</td><td>${s.end-s.arrival-s.burst}</td><td>${s.start-s.arrival}</td><td>${s.end-s.arrival}</td></tr>`).join(\'\')}</tbody></table></div>\n    <p>Workshop input</p><code>${cpu} ${q} ${k} ${mem} ${tokens.join(\' \')}</code>`;\n    const ticks=[...output.querySelectorAll(\'.osstrip button\')];\n    let current=0;\n    function show(i){\n      current=i;\n      const s=steps[i];\n      ticks.forEach((b,j)=>b.setAttribute(\'aria-pressed\',i===j?\'true\':\'false\'));\n      get(\'prev\').disabled=i===0;get(\'next\').disabled=i===steps.length-1;\n      get(\'detail\').innerHTML=`<strong>Tick ${i} · ${s.owner<0?\'Idle\':name(s.owner)+\' reads \'+s.page+\' · \'+(s.hit?\'Hit\':\'Fault\')}</strong>\n      <div class="osframes">${Array.from({length:k},(_,j)=>\'<span>\'+(s.frames[j]||\'–\')+\'</span>\').join(\'\')}</div>\n      ${mem===\'LRU\'?\'Least to most recently used\':\'Oldest to newest load\'} · ${s.faults} faults so far`;\n    }\n    ticks.forEach((b,i)=>b.onclick=()=>show(i));\n    get(\'prev\').onclick=()=>show(current-1);get(\'next\').onclick=()=>show(current+1);\n    show(0);\n  }\n  form.onsubmit=e=>{e.preventDefault();run()};\n  get(\'cpu\').onchange=()=>{get(\'q\').disabled=get(\'cpu\').value!==\'RR\';if(get(\'q\').disabled)get(\'q\').value=1;run()};\n  for(const id of [\'jobs\',\'q\',\'k\',\'mem\'])get(id).onchange=run;\n  function preset(jobs,k,mem){\n    get(\'jobs\').value=jobs;get(\'cpu\').value=\'RR\';get(\'q\').disabled=false;get(\'q\').value=1;get(\'k\').value=k;get(\'mem\').value=mem;run();\n  }\n  get(\'demo\').onclick=()=>preset(\'0:AAA 0:BBB\',1,\'LRU\');\n  get(\'anomaly\').onclick=()=>preset(\'0:123412512345\',3,\'FIFO\');\n  run();\n}\n', 'main.py': 'import sys\nimport solution\n\ndef verify(model):\n    a=[(0,"AAA"),(0,"BB")]\n    assert model.schedule(a,"FCFS",2)==[0,0,0,1,1]\n    assert model.schedule(a,"SJF",1)==[1,1,0,0,0]\n    assert model.schedule(a,"RR",1)==[0,1,0,1,0]\n    assert model.schedule([(2,"A"),(4,"B")],"RR",3)==[None,None,0,None,1]\n    assert model.schedule([(0,"AAA"),(2,"B")],"RR",2)==[0,0,1,0]\n    assert model.schedule([(2,"A"),(0,"BBB")],"SJF",1)==[1,1,1,0]\n    assert model.schedule([(1,"X"),(1,"Y")],"SJF",1)==[None,0,1]\n    assert model.pages("ABAC",2,"FIFO")==[(False,"A"),(False,"AB"),(True,"AB"),(False,"BC")]\n    assert model.pages("ABAC",2,"LRU")==[(False,"A"),(False,"AB"),(True,"BA"),(False,"AC")]\n    for k,n in [(3,9),(4,10)]:\n        assert sum(not h for h,_ in model.pages("123412512345",k,"FIFO"))==n\n    assert model.pages("AAA",1,"LRU")==[(False,"A"),(True,"A"),(True,"A")]\n    print("PASS fixed scheduling, idle gaps, arrivals, ties and frame histories")\n\ndef report(model,jobs,cpu,q,k,mem):\n    trace=model.schedule(jobs,cpu,q)\n    pos=[0]*len(jobs)\n    refs=""\n    for t,i in enumerate(trace):\n        if i is None:\n            assert all(a>t or pos[j]==len(s) for j,(a,s) in enumerate(jobs))\n            continue\n        assert 0<=i<len(jobs) and jobs[i][0]<=t\n        refs+=jobs[i][1][pos[i]]\n        pos[i]+=1\n    assert pos==[len(s) for _,s in jobs]\n    print(cpu,mem,"CPU","".join("-" if j is None else chr(65+j) for j in trace))\n    print("Job  finish  wait  response")\n    for i,(arrival,s) in enumerate(jobs):\n        finish=len(trace)-trace[::-1].index(i)\n        print(chr(65+i),finish,finish-arrival-len(s),trace.index(i)-arrival)\n    hist=model.pages(refs,k,mem)\n    print("Pages",refs,"faults",sum(not h for h,_ in hist))\n    print("Frames", " ".join(("H" if h else "F")+":"+s for h,s in hist))\n\nline=" ".join(sys.argv[1:]) or ("" if sys.stdin.isatty() else sys.stdin.read().strip())\nargs=line.split()\nif args and args[0]=="CHECK":\n    import practice as model\n    args.pop(0)\nelse:\n    model=solution\nverify(model)\nif args:\n    try:\n        cpu,q,k,mem,*items=args\n        jobs=[(int(a),s) for a,s in (v.split(":") for v in items)]\n        if not (1<=len(jobs)<=6 and cpu in ("RR","FCFS","SJF") and mem in ("FIFO","LRU")\n                and 1<=int(q)<=24 and 1<=int(k)<=8 and all(0<=a<=30 and s.isascii()\n                and s.isalnum() and len(s)<=24 for a,s in jobs)):\n            raise ValueError()\n        report(model,jobs,cpu,int(q),int(k),mem)\n    except ValueError:\n        sys.exit("Example input: RR 2 3 LRU 0:ABAC 1:BC 4:AD")\nelse:\n    for q in (1,3):\n        report(model,[(0,"AAA"),(0,"BBB")],"RR",q,1,"LRU")\n', 'README.md': "# CodeQuest · Scheduler and memory lab\n\nOpen index.html in a recent browser with lab.js and lab.css alongside it. It works offline. For the coding project use Python 3 with assertions enabled. Run python main.py for the reference and python main.py CHECK for your implementation. In Workshop select main.py and use empty input or CHECK respectively. The starter fails until you implement both functions in practice.py.\n\n## Model\n\nOne CPU, one service tick per page character, no switch overhead, no I/O delay. Equal page labels denote shared physical data across jobs. Labels are case sensitive. Enter 1–6 jobs as arrival:pages using arrival 0–30 and 1–24 ASCII letters or digits. Jobs A through F follow input order. Quantum is 1–24 and frames 1–8.\n\nTry python main.py RR 2 3 LRU 0:ABAC 1:BC 4:AD or put the arguments in Workshop input. Prefix the arguments with CHECK to use practice.py. Policies are FCFS, nonpreemptive SJF and RR. Memory uses FIFO or LRU.\n\n## Implement independently\n\n1. schedule(jobs, policy, quantum) receives a list of (arrival, page_string) pairs. Return a list of zero-based job indices, with None for idle ticks from time zero. Admit arrivals in time then input order. Choose the earliest ready job for FCFS. SJF picks the shortest ready job and breaks ties by arrival then input order. RR admits arrivals up to and including the end of a slice before putting an unfinished job at the tail.\n2. pages(refs, capacity, policy) receives the merged page string without idle ticks. Return a list of (hit_boolean, frame_order_string) after each access. Keep the next victim first. On a FIFO hit leave order unchanged. On an LRU hit move the page to the end.\n3. Predict the demo timeline AABBAACC for the example above. Verify A finishes at 6, B at 4 and C at 8. Explain why page B at tick 2 is a hit. The frame display shows replacement order, not fixed physical frame numbers.\n4. Compare quantum 1 and 3 on 0:AAA 0:BBB with one frame. Record faults and B's response delay. Then compare three and four FIFO frames on 0:123412512345. Keep all other inputs fixed.\n5. Add tests for idle gaps and simultaneous arrival at the end of a quantum. Extend the model with dirty-page writebacks or an explicit I/O wait queue. Recalculate waiting time if jobs can block. Compare your work with solution.py after your own attempt.\n\nThis deterministic model teaches scheduling and page replacement. It makes no performance claim about a real kernel.\n", 'index.html': '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>CodeQuest · OS lab</title><link rel="stylesheet" href="lab.css"><style>body{background:#091521;color:#e5f2fa;font:16px system-ui;margin:0 auto;padding:3vw;max-width:960px}h1{font-size:clamp(24px,4vw,38px)}</style>\n<h1>Scheduler and memory lab</h1><main></main><script src="lab.js"></script><script>const root=document.querySelector(\'main\');root.innerHTML=osLabMarkup();osMount(root)</script></html>\n'}

CAPSTONES["se-studio"] = {'README.md': '# The last seat\n\nRun main.py with blank input. Both buyers see one free seat. In the first schedule both confirm and the last write hides the oversell. In the second, B sees that A changed the version and must reload. These deterministic schedules model a race without threads.\n\nRun with 2 7 1 7 1 8 1 9 1 to trace a retry and a sold-out request. The first integer is stock, then each pair is a request key and quantity.\n\nImplement Desk.book in practice.py. Nonpositive quantities return INVALID and reserve no key. A new valid request returns OK if it fits or FULL otherwise. Only a new OK consumes stock. Remember both decisions. An identical retry repeats the original decision and a changed positive quantity returns CONFLICT. Use main.py with CHECK to test your implementation. Compare with service.py afterwards.\n\nFor a design review, write the interleaving that lost a sale and explain why a nonnegative counter alone is insufficient. Design a transaction with a unique customer and request key, a conditional stock update and a saved decision. Decide what happens after a crash before the response. Show how your design prevents conflicting replays.\n\nThis model stores data only until the process exits. It does not process payments or provide concurrency control across real servers.\n', 'main.py': 'from service import Desk\n\ndef check(factory):\n    scenarios = [\n        (1, [(1,1),(2,1),(1,1)], ["OK","FULL","OK"], 0),\n        (3, [(2,2),(2,1),(3,1)], ["OK","CONFLICT","OK"], 0),\n        (0, [(1,1),(1,1),(1,2)], ["FULL","FULL","CONFLICT"], 0),\n        (2, [(2,0),(2,-1),(2,2)], ["INVALID","INVALID","OK"], 0),\n        (4, [(1,2),(1,2),(2,1)], ["OK","OK","OK"], 1)\n    ]\n    for stock, calls, wanted, left in scenarios:\n        desk = factory(stock)\n        actual = [desk.book(k,q) for k,q in calls]\n        if actual != wanted or desk.left != left:\n            print("Stock",stock,"calls",calls)\n            print("Expected",wanted,left,"received",actual,desk.left)\n            return\n    print("PASS 5 reservation scenarios")\n\ndef race():\n    # Both transactions read version zero before either commits.\n    for guarded in (False, True):\n        free, sold, version = 1, 0, 0\n        snapshots = [(free,version),(free,version)]\n        print("Version check" if guarded else "Stale writes")\n        for buyer,(available,seen) in zip("AB",snapshots):\n            if guarded and seen != version:\n                print(buyer,"RELOAD",free,"left")\n                continue\n            if available:\n                free = available - 1\n                version += 1\n                sold += 1\n                print(buyer,"confirmed")\n        print("confirmed",sold,"remaining",free,"balanced",sold+free == 1)\n\ntry:\n    line = input().strip()\nexcept EOFError:\n    line = ""\nif line == "CHECK":\n    from practice import Desk as Student\n    check(Student)\nelif not line:\n    race()\n    check(Desk)\nelse:\n    try:\n        stock,*parts = map(int,line.split())\n        if len(parts)%2:\n            raise ValueError()\n        desk = Desk(stock)\n        for k,q in zip(parts[::2],parts[1::2]):\n            print(k,q,desk.book(k,q),"remaining",desk.left)\n    except ValueError:\n        print("Use nonnegative stock and complete integer key quantity pairs.")\n', 'practice.py': 'class Desk:\n    def __init__(self, stock):\n        self.left = stock\n        self.records = {}\n\n    def book(self, key, quantity):\n        # Validate quantity before looking up the key.\n        # Replay matching decisions and reject changed requests.\n        # Record both success and refusal for new, valid requests.\n        # Decrease self.left only on a new success.\n        return "TODO"\n', 'service.py': '"""Sequential reference model. One caller owns the state for the entire decision."""\nclass Desk:\n    def __init__(self, stock):\n        if stock < 0:\n            raise ValueError("negative inventory")\n        self.left = stock\n        self.records = {}\n\n    def book(self, key, quantity):\n        if quantity <= 0:\n            return "INVALID"\n        if key in self.records:\n            old, result = self.records[key]\n            return result if old == quantity else "CONFLICT"\n        result = "FULL"\n        if quantity <= self.left:\n            self.left -= quantity\n            result = "OK"\n        self.records[key] = quantity, result\n        return result\n'}

CAPSTONES["bash-studio"] = {'README.md': "# Order ledger\n\nUse Bash 5 from this project's directory. In CodeQuest choose main.sh and run with blank input. It runs the reference implementation on four sample files. Each record is one uppercase letter followed by two digits, a colon and one to five digits for a nonnegative amount in paise.\n\nImplement report in practice.sh before reading ledger.sh. Keep the first valid amount per ID. A numeric repeat counts as a duplicate and a different amount counts as a conflict. Blank or malformed rows count as invalid. Include an unterminated final line. Print five space-separated numbers on one line in this order.\n\n1. Number of unique valid orders\n2. Sum in paise\n3. Number of matching duplicates\n4. Number of conflicts\n5. Number of invalid lines\n\nRun main.sh with CHECK as input to grade practice.sh. Add your own fixtures and expected lines. The test harness writes result.txt in its working directory. Workshop runs use temporary copies.\n\nRun main.sh with DATA as the first input line and your own rows below it to use the reference on standard input. After export, run bash main.sh from the project directory with input redirected from /dev/null for the demo, or use bash main.sh <<< CHECK in a Bash terminal.\n\nThe data format deliberately excludes CSV quoting, currencies, refunds and persistent storage. A global deduplication service would also need durable state.\n", 'broken.txt': 'a01:2\n\nX12:123456\n', 'ledger.sh': 'report() {\n    local id v row n total dup conflict bad\n    declare -A seen=()\n    n=0; total=0; dup=0; conflict=0; bad=0\n    while IFS= read -r row || [[ -n $row ]]; do\n     if [[ ! $row =~ ^([A-Z][0-9]{2}):([0-9]{1,5})$ ]]; then bad=$((bad+1)); continue; fi\n     id=${BASH_REMATCH[1]}; v=$((10#${BASH_REMATCH[2]}))\n     if [[ -z ${seen[$id]+yes} ]]; then\n      seen[$id]=$v; n=$((n+1)); total=$((total+v))\n     elif (( seen[$id]==v )); then dup=$((dup+1))\n     else conflict=$((conflict+1)); fi\n    done\n    echo "$n $total $dup $conflict $bad"\n}\n', 'main.sh': '# Run from the project directory with Bash 5.\nIFS= read -r mode || mode=DEMO\ncase $mode in\n  CHECK) source ./practice.sh ;;\n  *) source ./ledger.sh ;;\nesac\nif [[ $mode == DATA ]]; then\n    report\n    exit $?\nfi\nfailed=0\ncheck() {\n    local fixture=$1 expected=$2 actual\n    report < "$fixture" > result.txt\n    IFS= read -r actual < result.txt\n    if [[ $actual == "$expected" ]]; then\n        printf \'PASS %s   %s\\n\' "$fixture" "$actual"\n    else\n        printf \'FAIL %s   expected %s   got %s\\n\' "$fixture" "$expected" "$actual"\n        failed=1\n    fi\n}\ncheck sale.txt \'2 23 1 1 1\'\ncheck zeros.txt \'1 0 1 1 0\'\ncheck broken.txt \'0 0 0 0 3\'\ncheck mixed.txt \'3 100010 1 1 0\'\nexit "$failed"\n', 'mixed.txt': 'Z99:99999\nB00:10\nB00:010\nB00:9\nA00:1', 'practice.sh': 'report() {\n    # Read standard input one row at a time.\n    # Validate before using any text in arithmetic.\n    # Save only the first amount per order ID.\n    # Print accepted, total paise, duplicates, conflicts and bad rows.\n    echo TODO\n}\n', 'sale.txt': 'A01:008\nA01:8\nA01:9\nbad\nB02:15\n', 'zeros.txt': 'Z00:0\nZ00:00\nZ00:4\n'}
