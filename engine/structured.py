"""Restricted educational SQL and markup inspection. Executed in the existing jail.
SQL reads a fresh teaching database or edits its disposable inventory table. HTML/CSS output is a
structural report, not a browser layout engine. The browser preview is separate.
"""
import sqlite3, sys, re
from html.parser import HTMLParser
from pathlib import Path
class Markup(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.tags=[]; self.text=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'): self.skip+=1
        elif not self.skip: self.tags.append(tag)
    def handle_endtag(self,tag):
        if tag in ('script','style') and self.skip: self.skip-=1
    def handle_data(self,data):
        if not self.skip and data.strip(): self.text.append(' '.join(data.split()))
SCHEMA="""
CREATE TABLE students(name TEXT,score INTEGER,team TEXT);
CREATE TABLE customers(id INTEGER PRIMARY KEY,name TEXT NOT NULL,city TEXT,referrer INTEGER REFERENCES customers);
CREATE TABLE products(id INTEGER PRIMARY KEY,name TEXT NOT NULL,category TEXT,price INTEGER CHECK(price>=0),stock INTEGER CHECK(stock>=0));
CREATE TABLE orders(id INTEGER PRIMARY KEY,customer_id INTEGER REFERENCES customers,day TEXT NOT NULL,status TEXT NOT NULL);
CREATE TABLE items(order_id INTEGER REFERENCES orders,product_id INTEGER REFERENCES products,qty INTEGER CHECK(qty>0),unit_price INTEGER CHECK(unit_price>=0),PRIMARY KEY(order_id,product_id));
CREATE TABLE returns(order_id INTEGER,product_id INTEGER,qty INTEGER CHECK(qty>0),PRIMARY KEY(order_id,product_id),FOREIGN KEY(order_id,product_id) REFERENCES items);
CREATE TABLE inventory(sku TEXT PRIMARY KEY NOT NULL,qty INTEGER NOT NULL CHECK(typeof(qty)='integer' AND qty BETWEEN 0 AND 100));
"""
def sql_db(case='A'):
    db=sqlite3.connect(':memory:',isolation_level=None)
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA temp_store=MEMORY')
    db.executescript(SCHEMA)
    tables={
      'students':[('Asha',80,'red'),('Dev',65,'blue'),('Mira',95,'red'),('Ravi',70,'blue')],
      'customers':[(1,'Asha','Delhi',None),(2,'Dev','Ambala',1),(3,'Mira','Delhi',1),(4,'Ravi',None,2),(5,'Noor','Pune',None)],
      'products':[(1,'Dune','tee',899,6),(2,'Tide','tee',1199,0),(3,'Fern','tee',999,3),(4,'Loom','bag',499,8),(5,'Pearl','cap',499,2),(6,'Reed','bag',799,0)],
      'orders':[(11,1,'2026-01-02','paid'),(12,2,'2026-01-03','paid'),(13,1,'2026-01-11','paid'),(14,3,'2026-02-01','cancelled'),(15,4,'2026-02-03','paid'),(16,2,'2026-02-03','pending')],
      'items':[(11,1,2,850),(11,4,1,499),(12,2,1,1199),(13,3,1,999),(13,1,1,899),(14,5,2,499),(15,4,3,450),(16,3,1,999)],
      'returns':[(11,1,1),(15,4,1)],
      'inventory':[('S',2),('M',5),('L',0)]}
    if case=='B':
        tables.update(students=[('Asha',78,'blue'),('Ira',100,'green'),('Raj',80,'green'),('Dev',20,'red')],
           inventory=[('S',0),('M',4),('L',7)])
        tables['customers']+=[(6,'Ira','Pune',3)]
        tables['products']+=[(7,'Rose','scarf',250,10)]
        tables['orders']+=[(17,6,'2026-03-05','paid'),(18,1,'2026-03-08','pending')]
        tables['items']+=[(17,7,4,250),(17,2,1,1000),(18,1,2,899)]
        tables['returns']=[(17,7,4)]
        tables['products'][0]=(1,'Dune','tee',1000,1)
    if case=='C':
        tables.update(students=[('Zed',99,'red'),('Jia',72,'red'),('Ali',79,'blue')],
            customers=[(1,'Lee',None,None),(2,'Tara','Pune',None),(3,'Neel','Pune',2)],
            products=[(1,'Cove','bag',300,0),(2,'Sky','cap',300,1),(3,'Lake','tee',1200,5)],
            orders=[(21,2,'2026-03-01','paid'),(22,2,'2026-03-02','paid'),(23,1,'2026-03-02','pending')],
            items=[(21,2,1,250),(22,1,1,250),(23,3,2,1100)],returns=[],
            inventory=[('S',8),('M',0),('L',1)])
    for table,rows in tables.items():
        if rows:db.executemany('INSERT INTO '+table+' VALUES ('+','.join('?' for _ in rows[0])+')',rows)
    return db

SQL_FUNCS=set('count sum total avg min max upper lower length round coalesce abs typeof nullif ifnull trim substr replace instr printf like glob date strftime julianday row_number rank dense_rank lag lead first_value last_value ntile percent_rank cume_dist group_concat'.split())
def sql(code,mode=''):
    edit=mode in ('Edit A','Edit B','Edit C')
    case=mode[-1] if mode in ('B','C','Edit B','Edit C') else 'A'
    db=sql_db(case)
    def authorize(action,a,b,base,origin):
        if action in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ,sqlite3.SQLITE_RECURSIVE):return sqlite3.SQLITE_OK
        if action==sqlite3.SQLITE_FUNCTION and b in SQL_FUNCS:return sqlite3.SQLITE_OK
        if edit:
            if action in (sqlite3.SQLITE_TRANSACTION,sqlite3.SQLITE_SAVEPOINT):return sqlite3.SQLITE_OK
            if action in (sqlite3.SQLITE_INSERT,sqlite3.SQLITE_UPDATE,sqlite3.SQLITE_DELETE) and a=='inventory' and base=='main':return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY
    db.set_authorizer(authorize)
    db.set_progress_handler(lambda:1,150000)
    if hasattr(db,'setlimit'): db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536)
    try:
        if edit:
            db.executescript(code)
            if db.in_transaction:raise ValueError('Finish the transaction with COMMIT or ROLLBACK.')
            code='SELECT sku,qty FROM inventory ORDER BY sku'
        for row in db.execute(code):print(' | '.join('NULL' if v is None else str(v) for v in row))
    finally:db.close()
