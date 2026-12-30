"""Controlled private SMTP/IMAPS probe; never prints credentials or message content."""
import hashlib,imaplib,json,pathlib,smtplib,socket,ssl,sys,uuid
r=json.load(sys.stdin);passwords=json.loads(pathlib.Path('/keys/client.json').read_text());extra=pathlib.Path('/private/passwords.json')
if extra.exists():passwords.update(json.loads(extra.read_text()))
ctx=ssl.create_default_context(cafile='/keys/ca.pem');ctx.minimum_version=ssl.TLSVersion.TLSv1_2
if r.get('untrusted'):ctx=ssl.create_default_context()
try:
 if r['action']=='imap':
  class I(imaplib.IMAP4_SSL):
   def _create_socket(self,timeout):return ctx.wrap_socket(socket.create_connection(('dovecot',993),timeout),server_hostname='mail.oxymot.fr')
  with I('dovecot',993,ssl_context=ctx,timeout=8) as i:
   who=r['user'];i.login(who,passwords.get(who,passwords.get('contact' if who.startswith('contact') else 'second')));i.select('INBOX');matches=[]
   for ident in i.search(None,'ALL')[1][0].split():
    raw=i.fetch(ident,'(BODY.PEEK[])')[1][0][1]
    if r.get('tag','').encode() in raw:matches.append({'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'dkim_count':raw.count(b'DKIM-Signature:')})
   print(json.dumps({'ok':True,'messages':matches}))
 else:
  with smtplib.SMTP('postfix',587,timeout=8) as s:
   s.ehlo('mail08.fixture.invalid')
   if not r.get('plaintext'):
    s._host=r.get('tls_name','mail.oxymot.fr');s.starttls(context=ctx);s.ehlo('mail08.fixture.invalid')
   if r.get('user'):s.login(r['user'],passwords[r['user']]+('incorrect' if r.get('bad_password') else ''))
   if r['action']=='send':
    tag=r.get('tag',uuid.uuid4().hex);sender=r['sender'];to=r.get('to',['sink@dest.invalid']);headers='From: '+r.get('header_from',sender)+'\r\nTo: '+','.join(to)+'\r\nSubject: Isolated MAIL08 transaction\r\nMessage-ID: <'+tag+'@fixture.invalid>\r\n\r\n'+tag+'\r\n';s.sendmail(sender,to,headers)
   print(json.dumps({'ok':True,'action':r['action']}))
except smtplib.SMTPResponseException as e:print(json.dumps({'ok':False,'code':e.smtp_code,'type':type(e).__name__}))
except smtplib.SMTPRecipientsRefused as e:print(json.dumps({'ok':False,'code':next(iter(e.recipients.values()))[0],'type':'SMTPRecipientsRefused'}))
except Exception as e:print(json.dumps({'ok':False,'type':type(e).__name__}))
