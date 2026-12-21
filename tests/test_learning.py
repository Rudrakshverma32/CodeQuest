"""Phase 4 learning checks using disposable progress only."""
import contextlib
from datetime import date, timedelta
import io
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import Store, REVISION, LESSONS, make_server
from engine.constraints import check_python
from engine.jobs import EXERCISES, Coding, normalize, public_exercises
from engine.mentor import Mentor, retrieve
from engine.revision import Revision, schedule
from engine.runner import result
from engine.structured import css, css_rules, inspect_html


class LearningTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/'practice.db'
        self.store = Store(self.path)
        self.coding = Coding(self.store)
        self.revision = Revision(self.store, REVISION)

    def test_ten_missions(self):
        constrained = {i:e for i,e in EXERCISES.items() if e.get('constraints')}
        self.assertEqual(len(constrained), 10)
        public = public_exercises()
        for ident, ex in constrained.items():
            with self.subTest(ident=ident):
                self.assertFalse(check_python(ex['solution'], ex['constraints']))
                self.assertTrue(check_python('# '+ex['solution'].replace('\n','\n# '), ex['constraints']))
                self.assertTrue(public[ident]['requirements'])
                self.assertFalse({'tests','solution'} & public[ident].keys())

    def test_syntax_not_strings(self):
        self.assertTrue(check_python('print("for")', {'require':['for']}))
        self.assertTrue(check_python('def f():\n def nested(): f()', {'require':['recursion']}))
        self.assertTrue(check_python('builtins.sum([])', {'forbid_builtins':['sum']}))
        self.assertTrue(check_python('def broken(', {'function':'broken'}))
        self.assertFalse(check_python('obj.sum([])', {'forbid_builtins':['sum']}))
        self.assertTrue(check_python('class A:\n pass\ndef deposit(): pass', {'method':'A.deposit'}))

    def test_grading_credit(self):
        ident = 'py-loop'
        ex = EXERCISES[ident]
        def grade(source, mode='submit'):
            self.coding.change(ident,'save',source)
            job = {'lesson':ident,'cancel':threading.Event(),'mode':mode}
            outputs = [dict(result('OK'),stdout=t['expected']) for t in ex['tests']]
            with patch('engine.jobs.run',side_effect=outputs):
                return self.coding.worker(job,source,'')
        wrong = 'print(sum(range(int(input())+1)))'
        self.assertEqual(grade(wrong,'run')['status'],'OK')
        reply = grade(wrong)
        self.assertEqual(reply['status'],'Wrong Answer')
        self.assertEqual(reply['passed'],len(ex['tests']))
        self.assertIn('sum()',reply['stderr'])
        self.assertEqual(self.coding.state()[ident]['solved'],0)
        self.assertEqual(grade(ex['solution'])['status'],'Accepted')
        self.assertEqual(self.coding.state()[ident]['solved'],1)

    def test_markup_relationships(self):
        for code in ['<label for="box">X</label><div id="box"></div>', '<img src="x">',
                     '<a href="#missing">Link</a>', '<p aria-labelledby="x">Text</p>',
                     '<div id="x"></div><td headers="x">1</td>']:
            with self.subTest(code=code), self.assertRaises(ValueError):
                inspect_html(code,'Attributes')
        with contextlib.redirect_stdout(io.StringIO()):
            inspect_html('<label for="x">X</label><input id="x"><img src="x" alt="">','Attributes')

    def test_css_selectors(self):
        for selector in ['.a,,b','a > > b', 'a,', '#', '.123bad', '[=x]', 'p:where([x)]', 'a:']:
            with self.subTest(selector=selector), self.assertRaises(ValueError):
                css_rules(selector+' { color: red }')
        self.assertTrue(css_rules(':where(.x, .y) > [data-pick] { color: red }'))

    def test_all_web_reference_cases(self):
        count=0
        for ident, ex in EXERCISES.items():
            if ex['language'] not in ('html','css'):
                continue
            for case in ex['tests']:
                with self.subTest(ident=ident, mode=case['input']):
                    with contextlib.redirect_stdout(io.StringIO()) as output:
                        (css if ex['language']=='css' else inspect_html)(ex['solution'],case['input'])
                    self.assertEqual(normalize(output.getvalue()),normalize(case['expected']))
                    count+=1
        self.assertEqual(count,312)

    def test_intervals_and_lapses(self):
        day=date(2028,2,28)
        first=schedule(None,4,day)
        self.assertEqual(first['due'],'2028-02-29')
        second=schedule(first,4,day+timedelta(days=1))
        third=schedule(second,5,day+timedelta(days=7))
        self.assertEqual((second['interval_days'],third['interval_days']),(6,15))
        self.assertGreater(third['ease'],second['ease'])
        lapse=schedule(third,1,day+timedelta(days=22))
        self.assertEqual((lapse['interval_days'],lapse['repetitions']),(0,0))
        for _ in range(10):
            lapse=schedule(lapse,1,day)
        self.assertEqual(lapse['ease'],1.3)
        for bad in (True,0,2,6,'4'):
            with self.assertRaises(ValueError):
                schedule(None,bad,day)

    def test_migration_and_backup(self):
        self.store.action('py-hello','notes','保存')
        with self.store.connect() as db:
            # Simulate a profile from before the scheduler by copying only
            # the original progress table into a new database.
            legacy=self.path.with_name('legacy.db')
            with contextlib.closing(sqlite3.connect(legacy)) as old:
                old.execute(db.execute("SELECT sql FROM sqlite_master WHERE name='progress'").fetchone()[0])
                old.execute("INSERT INTO progress(lesson,notes) VALUES ('py-hello','保存')")
                old.commit()
        store=Store(legacy)
        service=Revision(store,REVISION)
        payload={'action':'migrate','known':{'py-loop':True,'py-if':False}}
        state=service.change(payload)
        self.assertGreater(state['cards']['py-loop']['due'],state['today'])
        self.assertEqual(state['cards']['py-if']['due'],state['today'])
        rate={'action':'rate','lesson':'py-if','grade':4,'reviews':0}
        card=service.change(rate)['card']
        self.assertEqual(service.change(payload)['cards']['py-if'],card)
        with self.assertRaises(ValueError):
            service.change(rate)
        backup=legacy.with_name('copy.db')
        with store.connect() as db, contextlib.closing(sqlite3.connect(backup)) as copy:
            db.backup(copy)
        restored=Store(backup)
        self.assertEqual(restored.state()['py-hello']['notes'],'保存')
        self.assertEqual(Revision(restored,REVISION).state()['cards']['py-if'],card)

    def test_revision_http(self):
        server=make_server(0,self.path)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base=f'http://127.0.0.1:{server.server_port}'
        def call(path,payload=None,origin=base):
            data=json.dumps(payload).encode() if payload is not None else None
            req=Request(base+path,data=data,headers={'Content-Type':'application/json','Origin':origin})
            with urlopen(req,timeout=20) as response:
                return json.load(response)
        action={'action':'rate','lesson':'py-if','grade':3,'reviews':0}
        with self.assertRaises(HTTPError) as denied:
            call('/api/revision',action,'https://example.org')
        self.assertEqual(denied.exception.code,403)
        for payload in [[],dict(action,lesson='unknown'),dict(action,grade=5.0),
                        {'action':'migrate','known':{'py-loop':'false'}}]:
            with self.assertRaises(HTTPError) as invalid:
                call('/api/revision',payload)
            self.assertEqual(invalid.exception.code,400)
        card=call('/api/revision',action)['card']
        exported=call('/api/revision/export')
        self.assertEqual(exported['cards']['py-if'],card)
        self.assertEqual(call('/api/bootstrap')['review_state']['cards'],exported['cards'])

    def test_offline_mentor(self):
        for query,expected in [('binary searches','Binary search'),('hashmaps','Python dictionaries'),
                               ('breadth-first search','Graphs and traversal'),
                               ('memoisation','Dynamic programming'),('slicing','Python lists and slicing'),
                               ('I do not understand recursion','Recursion and backtracking')]:
            with self.subTest(query=query):
                self.assertEqual(retrieve(query,'general')[0]['title'],expected)
        for query in ('not recursion but binary search','binary search without recursion',
                      "don't explain recursion, explain binary search"):
            self.assertEqual([x['title'] for x in retrieve(query,'general')],['Binary search'])
        mentor=Mentor(self.store,LESSONS,EXERCISES)
        ambiguous=mentor.answer({'question':'Explain classes'})
        self.assertIn('Which language',ambiguous['sections'][0]['title'])
        named=mentor.answer({'question':'Explain Java classes'})
        self.assertEqual(named['sections'][0]['title'],'Java classes and main')
        self.assertEqual(named,mentor.answer({'question':'Explain Java classes'}))