def html(code):
    m=Markup();m.feed(code);m.close();print('Tags: '+', '.join(m.tags));print('Text: '+' | '.join(m.text))
# Optional source-level checks for exercises with explicit closing tags.
# Never load linked resources or evaluate markup.
import json
class Outline(HTMLParser):
    void=set('area base br col embed hr img input link meta param source track wbr'.split())
    boolean=set('required checked disabled multiple readonly selected controls open hidden defer reversed default novalidate'.split())
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[];self.events=[];self.attributes=[];self.ids=set()
    def handle_decl(self,decl):
        self.events.append(['!',decl.lower().strip()])
    def handle_starttag(self,tag,attrs):
        if len(self.stack)>=100: raise ValueError('Reduce nesting to 100 levels.')
        a={}
        for key,value in attrs:
            if key in a: raise ValueError('Duplicate attribute '+key+' on '+tag)
            v=value or ''
            if key in self.boolean:
                if v.lower() not in ('',key): raise ValueError('Use a bare boolean attribute for '+key)
                v=True
            if key=='id':
                if not v or v in self.ids or any(c.isspace() for c in v):raise ValueError('Use unique, nonempty IDs without spaces.')
                self.ids.add(v)
            a[key]=v
        self.events.append(['+',tag]);self.attributes.append([tag,a])
        if tag not in self.void:self.stack.append(tag)
    def handle_startendtag(self,tag,attrs):
        if tag not in self.void:raise ValueError('Use an explicit closing tag for '+tag)
        self.handle_starttag(tag,attrs)
    def handle_endtag(self,tag):
        if not self.stack or self.stack[-1]!=tag:
            raise ValueError('Unexpected </'+tag+'>'+('. Close <'+self.stack[-1]+'> first.' if self.stack else ''))
        self.stack.pop();self.events.append(['-',tag])
    def handle_data(self,data):
        value=' '.join(data.split())
        if value:self.events.append(['text',value])
    def validate_attributes(self):
        targets = {a['id']: (tag, a) for tag, a in self.attributes if 'id' in a}
        for tag, attrs in self.attributes:
            if tag == 'img' and 'alt' not in attrs:
                raise ValueError('Give each image an alt attribute. Use alt="" for decoration.')
            for attr in ('aria-labelledby', 'aria-describedby', 'aria-controls', 'headers'):
                if attr not in attrs:
                    continue
                refs = attrs[attr].split()
                if not refs or any(ref not in targets for ref in refs):
                    raise ValueError(f'Check the IDs referenced by {attr} on <{tag}>.')
                if attr == 'headers' and any(targets[ref][0] != 'th' for ref in refs):
                    raise ValueError('The headers attribute must refer to table header cells.')
            if tag == 'label' and 'for' in attrs:
                control, options = targets.get(attrs['for'], (None, {}))
                if (control not in ('input','textarea','select','button','output','meter','progress')
                        or control == 'input' and options.get('type','').lower() == 'hidden'):
                    raise ValueError('Match the label for attribute to the ID of a visible form control.')
            href = attrs.get('href','')
            if tag == 'a' and href.startswith('#') and len(href)>1 and href[1:] not in targets:
                raise ValueError('Match the fragment link to an ID in this exercise.')
    def report(self,mode):
        if self.stack:raise ValueError('Missing end tag for '+self.stack[-1])
        return json.dumps(self.events if mode=='Structure' else self.attributes,sort_keys=True,ensure_ascii=False)
