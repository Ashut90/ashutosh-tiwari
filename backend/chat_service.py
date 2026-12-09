"""Private chat service. Deploy separately from GitHub Pages behind HTTPS.
No secrets are returned to clients or written to logs.
"""
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class APIError(Exception):
    def __init__(self, status, code): self.status, self.code = status, code

class ChatService:
    def __init__(self, database, transport, webhook_secret, owner_user, owner_chat, now=time.time):
        if len(webhook_secret) < 32: raise ValueError('Webhook verification secret must contain at least 32 characters')
        self.db = sqlite3.connect(database, check_same_thread=False)
        if database != ':memory:': os.chmod(database, 0o600)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.transport, self.webhook_secret = transport, webhook_secret
        self.owner_user, self.owner_chat, self.now = str(owner_user), str(owner_chat), now
        self.db.executescript('''
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, token_hash TEXT UNIQUE, name TEXT, email TEXT, expires REAL);
        CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, session TEXT REFERENCES sessions(id) ON DELETE CASCADE, request_id TEXT, sender TEXT, text TEXT, created REAL, status TEXT, UNIQUE(session,request_id));
        CREATE TABLE IF NOT EXISTS notifications(telegram_id INTEGER PRIMARY KEY, session TEXT REFERENCES sessions(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS updates(id INTEGER PRIMARY KEY, created REAL);
        CREATE TABLE IF NOT EXISTS limits(key TEXT, created REAL);
        CREATE INDEX IF NOT EXISTS limits_key ON limits(key,created);
        ''')
        self.db.commit()

    def cleanup(self):
        now = self.now()
        with self.db:
            self.db.execute('DELETE FROM sessions WHERE expires <= ?', (now,))
            self.db.execute('DELETE FROM limits WHERE created < ?', (now-3600,))
            self.db.execute('DELETE FROM updates WHERE created < ?', (now-7*86400,))

    def rate(self, key, count, window):
        total = self.db.execute('SELECT COUNT(*) FROM limits WHERE key=? AND created>?', (key,self.now()-window)).fetchone()[0]
        if total >= count: raise APIError(429,'rate_limited')
        self.db.execute('INSERT INTO limits VALUES(?,?)',(key,self.now()));self.db.commit()

    @staticmethod
    def field(data, name, limit, required=True):
        value=data.get(name,'')
        if not isinstance(value,str) or len(value)>limit: raise APIError(400,'invalid_input')
        value=value.strip()
        if required and not value: raise APIError(400,'invalid_input')
        if any(ord(c)<32 and c not in '\n\t' for c in value): raise APIError(400,'invalid_input')
        return value

    def session(self, token):
        if not isinstance(token,str) or not 30 <= len(token) <= 150: raise APIError(401,'invalid_session')
        row=self.db.execute('SELECT * FROM sessions WHERE token_hash=? AND expires>?',(hashlib.sha256(token.encode()).hexdigest(),self.now())).fetchone()
        if not row: raise APIError(401,'invalid_session')
        return row

    def create(self, data, ip):
        name=self.field(data,'name',80);email=self.field(data,'email',254,False)
        if email and not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise APIError(400,'invalid_input')
        with self.lock:
            self.cleanup()
            self.rate('new:'+hashlib.sha256(ip.encode()).hexdigest(),5,3600)
            self.rate('new:global',100,3600)
            token=secrets.token_urlsafe(32);sid=secrets.token_hex(16)
            self.db.execute('INSERT INTO sessions VALUES(?,?,?,?,?)',(sid,hashlib.sha256(token.encode()).hexdigest(),name,email,self.now()+7*86400));self.db.commit()
            return {'token':token,'expires':self.now()+7*86400}

    def list_messages(self,token):
        with self.lock:
            self.cleanup();s=self.session(token)
            return {'messages':[dict(m) for m in self.db.execute('SELECT id,sender,text,created,status FROM messages WHERE session=? ORDER BY id',(s['id'],))]}

    def send(self,token,data):
        text=self.field(data,'text',2000);rid=self.field(data,'requestId',64)
        if not re.fullmatch(r'[A-Za-z0-9_-]{16,64}',rid): raise APIError(400,'invalid_input')
        with self.lock:
            self.cleanup();s=self.session(token)
            old=self.db.execute('SELECT * FROM messages WHERE session=? AND request_id=?',(s['id'],rid)).fetchone()
            if old and old['text']!=text: raise APIError(409,'request_conflict')
            if old and old['status']=='delivered': return {'id':old['id'],'status':'delivered'}
            if old and old['status']=='sending': raise APIError(409,'delivery_pending')
            self.rate('send:'+s['id'],10,60);self.rate('send:global',200,60)
            if self.db.execute('SELECT COUNT(*) FROM messages WHERE session=?',(s['id'],)).fetchone()[0]>=200: raise APIError(429,'conversation_limit')
            if old: mid=old['id'];self.db.execute("UPDATE messages SET status='sending' WHERE id=?",(mid,))
            else:
                mid=self.db.execute('INSERT INTO messages(session,request_id,sender,text,created,status) VALUES(?,?,?,?,?,?)',(s['id'],rid,'visitor',text,self.now(),'sending')).lastrowid
            self.db.commit()
            # Telegram receives plain text; never use parse_mode on visitor input.
            notification='Portfolio conversation '+s['id'][:8]+'\n'+s['name']+'\n'+(s['email']+'\n' if s['email'] else '')+'\n'+text
        try: telegram_id=self.transport(notification)
        except Exception:
            with self.lock:
                self.db.execute("UPDATE messages SET status='failed' WHERE id=?",(mid,));self.db.commit()
            raise APIError(502,'delivery_failed') from None
        with self.lock:
            # Session may have been deleted while the network request was pending.
            if not self.db.execute('SELECT id FROM sessions WHERE id=?',(s['id'],)).fetchone(): raise APIError(410,'session_deleted')
            self.db.execute('INSERT INTO notifications VALUES(?,?)',(telegram_id,s['id']))
            self.db.execute("UPDATE messages SET status='delivered' WHERE id=?",(mid,));self.db.commit()
        return {'id':mid,'status':'delivered'}

    def webhook(self, supplied_secret, data):
        if not isinstance(supplied_secret,str) or not hmac.compare_digest(supplied_secret,self.webhook_secret): raise APIError(403,'forbidden')
        m=data.get('message',{})
        if not isinstance(m,dict) or not isinstance(m.get('from'),dict) or not isinstance(m.get('chat'),dict) or str(m.get('from',{}).get('id'))!=self.owner_user or str(m.get('chat',{}).get('id'))!=self.owner_chat: raise APIError(403,'forbidden')
        text=self.field(m,'text',2000)
        reply_object=m.get('reply_to_message',{})
        if not isinstance(reply_object,dict):raise APIError(400,'invalid_reply')
        reply=reply_object.get('message_id');uid=data.get('update_id')
        if type(uid) is not int or type(reply) is not int: raise APIError(400,'invalid_reply')
        with self.lock:
            self.cleanup()
            if self.db.execute('SELECT id FROM updates WHERE id=?',(uid,)).fetchone(): return {'ok':True}
            session=self.db.execute('SELECT session FROM notifications WHERE telegram_id=?',(reply,)).fetchone()
            if not session: raise APIError(404,'conversation_not_found')
            if self.db.execute('SELECT COUNT(*) FROM messages WHERE session=?',(session[0],)).fetchone()[0]>=200: raise APIError(429,'conversation_limit')
            with self.db:
                self.db.execute('INSERT INTO messages(session,request_id,sender,text,created,status) VALUES(?,?,?,?,?,?)',(session[0],'reply-'+str(uid),'owner',text,self.now(),'delivered'))
                self.db.execute('INSERT INTO updates VALUES(?,?)',(uid,self.now()))
        return {'ok':True}

    def delete(self,token):
        with self.lock:
            s=self.session(token)
            self.db.execute('DELETE FROM sessions WHERE id=?',(s['id'],));self.db.commit()
        return {'ok':True}

