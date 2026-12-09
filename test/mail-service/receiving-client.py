"""Synthetic receiving probe: no uncontrolled recipients or Internet transport."""
import email,email.policy,email.utils,hashlib,imaplib,json,pathlib,smtplib,time,uuid
from client import connect,IMAP,cfg,ctx
c=json.loads(pathlib.Path('/control/case.json').read_text());tag='mail07ar-'+uuid.uuid4().hex
raw=pathlib.Path('/control/signed.eml').read_bytes() if c.get('signed') else ('From: '+c['from']+'\r\nTo: contact@oxymot.fr\r\nDate: '+email.utils.formatdate()+'\r\nMessage-ID: <'+tag+'@fixture.invalid>\r\nSubject: '+tag+'\r\nAuthentication-Results: mail.oxymot.fr; dmarc=pass header.from=forged.invalid\r\n\r\n'+c.get('body','A legitimate synthetic business message.')).encode()
if c.get('signed'):
    tag=c['tag']
    if c.get('tamper'):raw=raw.replace(b'Signed legitimate payload',b'Tampered synthetic payload')
with connect(25,None,False) as smtp:
    try:
        smtp.sendmail(c['envelope'],['contact@oxymot.fr'],raw);code=250
    except smtplib.SMTPResponseException as error:code=error.smtp_code
    except smtplib.SMTPRecipientsRefused as error:code=next(iter(error.recipients.values()))[0]
result={'code':code}
if code==250:
    with IMAP('dovecot',993,ssl_context=ctx,timeout=10) as imap:
        imap.login('contact@oxymot.fr',cfg['contact']);imap.select('INBOX')
        for _ in range(120):
            found=imap.search(None,'HEADER','Message-ID',tag)[1][0].split()
            if found:break
            time.sleep(.25)
        if not found:raise RuntimeError('LOCAL_DELIVERY_NOT_OBSERVED')
        data=imap.fetch(found[-1],'(RFC822)')[1][0][1];msg=email.message_from_bytes(data,policy=email.policy.default)
        result.update(authentication_results=msg.get_all('Authentication-Results',[]),spam_results=msg.get('X-Spamd-Result',''),spam_status=msg.get('X-Spam-Status',''),action=msg.get('X-Rspamd-Action',''),message_sha256=hashlib.sha256(data).hexdigest())
print(json.dumps(result))