def inspect_html(code,mode):
    if mode not in ('Structure','Attributes'):return html(code)
    parser=Outline();parser.feed(code);parser.close()
    report=parser.report(mode)
    if mode=='Attributes':
        parser.validate_attributes()
    print(report)

def validate_selector(head):
    """Validate the selector subset used in the exercises, including grouped selectors."""
    pairs = {')':'(', ']':'['}
    stack = []
    for char in head:
        if char in '([':
            stack.append(char)
        elif char in pairs and (not stack or stack.pop() != pairs[char]):
            raise ValueError('Close selector brackets in the order they were opened.')
    if stack:
        raise ValueError('Close the selector brackets.')
    for attr in re.findall(r'\[([^\]]*)\]', head):
        if not re.fullmatch(r'\s*[-_a-zA-Z][\w-]*(?:\s*[~*]?=\s*[\w-]+)?\s*', attr):
            raise ValueError('Check the attribute name and value inside the selector brackets.')
    if re.search(r'(?:^|,|\()\s*(?:,|\)|$)|(?:^|,)\s*[>+~]|[>+~]\s*(?:[>+~,)]|$)',head):
        raise ValueError('Place a selector on each side of a comma or combinator.')
    if re.search(r'[.#](?![a-zA-Z_-])|:{3}|:(?![:a-zA-Z_-])',head):
        raise ValueError('Check class, ID and pseudo-class names.')


def css_rules(code):
    """Source reports for the course subset, without loading resources."""
    code=re.sub(r'/\*.*?\*/',' ',code,flags=re.S)
    if '/*' in code or '*/' in code: raise ValueError('Check comment boundaries.')
    groups=[]; result=[]; pos=0
    for m in re.finditer('[{}]',code):
        if m.start()<pos: continue
        chunk=code[pos:m.start()].strip();pos=m.end()
        if m[0]=='}':
            if not groups or chunk: raise ValueError('Unexpected closing brace or missing selector.')
            groups.pop();continue
        head=' '.join(chunk.split())
        if not head or head.count('(')!=head.count(')') or head.count('[')!=head.count(']'):
            raise ValueError('Check selector and brackets.')
        if head.startswith('@'):
            if len(groups)>=6 or not re.fullmatch(r'@(media|supports|container|layer|keyframes) [\w. (),:%/-]+',head):
                raise ValueError('Unsupported group. Use media, supports, container, layer or keyframes.')
            groups.append(head);continue
        if not re.fullmatch(r'[\w.# ,>:+~*%()\[\]=-]+',head):raise ValueError('Unsupported selector')
        validate_selector(head)
        end=code.find('}',pos)
        if end<0 or '{' in code[pos:end]:raise ValueError('Close the rule before starting another.')
        pairs=[]
        for part in code[pos:end].split(';'):
            if not part.strip():continue
            key,sep,v=part.partition(':');key=key.strip();v=' '.join(v.split())
            if not sep or not re.fullmatch(r'(?:--[\w-]+|[a-zA-Z-]+)',key) or not v or v.count('(')!=v.count(')'):
                raise ValueError('Check property, colon, value and parentheses.')
            pairs.append((key if key.startswith('--') else key.lower(),v))
        if not pairs: raise ValueError('Add a declaration.')
        result.append((' / '.join(groups+[head]),pairs))
        pos=end+1
    if groups or code[pos:].strip():raise ValueError('Check unclosed group or trailing text.')
    return result

def css(code,mode=''):
    for path,pairs in css_rules(code):
        if mode=='Selectors':print(path)
        elif mode=='Properties':print(', '.join(k for k,v in pairs))
        else:print(path+' => '+'; '.join(k+': '+v for k,v in pairs))
if __name__=='__main__':
    try: {'sql':lambda code:sql(code,sys.stdin.read().strip()),'html':lambda code:inspect_html(code,sys.stdin.read().strip()),'css':lambda code:css(code,sys.stdin.read().strip())}[sys.argv[1]](Path(sys.argv[2]).read_text(encoding='utf-8'))
    except (ValueError,sqlite3.Error) as e: print(str(e),file=sys.stderr);sys.exit(1)
