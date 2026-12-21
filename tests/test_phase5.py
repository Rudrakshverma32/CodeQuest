import json
import sqlite3
import tempfile
import threading
import time
import unittest
from pathlib import Path

from app import LESSONS, REVISION, Store, make_server
from engine.jobs import Coding
from engine.revision import Revision
from engine.transfer import Transfer
from engine.workshop import Workshop


class ProfileTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)/'progress.sqlite3'
        self.store = Store(self.path)
        self.coding = Coding(self.store)
        ws = Workshop(self.store)
        reviews = Revision(self.store, REVISION)
        self.transfer = Transfer(self.coding, LESSONS, reviews.ids)
        self.store.action('py-loop', 'submit', LESSONS['py-loop']['answer'])
        self.coding.change('py-loop', 'save', 'print("hello")')
        reviews.change(dict(action='rate', lesson=REVISION[0]['id'], grade=1, reviews=0))
        project = ws.create('Demo', {str(i)+'.py':'#'*23000 for i in range(4)})
        ws.change(dict(action='snapshot', id=project['id'], rev=1))
        self.profile = dict(self.transfer.export(), web={'html':'<p>Hi</p>', 'css':''})

    def restore(self, confirm=True):
        text = json.dumps(self.profile)
        self.assertGreater(len(text), 180000)
        post = self.transfer.upload
        token = post(dict(action='begin'))['token']
        for i in range(0, len(text), 28000):
            post(dict(action='append', index=i//28000, token=token, part=text[i:i+28000]))
        return post(dict(action='restore', token=token, confirm=confirm))

    def test_full_restore(self):
        self.store.action('py-loop','notes','new')
        self.assertTrue(all(self.profile['tables'].values()))
        self.assertEqual(self.restore()['web'], self.profile['web'])
        self.assertEqual(self.transfer.export()['tables'], self.profile['tables'])
        self.assertEqual(len(list(self.path.parent.glob('backups/*.sqlite3'))), 1)

    def test_reject_and_rollback(self):
        original = self.transfer.export()
        with self.assertRaises(ValueError):
            self.restore(False)
        rows = self.profile['tables']['progress']
        rows.append(rows[0])
        with self.assertRaises(sqlite3.IntegrityError):
            self.restore()
        rows.pop()
        rows[0]['lesson']='unknown'
        with self.assertRaises(ValueError):
            self.restore()
        self.assertEqual(self.transfer.export(), original)

    def test_startup_retention(self):
        for i in range(7):
            self.store.action('py-loop','notes',str(i))
            with make_server(0,self.path):
                pass
        saved=sorted(self.path.parent.glob('backups/*.sqlite3'))
        self.assertEqual([Store(path).state()['py-loop']['notes'] for path in saved], list('23456'))

    def test_queue_order_and_cancel(self):
        gate = threading.Event()
        order = []
        def task(job):
            gate.wait(3)
            order.append(job['mode'])
            return {'status':'OK'}
        jobs=[self.coding.enqueue(task,mode=i)['job'] for i in range(4)]
        self.assertTrue(self.coding.poll(jobs[1])['queued'])
        self.assertEqual(self.coding.poll(jobs[1],True)['result']['status'],'Cancelled')
        gate.set()
        for _ in range(200):
            if self.coding.poll(jobs[-1])['done']:
                break
            time.sleep(.01)
        self.assertEqual(order,[0,2,3])
