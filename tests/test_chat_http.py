import json
import threading
import unittest
import urllib.request
import urllib.error
from test_chat import m

class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=m.ChatService(':memory:',lambda _:123,'test-only-header-verification-long-enough','owner','private')
        cls.server=m.ThreadingHTTPServer(('127.0.0.1',0),m.handler(cls.s,{'https://portfolio.example'}))
        cls.url='http://127.0.0.1:'+str(cls.server.server_port)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.thread.join();cls.s.db.close()
    def request(self,path,method='GET',data=None,token='',origin='https://portfolio.example',extra=None):
        headers={'Content-Type':'application/json'}
        if origin:headers['Origin']=origin
        if token:headers['Authorization']='Bearer '+token
        headers.update(extra or {})
        req=urllib.request.Request(self.url+path,method=method,data=json.dumps(data).encode() if data is not None else None,headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=2) as r:return r.status,json.loads(r.read() or b'{}'),r.headers
        except urllib.error.HTTPError as e:
            result=(e.code,json.loads(e.read()),e.headers);e.close();return result
    def test_cors_rejection(self):self.assertEqual(self.request('/sessions','POST',{'name':'n'},origin='https://attacker.example')[0],403)
    def test_no_origin_rejection(self):self.assertEqual(self.request('/messages',origin='')[0],403)
    def test_preflight(self):
        code,_,headers=self.request('/messages','OPTIONS');self.assertEqual(code,204);self.assertEqual(headers['Access-Control-Allow-Origin'],'https://portfolio.example')
    def test_unauthenticated_read(self):self.assertEqual(self.request('/messages')[0],401)
    def test_webhook_without_secret(self):self.assertEqual(self.request('/telegram/webhook','POST',{},origin='')[0],403)
    def test_content_type(self):self.assertEqual(self.request('/sessions','POST',{'name':'n'},extra={'Content-Type':'text/plain'})[0],415)
    def test_end_to_end_mock_routing(self):
        code,a,_=self.request('/sessions','POST',{'name':'A'});self.assertEqual(code,200)
        _,b,_=self.request('/sessions','POST',{'name':'B'})
        code,msg,headers=self.request('/messages','POST',{'text':'hello','requestId':'request-id-http-001'},a['token']);self.assertEqual(code,200);self.assertEqual(msg['status'],'delivered');self.assertEqual(headers['Cache-Control'],'no-store')
        update={'update_id':300,'message':{'from':{'id':'owner'},'chat':{'id':'private'},'reply_to_message':{'message_id':123},'text':'Reply'}}
        self.assertEqual(self.request('/telegram/webhook','POST',update,origin='',extra={'X-Telegram-Bot-Api-Secret-Token':self.s.webhook_secret})[0],200)
        self.assertEqual(len(self.request('/messages',token=a['token'])[1]['messages']),2)
        self.assertEqual(self.request('/messages',token=b['token'])[1]['messages'],[])
        self.assertEqual(self.request('/session','DELETE',token=a['token'])[0],200)
        self.assertEqual(self.request('/messages',token=a['token'])[0],401)
if __name__=='__main__':unittest.main()