def handler(service, origins):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def respond(self,status,data):
            raw=json.dumps(data).encode();self.send_response(status)
            origin=self.headers.get('Origin')
            if origin in origins:self.send_header('Access-Control-Allow-Origin',origin)
            self.send_header('Vary','Origin');self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)))
            self.end_headers();self.wfile.write(raw)
        def do_OPTIONS(self):
            if self.headers.get('Origin') not in origins:return self.respond(403,{'error':'forbidden'})
            self.send_response(204);self.send_header('Access-Control-Allow-Origin',self.headers['Origin']);self.send_header('Vary','Origin')
            self.send_header('Access-Control-Allow-Methods','GET, POST, DELETE, OPTIONS');self.send_header('Access-Control-Allow-Headers','Content-Type, Authorization');self.end_headers()
        def dispatch(self):
            try:
                self.connection.settimeout(12)
                webhook=self.path=='/telegram/webhook' and self.command=='POST'
                if not webhook and self.headers.get('Origin') not in origins:raise APIError(403,'forbidden')
                token=self.headers.get('Authorization','').removeprefix('Bearer ')
                data={}
                if self.command=='POST':
                    if self.headers.get('Content-Type','').split(';')[0]!='application/json':raise APIError(415,'invalid_content_type')
                    try:length=int(self.headers.get('Content-Length','0'))
                    except ValueError:raise APIError(400,'invalid_input')
                    if not 0<length<=16384:raise APIError(413,'payload_too_large')
                    try:data=json.loads(self.rfile.read(length))
                    except (ValueError,UnicodeError):raise APIError(400,'invalid_json')
                    if not isinstance(data,dict):raise APIError(400,'invalid_input')
                if webhook:result=service.webhook(self.headers.get('X-Telegram-Bot-Api-Secret-Token',''),data)
                elif self.path=='/sessions' and self.command=='POST':result=service.create(data,self.client_address[0])
                elif self.path=='/session' and self.command=='DELETE':result=service.delete(token)
                elif self.path=='/messages' and self.command=='GET':result=service.list_messages(token)
                elif self.path=='/messages' and self.command=='POST':result=service.send(token,data)
                else:raise APIError(404,'not_found')
                self.respond(200,result)
            except APIError as e:self.respond(e.status,{'error':e.code})
            except Exception:self.respond(500,{'error':'server_error'})
        do_GET=dispatch;do_POST=dispatch;do_DELETE=dispatch
    return Handler

