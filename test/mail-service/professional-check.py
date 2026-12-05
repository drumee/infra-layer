"""Additional protocol checks for the isolated professional-mail fixture."""
import email.utils, imaplib, json, socket, time, uuid
from client import connect, IMAP, cfg, ctx

checks=[]
cfg['other-app']=cfg['second']
def check(name, condition):
    if not condition: raise AssertionError(name)
    checks.append(name)
tag='mail07a-'+uuid.uuid4().hex
with connect(587,'other-app') as smtp:
    smtp.sendmail('third@other.invalid',['sink@dest.invalid'],f'From: third@other.invalid\r\nTo: sink@dest.invalid\r\nMessage-ID: <{tag}-outbound@fixture.invalid>\r\nDate: {email.utils.formatdate()}\r\nSubject: {tag}\r\n\r\nSynthetic second domain submission')
check('second-domain-authorized-submission',True)
for address in ['third@other.invalid','fourth@other.invalid']:
    with connect(25,None,False) as smtp:
        smtp.sendmail('outside@dest.invalid',[address],f'From: outside@dest.invalid\r\nTo: {address}\r\nMessage-ID: <{tag}-{address.split("@")[0]}@fixture.invalid>\r\nDate: {email.utils.formatdate()}\r\nSubject: {tag}\r\n\r\nSynthetic professional mail')
check('second-domain-receives-two-valid-recipients',True)
with IMAP('dovecot',993,ssl_context=ctx,timeout=10) as first, IMAP('dovecot',993,ssl_context=ctx,timeout=10) as second:
    first.login('third@other.invalid',cfg['second']); second.login('third@other.invalid',cfg['second'])
    first.select('INBOX');second.select('INBOX')
    for _ in range(60):
        ids=first.search(None,'HEADER','Message-ID',tag+'-third')[1][0].split()
        if ids:break
        time.sleep(.25)
    check('second-domain-imaps-delivery',len(ids)==1)
    ident=ids[0]
    check('imap-create-folder',first.create('Qualification')[0]=='OK')
    check('imap-rename-folder',first.rename('Qualification','QualificationMoved')[0]=='OK')
    check('imap-set-seen',first.store(ident,'+FLAGS',r'(\Seen)')[0]=='OK')
    second.noop()
    check('imap-concurrent-seen-visible',b'\\Seen' in second.fetch(ident,'(FLAGS)')[1][0])
    check('imap-copy-message',first.copy(ident,'QualificationMoved')[0]=='OK')
    first.store(ident,'+FLAGS',r'(\Deleted)');check('imap-expunge',first.expunge()[0]=='OK')
    first.select('QualificationMoved');check('imap-moved-message-readable',len(first.search(None,'ALL')[1][0].split())==1)
    first.close();check('imap-delete-folder',first.delete('QualificationMoved')[0]=='OK')
with IMAP('dovecot',993,ssl_context=ctx,timeout=10) as other:
    other.login('fourth@other.invalid',cfg['second']);other.select('INBOX')
    check('same-domain-account-isolation',not other.search(None,'HEADER','Message-ID',tag+'-third')[1][0])
    check('second-account-receives-own-message',bool(other.search(None,'HEADER','Message-ID',tag+'-fourth')[1][0]))
with IMAP('dovecot',993,ssl_context=ctx,timeout=10) as other:
    other.login('contact@oxymot.fr',cfg['contact']);other.select('INBOX')
    check('cross-domain-mailbox-isolation',not other.search(None,'HEADER','Message-ID',tag+'-fourth')[1][0])
for port in [110,143,995]:
    try:
        with socket.create_connection(('dovecot',port),timeout=2):pass
    except OSError:check('closed-port-'+str(port),True)
    else:raise AssertionError('unexpected-port-'+str(port))
with connect(587,None,True) as smtp:
    check('submission-requires-authentication',smtp.mail('contact@oxymot.fr')[0]==530)
print(json.dumps({'checks':checks}))
