"""Owner-run setup only. Does not print secrets or send a message."""
import json
import os
import sys
import urllib.request
from urllib.parse import urlsplit

def main():
    token=os.environ.get('TELEGRAM_BOT_TOKEN','');secret=os.environ.get('TELEGRAM_WEBHOOK_SECRET','')
    url=os.environ.get('CHAT_WEBHOOK_URL','')
    if not token or len(secret)<32 or urlsplit(url).scheme!='https' or not url.endswith('/telegram/webhook'):
        raise SystemExit('Set the protected token, webhook secret and HTTPS webhook URL first.')
    body=json.dumps({'url':url,'secret_token':secret,'allowed_updates':['message']}).encode()
    request=urllib.request.Request('https://api.telegram.org/'+'bot'+token+'/setWebhook',data=body,headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(request,timeout=10) as response:result=json.load(response)
        if result.get('ok') is not True:raise ValueError()
    except Exception:raise SystemExit('Webhook configuration failed. Check secret-manager values and endpoint availability; no secret details were logged.') from None
    print('Webhook configured. Verify with an explicitly authorized test conversation before enabling public chat.')
if __name__=='__main__':main()