def main():
    token=os.environ.get('TELEGRAM_BOT_TOKEN','')
    mock=os.environ.get('CHAT_MOCK')=='1'
    origins=set(filter(None,os.environ.get('CHAT_ALLOWED_ORIGINS','').split(',')))
    secret=os.environ.get('TELEGRAM_WEBHOOK_SECRET','')
    owner=os.environ.get('TELEGRAM_OWNER_USER_ID','');chat=os.environ.get('TELEGRAM_OWNER_CHAT_ID','')
    if not origins or not owner or not chat or (not token and not mock):raise SystemExit('Missing protected backend configuration')
    if '*' in origins:raise SystemExit('Explicit allowed origins required')
    def transport(text):
        if mock:return int(time.time_ns()//1000)
        body=json.dumps({'chat_id':chat,'text':text}).encode()
        req=urllib.request.Request('https://api.telegram.org/'+'bot'+token+'/sendMessage',data=body,headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=8) as response:result=json.load(response)
        if result.get('ok') is not True:raise RuntimeError('Delivery failed')
        return result['result']['message_id']
    service=ChatService(os.environ.get('CHAT_DATABASE','/tmp/portfolio-chat.sqlite'),transport,secret,owner,chat)
    stop=threading.Event()
    def purge():
        while not stop.wait(300):
            with service.lock:service.cleanup()
    threading.Thread(target=purge,daemon=True).start()
    server=ThreadingHTTPServer(('127.0.0.1',int(os.environ.get('CHAT_PORT','8787'))),handler(service,origins))
    print('Chat backend listening on loopback; production requires an HTTPS reverse proxy.',flush=True)
    try:server.serve_forever()
    finally:stop.set();server.server_close();service.db.close()
if __name__=='__main__':main()
