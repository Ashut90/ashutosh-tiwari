import importlib.util
import pathlib
import unittest
spec=importlib.util.spec_from_file_location('chat_service',pathlib.Path(__file__).resolve().parents[1]/'backend/chat_service.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class ChatTests(unittest.TestCase):
    def setUp(self):
        self.sent=[];self.clock=[1000]
        def deliver(text):self.sent.append(text);return len(self.sent)
        self.s=m.ChatService(':memory:',deliver,'test-only-verification-value-long-enough','owner-user','owner-chat',lambda:self.clock[0])
        self.a=self.s.create({'name':'Recruiter A','email':''},'a')['token']
        self.b=self.s.create({'name':'Recruiter B'},'b')['token']
    def tearDown(self):self.s.db.close()
    def error(self,status,fn,*args):
        with self.assertRaises(m.APIError) as c:fn(*args)
        self.assertEqual(c.exception.status,status)
    def message(self,token=None,rid='request-id-00000001',text='Hello'):
        return self.s.send(token or self.a,{'requestId':rid,'text':text})
    def update(self,uid=1,reply=1):
        return {'update_id':uid,'message':{'from':{'id':'owner-user'},'chat':{'id':'owner-chat'},'reply_to_message':{'message_id':reply},'text':'Hello back'}}
    def test_session_isolation_and_hashed_storage(self):
        self.message();self.assertEqual(len(self.s.list_messages(self.a)['messages']),1)
        self.assertEqual(self.s.list_messages(self.b)['messages'],[])
        self.error(401,self.s.list_messages,'incorrect-session-token-xxxxxxxx')
        self.assertNotIn(self.a,[r[0] for r in self.s.db.execute('SELECT token_hash FROM sessions')])
    def test_idempotent_submission(self):
        self.assertEqual(self.message(),self.message());self.assertEqual(len(self.sent),1)
        self.error(409,self.message,self.a,'request-id-00000001','Changed')
    def test_failed_delivery_and_retry(self):
        original=self.s.transport
        def fail(_):raise TimeoutError('transport detail must not be returned')
        self.s.transport=fail;self.error(502,self.message)
        self.assertEqual(self.s.list_messages(self.a)['messages'][0]['status'],'failed')
        self.s.transport=original;self.message()
        self.assertEqual(len(self.s.list_messages(self.a)['messages']),1)
        self.assertEqual(len(self.sent),1)
    def test_owner_reply_routing_and_deduplication(self):
        self.message();self.message(self.b,'request-id-00000002')
        self.s.webhook(self.s.webhook_secret,self.update())
        self.s.webhook(self.s.webhook_secret,self.update())
        self.assertEqual([x['sender'] for x in self.s.list_messages(self.a)['messages']],['visitor','owner'])
        self.assertEqual(len(self.s.list_messages(self.b)['messages']),1)
    def test_webhook_requires_secret(self):self.error(403,self.s.webhook,'wrong',self.update())
    def test_unauthorized_sender(self):
        u=self.update();u['message']['from']['id']='attacker';self.error(403,self.s.webhook,self.s.webhook_secret,u)
    def test_unauthorized_chat(self):
        u=self.update();u['message']['chat']['id']='other-chat';self.error(403,self.s.webhook,self.s.webhook_secret,u)
    def test_forged_reply_reference(self):self.error(404,self.s.webhook,self.s.webhook_secret,self.update(reply=999))
    def test_input_limits(self):
        for text in ['', 'x'*2001, '\x00']:
            self.error(400,self.message,self.a,'request-id-00000001',text)
        self.error(400,self.s.create,{'name':'n','email':'not-an-email'},'c')
        self.error(400,self.message,self.a,'short','hello')
    def test_plain_text_not_html(self):
        text='<script>alert(1)</script>';self.message(text=text)
        self.assertEqual(self.s.list_messages(self.a)['messages'][0]['text'],text)
        self.assertIn(text,self.sent[0])
    def test_rate_limit(self):
        for i in range(10):self.message(rid='request-id-'+str(i).zfill(8))
        self.error(429,self.message,self.a,'request-id-limit-999','extra')
    def test_retention(self):
        self.message();self.clock[0]+=7*86400+1
        self.error(401,self.s.list_messages,self.a)
        self.assertEqual(self.s.db.execute('SELECT COUNT(*) FROM messages').fetchone()[0],0)
        self.assertEqual(self.s.db.execute('SELECT COUNT(*) FROM notifications').fetchone()[0],0)
    def test_delete_conversation(self):
        self.message();self.s.delete(self.a)
        self.error(401,self.s.list_messages,self.a)
        self.error(404,self.s.webhook,self.s.webhook_secret,self.update())
    def test_session_creation_limit(self):
        for _ in range(5):self.s.create({'name':'n'},'new-ip')
        self.error(429,self.s.create,{'name':'n'},'new-ip')
if __name__=='__main__':unittest.main()
