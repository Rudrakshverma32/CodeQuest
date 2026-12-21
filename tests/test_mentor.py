import unittest,tempfile,sys,threading,json,urllib.request,urllib.error
from pathlib import Path
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import Store,LESSONS,make_server
from engine.jobs import Coding,EXERCISES
from engine.mentor import Mentor,LocalModel,KNOWLEDGE,review,NoRedirect
class MentorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=Store(Path(self.tmp.name)/'db');self.coding=Coding(self.store);self.model=Mock();self.mentor=Mentor(self.store,LESSONS,EXERCISES,self.model)
    def tearDown(self):self.tmp.cleanup()
    def test_retrieval(self):
        self.assertEqual(len(KNOWLEDGE),30); r=self.mentor.answer({'question':'How does binary search work?'});self.assertEqual(r['sections'][0]['title'],'Binary search');self.assertEqual(r['mode'],'offline');self.assertEqual(r['links'][0]['id'],'dsa-binary');self.model.ask.assert_not_called()
        self.assertIn('No matching',self.mentor.answer({'question':'qwertyuiop'})['sections'][0]['title'])
    def test_error_and_hint(self):
        r=self.mentor.answer({'mode':'debug','error':'NameError: name x is not defined'});self.assertEqual(r['sections'][0]['title'],'Unknown identifier');r=self.mentor.answer({'mode':'hint','lesson':'py-vars'});self.assertIn(EXERCISES['py-vars']['hints'][0],r['sections'][0]['text']);self.assertNotIn('solution',r);self.assertNotIn('tests',r);self.assertEqual(self.coding.state(),{})
    def test_review_not_execution(self):
        path=Path(self.tmp.name)/'never';r=self.mentor.answer({'mode':'review','language':'python','code':f'open({str(path)!r},"w").write("x")\ndef f(x=[]):\n    return x\n'});self.assertFalse(path.exists());self.assertIn('mutable default',r['sections'][0]['text']);self.assertIn('parser',review('python','if:')[0]);self.assertIn('gets',review('c','gets(s);')[0]);self.assertIn('strict equality',review('javascript','x == 1')[0])
    def test_recommendation(self):
        with self.store.connect() as db: db.execute("INSERT INTO coding(lesson,attempts,solved) VALUES ('py-generator',2,0)")
        self.assertEqual(self.mentor.answer({'mode':'practice','language':'python'})['links'][0]['id'],'py-generator')
    def test_model_consent_and_fallback(self):
        with self.assertRaises(ValueError):self.mentor.answer({'model':'test'})
        self.model.ask.assert_not_called();self.model.ask.return_value='Try an example';r=self.mentor.answer({'model':'test','consent':True,'lesson':'py-vars','mode':'hint'});self.assertEqual(r['mode'],'local-model');self.assertEqual(r['model_answer'],'Try an example');payload=json.loads(self.model.ask.call_args.args[1]);self.assertNotIn('tests',payload);self.assertNotIn('solution',payload);self.model.ask.side_effect=OSError();r=self.mentor.answer({'model':'test','consent':True});self.assertEqual(r['mode'],'offline');self.assertIn('model_warning',r)
    def test_validation(self):
        for p in [[],{'mode':'run'},{'lesson':'unknown'},{'language':'unknown'},{'question':'x'*2001},{'code':1}]:
            with self.assertRaises(ValueError):self.mentor.answer(p)
    def test_model_protocol_mock(self):
        m=LocalModel();m.call=Mock(side_effect=[{'models':[{'name':'local:latest'},{'name':'remote-cloud:latest'}]},{'response':'hello'}]);self.assertEqual(m.ask('local:latest','test'),'hello');self.assertEqual(m.call.call_args.args[0],'/api/generate');self.assertFalse(m.call.call_args.args[1]['stream']);self.assertEqual(m.call.call_args.args[1]['keep_alive'],0)
        with self.assertRaises(ValueError):NoRedirect().redirect_request(None,None,None,None,'https://example.com')
    def test_http(self):
        s=make_server(0,Path(self.tmp.name)/'httpdb');t=threading.Thread(target=s.serve_forever,daemon=True);t.start();url=f'http://127.0.0.1:{s.server_port}'
        try:
            def post(payload,origin=None):
                req=urllib.request.Request(url+'/api/mentor/ask',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json',**({'Origin':origin} if origin else {})});return json.load(urllib.request.urlopen(req))
            self.assertEqual(post({'mode':'debug','error':'ZeroDivisionError'})['sections'][0]['title'],'Division by zero')
            with self.assertRaises(urllib.error.HTTPError) as e:post({'question':'test'},'https://evil.test')
            self.assertEqual(e.exception.code,403)
            with urllib.request.urlopen(url+'/api/mentor/status') as r:self.assertIn('available',json.load(r))
        finally:s.shutdown();s.server_close();t.join()
