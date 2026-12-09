"""Concurrent bounded attacks: one source/account pair, no message DATA."""
import concurrent.futures,imaplib,json,smtplib,time
from client import connect,IMAP,cfg,ctx
checks=[]
def smtp(user,password,port=587):
    with connect(port,None) as s:
        s.sock.settimeout(35)
        try:s.auth('PLAIN',lambda challenge=None:'\0'+user+'\0'+password);return True
        except smtplib.SMTPAuthenticationError:return False
def imap(user,password):
    with IMAP('dovecot',993,ssl_context=ctx,timeout=35) as s:
        try:s.login(user,password);return True
        except imaplib.IMAP4.error:return False
def check(name,value):
    if not value:raise AssertionError(name)
    checks.append(name)
check('baseline-valid-smtp-and-imap',smtp('ghost',cfg['ghost'],465) and imap('contact@oxymot.fr',cfg['contact']))
start=time.monotonic()
with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
    futures=[pool.submit(smtp,'ghost',cfg['ghost']+'-wrong',465) for _ in range(8)]
    futures += [pool.submit(imap,'contact@oxymot.fr',cfg['contact']+'-wrong') for _ in range(8)]
    check('parallel-invalid-credentials-refused',all(not f.result() for f in futures))
check('smtp465-correct-credential-temporarily-restricted',not smtp('ghost',cfg['ghost'],465))
check('smtp587-shares-bounded-auth-restriction',not smtp('ghost',cfg['ghost'],587))
check('imaps-correct-credential-temporarily-restricted',not imap('contact@oxymot.fr',cfg['contact']))
check('other-smtp-account-remains-usable',smtp('oxymotion',cfg['oxymotion']))
check('other-imap-account-remains-usable',imap('second@oxymot.fr',cfg['second']))
print(json.dumps({'checks':checks,'attack_seconds':time.monotonic()-start}),flush=True)
time.sleep(max(0,65-(time.monotonic()-start)))
check('smtp-restriction-expires',smtp('ghost',cfg['ghost']))
check('imaps-restriction-expires',imap('contact@oxymot.fr',cfg['contact']))
print(json.dumps({'checks':checks,'elapsed_seconds':time.monotonic()-start}),flush=True)
