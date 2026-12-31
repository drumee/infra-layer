"""Controlled private SMTP/IMAPS probe; never prints credentials or message content."""
import re,html,urllib.parse,email,email.utils,hashlib,imaplib,json,pathlib,smtplib,socket,ssl,sys,uuid
r=json.load(sys.stdin);passwords=json.loads(pathlib.Path('/keys/client.json').read_text());extra=pathlib.Path('/private/passwords.json')
if extra.exists():passwords.update(json.loads(extra.read_text()))
ctx=ssl.create_default_context(cafile='/keys/ca.pem');ctx.minimum_version=ssl.TLSVersion.TLSv1_2
if r.get('untrusted'):ctx=ssl.create_default_context()
stage='connect'
try:
 if r['action']=='imap':
  class I(imaplib.IMAP4_SSL):
   def _create_socket(self,timeout):return ctx.wrap_socket(socket.create_connection(('dovecot',993),timeout),server_hostname='mail.oxymot.fr')
  with I('dovecot',993,ssl_context=ctx,timeout=8) as i:
   who=r['user'];i.login(who,passwords.get(who,passwords.get('contact' if who.startswith('contact') else 'second')));i.select('INBOX');matches=[]
   for ident in i.search(None,'ALL')[1][0].split():
    stage='imap-fetch'
    raw=i.fetch(ident,'(BODY.PEEK[])')[1][0][1]
    stage='mime-decode'
    message=email.message_from_bytes(raw);decoded=b'\n'.join(part.get_payload(decode=True) or b'' for part in message.walk() if not part.is_multipart());decoded=urllib.parse.unquote(html.unescape(decoded.decode('utf8','replace'))).encode()
    if r.get('tag','').encode() in raw or r.get('tag','').encode() in decoded:
     matches.append({'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'dkim_count':raw.count(b'DKIM-Signature:')})
     if r.get('inspect_links'):
      allow={'blog','ghost','reset','signin','signup','password','reset-password','verify','invite','setup','authentication','admin'}
      links=[]
      for link in re.findall(r'https?://[^\s<>"\x27]+',decoded.decode('utf8','replace')):
       stage='url-structure'
       try:u=urllib.parse.urlsplit(link)
       except ValueError:continue
       if u.hostname!='somanos.mail08.invalid':continue
       links.append({'path':[x if x in allow else '<opaque>' for x in u.path.split('/') if x],'fragment':[x if x in allow else '<opaque>' for x in u.fragment.split('?')[0].split('/') if x]})
      matches[-1]['links']=links;matches[-1]['reset_subject']=bool(re.search('reset.*password|password.*reset',str(message.get('Subject','')),re.I))
     if r.get('save_ghost') and who=='second@oxymot.fr' and r.get('tag')=='/blog/ghost/reset/':
      target=pathlib.Path('/private/ghost-reset-message.eml');target.write_bytes(raw);target.chmod(0o600)
   print(json.dumps({'ok':True,'messages':matches}))
 else:
  with smtplib.SMTP('postfix',587,timeout=8) as s:
   refused={}
   s.ehlo('mail08.fixture.invalid')
   if not r.get('plaintext'):
    s._host=r.get('tls_name','mail.oxymot.fr');s.starttls(context=ctx);s.ehlo('mail08.fixture.invalid')
   if r.get('user'):s.login(r['user'],passwords[r.get('credential_key',r['user'])]+('incorrect' if r.get('bad_password') else ''))
   if r['action']=='send':
    tag=r.get('tag',uuid.uuid4().hex);sender=r['sender'];to=r.get('to',['sink@dest.invalid']);headers='From: '+r.get('header_from',sender)+'\r\nTo: '+','.join(to)+'\r\nDate: '+email.utils.formatdate(localtime=False)+'\r\nSubject: Isolated MAIL08 transaction\r\nMessage-ID: <'+tag+'@fixture.invalid>\r\n\r\n'+tag+'\r\n';refused=s.sendmail(sender,to,headers)
   print(json.dumps({'ok':not bool(refused),'action':r['action'],'refused_recipients':len(refused)}))
except smtplib.SMTPResponseException as e:print(json.dumps({'ok':False,'code':e.smtp_code,'type':type(e).__name__}))
except smtplib.SMTPRecipientsRefused as e:print(json.dumps({'ok':False,'code':next(iter(e.recipients.values()))[0],'type':'SMTPRecipientsRefused'}))
except Exception as e:print(json.dumps({'ok':False,'type':type(e).__name__,'stage':stage}))
