# Loaded by the incremental driver before action dispatch.
def domains():
    domain='dynamic.example.test';key=base/'keys/dynamic.pem'
    if not key.exists():run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',key])
    check('dynamic-domain-create-no-image-rebuild',maintenance('domain','create',domain,'--selector','dynamic1','--key-ref','secret:mail/dynamic1','--key-file',str(key))['ok'])
    password=base/'keys/dynamic-password';write(password,secrets.token_urlsafe(36).encode())
    check('dynamic-domain-real-account-create',admin('mailbox','create','user@'+domain,password=password)['ok'])
    check('dynamic-domain-local-alias-create',admin('alias','create','dynamic@oxymot.fr',extra=['--mailbox','user@'+domain])['ok'])
    check('dynamic-domain-disable',maintenance('domain','disable',domain)['ok'])
    value=json.loads(probe("import json;from client import connect\nwith connect(25,None,False) as s:\n s.mail('sender@good.sender.test');a=s.rcpt('user@dynamic.example.test')[0];b=s.rcpt('dynamic@oxymot.fr')[0]\nprint(json.dumps({'direct':a,'alias':b}))").stdout)
    check('disabled-domain-direct-and-cross-domain-alias-rejected',all(c>=500 for c in value.values()),value)
    check('dynamic-domain-enable',maintenance('domain','enable',domain)['ok'])
    value=json.loads(probe("import json;from client import connect\nwith connect(25,None,False) as s:\n s.mail('sender@good.sender.test');a=s.rcpt('user@dynamic.example.test')[0];b=s.rcpt('dynamic@oxymot.fr')[0]\nprint(json.dumps({'direct':a,'alias':b}))").stdout)
    check('reenabled-domain-and-alias-accepted',all(c==250 for c in value.values()),value)
    key2=base/'keys/dynamic2.pem';run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',key2])
    check('dynamic-domain-key-rotation',maintenance('domain','rotate-dkim',domain,'--selector','dynamic2','--key-ref','secret:mail/dynamic2','--key-file',str(key2))['ok'])
    check('dynamic-domain-logical-delete',maintenance('domain','delete',domain)['ok'])
    check('deleted-domain-mailbox-retained',admin('mailbox','show','user@'+domain)['data']['address']=='user@'+domain)
    state['dynamic_domain']=domain;save()

def backup():
    password=base/'keys/backup-password'
    if 'backup_source' not in state:
        write(password,secrets.token_urlsafe(36).encode())
        for name in ['snapshot','recovery']:
            value=admin('mailbox','create',name+'@oxymot.fr',password=password);state['backup_'+('source' if name=='snapshot' else 'target')]=value['data']['id'];save()
        code="""import json,time,hashlib,email.message;from client import IMAP,ctx
password=open('/keys/backup-password').read()
with IMAP('dovecot',993,ssl_context=ctx) as s:
 s.login('snapshot@oxymot.fr',password);assert s.create('Archive')[0]=='OK'
 for folder,flags,stamp in [('INBOX','(\\\\Seen)',1600000000),('Archive','(\\\\Flagged)',1610000000)]:
  m=email.message.EmailMessage();m['From']='snapshot@oxymot.fr';m['Subject']='dsync '+folder;m.set_content('Persistent body');m.add_attachment(b'attachment\\x00bytes',maintype='application',subtype='octet-stream',filename='fixture.bin')
  assert s.append(folder,flags,time.localtime(stamp),m.as_bytes())[0]=='OK'
print(json.dumps({'seeded':True}))"""
        check('backup-seed-folders-attachment-flags-internaldate',json.loads(probe(code).stdout)['seeded'])
    if 'backup_id' not in state:
        value=maintenance('backup-mailbox','snapshot@oxymot.fr');check('native-dsync-selective-backup',value['ok'],value);state['backup_id']=value['data']['id'];save()
    for name,key in [('recovery','target'),('snapshot','source')]:
        check('restore-target-disabled-'+name,admin('mailbox','disable',name+'@oxymot.fr',extra=['--scope','all'])['ok'])
        value=maintenance('restore-mailbox',name+'@oxymot.fr','--backup-id',state['backup_id'],'--confirm-mailbox',state['backup_'+key],'--resume');check('native-dsync-restore-'+name,value['ok'],value)
        check('restore-target-reactivated-'+name,admin('mailbox','enable',name+'@oxymot.fr',extra=['--scope','all'])['ok'])
    code="""import json,hashlib,re;from client import IMAP,ctx
password=open('/keys/backup-password').read();out={}
for user in ['snapshot','recovery']:
 with IMAP('dovecot',993,ssl_context=ctx) as s:
  s.login(user+'@oxymot.fr',password);out[user]={}
  for folder in ['INBOX','Archive']:
   assert s.select(folder)[0]=='OK';ids=s.search(None,'ALL')[1][0].split();assert len(ids)==1
   values=s.fetch(ids[0],'(BODY.PEEK[] FLAGS INTERNALDATE)')[1];pair=next(x for x in values if isinstance(x,tuple));meta=pair[0].decode();out[user][folder]={'sha256':hashlib.sha256(pair[1]).hexdigest(),'flags':re.search(r'FLAGS \\(([^)]*)\\)',meta).group(1),'date':re.search(r'INTERNALDATE "([^"]*)"',meta).group(1)}
assert out['snapshot']==out['recovery']
print(json.dumps(out))"""
    value=json.loads(probe(code).stdout);check('restored-folders-bytes-attachment-flags-dates-identical',value['snapshot']==value['recovery'],value)
    state['backup_verified']=True;save()

def rollback():
    previous=current();key=base/'keys/invalid-dkim.pem';write(key,b'controlled-invalid-private-key\n');request=str(uuid.uuid4())
    args=['mail','domain','create','rollback.example.test','--selector','rollback1','--key-ref','secret:mail/rollback1','--key-file',str(key),'--if-revision',previous['revision'],'--request-id',request,'--execute','--json']
    result=run(['bash',deb/'bin/drumee-ctl','--profile','mail',*args,'--config',base/'config.json'],ok=False)
    value=json.loads(result.stdout);check('invalid-native-key-prevents-activation',not value['ok'],value)
    check('failed-domain-candidate-keeps-previous-storage',current()['storage']==previous['storage'])
    value=ctl('mail','domain','reconcile','rollback.example.test','--decision','rollback','--request-id',request,'--execute','--json');check('real-cli-controlled-config-rollback',value['ok'],value)
    check('rollback-selects-previous-configuration',current()['revision']==previous['revision'])
    value=json.loads(probe("import json;from client import IMAP,ctx,cfg,connect\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('contact@oxymot.fr',cfg['contact']);assert s.select('INBOX')[0]=='OK'\nwith connect(465) as s:assert s.noop()[0]==250\nprint(json.dumps({'imap_smtp_usable':True}))").stdout)
    check('rollback-restores-protocol-access',value['imap_smtp_usable'])

def network():
    p=current();expected={25:'postfix',465:'postfix',587:'postfix',993:'dovecot'};actual={}
    for role in p['compose']['services']:
        item=json.loads(d('inspect',project+'-'+role+'-1').stdout)[0]
        for port,bindings in (item['NetworkSettings']['Ports'] or {}).items():
            for binding in bindings or []:actual[(role,port,binding['HostIp'],binding['HostPort'])]=True
    check('only-controlled-loopback-public-bindings',all((role,str(port)+'/tcp','127.0.0.1',str(port)) in actual for port,role in expected.items()),list(actual))
    check('admin-cache-filter-have-no-host-bindings',all(role in ['postfix','dovecot'] for role,_,_,_ in actual))
    import socket,ssl,smtplib,imaplib
    context=ssl.create_default_context(cafile=str(base/'keys/ca.pem'))
    for port in [25,587]:
        with smtplib.SMTP('127.0.0.1',port,timeout=8) as s:
            s.ehlo();s._host='mail.oxymot.fr';s.starttls(context=context);s.ehlo();check('loopback-starttls-'+str(port),bool(s.sock.cipher()))
    for port in [465,993]:
        with socket.create_connection(('127.0.0.1',port),timeout=8) as raw:
            with context.wrap_socket(raw,server_hostname='mail.oxymot.fr') as s:check('loopback-implicit-tls-'+str(port),bool(s.cipher()))
    for port in [110,143,995]:
        with socket.socket() as s:s.settimeout(2);check('closed-host-port-'+str(port),s.connect_ex(('127.0.0.1',port))!=0)
    code="import socket,json;from client import connect\nwith connect(25,None,False) as s:\n s.mail('outside@dest.invalid');assert s.rcpt('sink@dest.invalid')[0]>=500\ns=socket.socket();s.settimeout(2);v=s.connect_ex(('postfix',1587));s.close();print(json.dumps({'private_blocked':v!=0,'open_relay_refused':True}))"
    value=json.loads(probe(code,os.environ.get('MAIL07AR_SUBNET','10.246.57.')+'200').stdout);check('unallocated-source-private-relay-and-open-relay-denied',all(value.values()),value)
    # Full protocol refusal/header/isolation checks on the active professional runtime.
    h=pathlib.Path(json.loads((base/'professional-state.json').read_text())['harness'])
    for action in ['checks','tls-checks']:
        value=d('run','--rm','--network',project+'-edge','--ip',os.environ.get('MAIL07AR_SUBNET','10.246.57.')+'12','--user','1000:1000','--mount',f'type=bind,source={h},target=/lab,readonly','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','/lab/client.py',action)
        for name in json.loads(value.stdout)['checks']:check(name,True)

def sessions():
    control=base/'session-control';control.mkdir(mode=0o700)
    code="""import pathlib,time,json,imaplib,smtplib;from client import IMAP,ctx,cfg,connect
p=pathlib.Path('/control');password=open('/keys/backup-password').read()
a=IMAP('dovecot',993,ssl_context=ctx);a.login('snapshot@oxymot.fr',password);a.select('INBOX')
b=IMAP('dovecot',993,ssl_context=ctx);b.login('second@oxymot.fr',cfg['second']);b.select('INBOX')
c=connect(587,None);c.login('snapshot@oxymot.fr',password);d=connect(465)
(p/'ready').write_text('yes')
for _ in range(900):
 if (p/'disabled').exists():break
 time.sleep(.1)
else:raise TimeoutError('disable timeout')
checks=[]
try:a.noop();raise AssertionError('disabled IMAP survived')
except (imaplib.IMAP4.abort,imaplib.IMAP4.error,OSError):checks.append('disabled-imap-session-revoked')
try:
 value=c.mail('snapshot@oxymot.fr');assert value[0]>=400;checks.append('disabled-smtp-session-denied-new-envelope')
except smtplib.SMTPResponseException:checks.append('disabled-smtp-session-disconnected')
assert b.noop()[0]=='OK';checks.append('unrelated-existing-imap-session-survives')
assert d.mail('contact@oxymot.fr')[0]==250;d.rset();checks.append('unrelated-existing-smtp-session-survives')
print(json.dumps({'checks':checks}));c.close();d.close();b.logout()
"""
    h=pathlib.Path(json.loads((base/'professional-state.json').read_text())['harness']);name='mail07ar-session-'+uuid.uuid4().hex[:8]
    d('run','-d','--name',name,'--network',project+'-edge','--ip',os.environ.get('MAIL07AR_SUBNET','10.246.57.')+'12','--user','1000:1000','--mount',f'type=bind,source={h},target=/lab,readonly','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--mount',f'type=bind,source={control},target=/control','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','-c',"import sys;sys.path.insert(0,'/lab');sys.argv=['probe','probe'];"+code)
    for _ in range(120):
        if (control/'ready').exists():break
        time.sleep(.25)
    else:raise TimeoutError('session seed failed')
    check('real-cli-disables-connected-account',admin('mailbox','disable','snapshot@oxymot.fr',extra=['--scope','all'])['ok']);write(control/'disabled',b'yes')
    value=d('wait',name);check('session-observer-exits-successfully',value.stdout.strip()==b'0')
    value=d('logs',name);rows=[json.loads(line) for line in value.stdout.splitlines() if line.startswith(b'{')]
    for label in rows[-1]['checks']:check(label,True)
    check('real-cli-reactivates-connected-account',admin('mailbox','enable','snapshot@oxymot.fr',extra=['--scope','all'])['ok'])
    d('rm',name)

def purge():
    user='purge-proof@oxymot.fr';password=base/'keys/purge-password';write(password,secrets.token_urlsafe(36).encode())
    box=admin('mailbox','create',user,password=password)['data'];ident=box['id'];state['purge_mailbox']=ident;save()
    check('purge-proof-mailbox-seeded',json.loads(probe("import json;from client import IMAP,ctx\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('purge-proof@oxymot.fr',open('/keys/purge-password').read());assert s.append('INBOX',None,None,b'From: fixture@example.test\\r\\nSubject: retained until explicit purge\\r\\n\\r\\nSynthetic data')[0]=='OK'\nprint(json.dumps({'seeded':True}))").stdout)['seeded'])
    check('logical-delete-retains-uuid',admin('mailbox','delete',user)['data']['id']==ident)
    opts=['--confirm-mailbox',ident,'--backup-id','mail07ar-cold-proof']
    def life(verb):return run(['bash',deb/'bin/drumee-ctl','--profile','mail',verb,'--execute','--config',base/'config.json'])
    life('stop');p=current();config=json.loads((base/'config.json').read_text());root=pathlib.Path(config['service']['deployment']['backup_root']);root.mkdir(mode=0o700,exist_ok=True)
    owner={'contract':'drumee.mail-backup-owner/1','service_id':config['service']['deployment']['id'],'uid':os.getuid(),'gid':os.getgid()}
    if (root/'owner.json').exists():assert json.loads((root/'owner.json').read_text())==owner
    else:write(root/'owner.json',owner)
    catalog=root/'mailboxes'/ident/'mail07ar-cold-proof';catalog.mkdir(mode=0o700,parents=True)
    source=base/'service/durable/mailboxes'/ident
    d('run','--rm','--network','none','--read-only','--mount',f'type=bind,source={source},target=/source,readonly','--mount',f'type=bind,source={catalog},target=/backup','--entrypoint','/bin/cp','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d','-a','/source','/backup/data')
    module=deb/'profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service/purge.js'
    code=run(['node','-e','process.stdout.write(require(process.argv[1]).inventory.toString())',module]).stdout.decode()
    def inventory(path):return json.loads(d('run','--rm','--network','none','--read-only','--mount',f'type=bind,source={path},target=/data,readonly','--entrypoint','node',p['compose']['services']['policy']['image'],'-e','const inventory='+code+';console.log(JSON.stringify(inventory("/data")));').stdout)
    snapshot=inventory(source);check('cold-purge-backup-independent-byte-and-metadata-verification',snapshot==inventory(catalog/'data'))
    write(catalog/'manifest.json',{'contract':'drumee.mailbox-purge-backup/1','mailbox_id':ident,'backup_id':'mail07ar-cold-proof','service_id':config['service']['deployment']['id'],'snapshot':snapshot})
    value=admin('mailbox','purge',ident,extra=opts);check('real-cli-explicit-purge',value['data']['purged'],value)
    check('purge-preserves-independent-backup',inventory(catalog/'data')==snapshot)
    check('purge-only-retains-canonical-uuid-inodes',set(inventory(source))<=set(['','home','home/.drumee-quota.lock','Maildir','Maildir/cur','Maildir/new','Maildir/tmp']))
    life('start')

def final_observations():
    value=json.loads(probe("import json,email,hashlib;from client import IMAP,ctx,cfg\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('second@oxymot.fr',cfg['second']);s.select('INBOX');rows=[]\n for ident in s.search(None,'ALL')[1][0].split():\n  raw=s.fetch(ident,'(BODY.PEEK[])')[1][0][1];m=email.message_from_bytes(raw)\n  if 'reset' in str(m['Subject']).lower():rows.append({'sha256':hashlib.sha256(raw).hexdigest(),'dkim_count':len(m.get_all('DKIM-Signature',[]))})\n assert rows\nprint(json.dumps({'actual_ghost_reset_received_imaps':rows}))").stdout)
    check('actual-ghost-reset-received-in-imaps-with-single-dkim',all(x['dkim_count']==1 for x in value['actual_ghost_reset_received_imaps']),value)
    digest_code="""import json,hashlib;from client import IMAP,ctx,cfg
out={}
for user,key in [('contact@oxymot.fr','contact'),('second@oxymot.fr','second')]:
 with IMAP('dovecot',993,ssl_context=ctx) as s:
  s.login(user,cfg[key]);s.select('INBOX');out[user]=[hashlib.sha256(s.fetch(i,'(BODY.PEEK[])')[1][0][1]).hexdigest() for i in s.search(None,'ALL')[1][0].split()]
print(json.dumps(out))"""
    before=json.loads(probe(digest_code).stdout)
    admin('mailbox','disable','recovery@oxymot.fr',extra=['--scope','all'])
    check('selective-restoration-repeated-under-integrity-guard',maintenance('restore-mailbox','recovery@oxymot.fr','--backup-id',state['backup_id'],'--confirm-mailbox',state['backup_target'])['ok'])
    admin('mailbox','enable','recovery@oxymot.fr',extra=['--scope','all'])
    check('selective-restore-leaves-other-mailbox-bytes-unchanged',json.loads(probe(digest_code).stdout)==before)
    password=base/'keys/snapshot-rotated-password';write(password,secrets.token_urlsafe(36).encode())
    check('real-cli-rotates-restored-account-password',admin('mailbox','password','snapshot@oxymot.fr',password=password)['ok'])
    value=json.loads(probe("import json,imaplib;from client import IMAP,ctx\nold=open('/keys/backup-password').read();new=open('/keys/snapshot-rotated-password').read();checks=[]\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n try:s.login('snapshot@oxymot.fr',old);raise AssertionError('old password accepted')\n except imaplib.IMAP4.error:checks.append('old-password-refused')\n s.login('snapshot@oxymot.fr',new);checks.append('new-password-accepted')\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('recovery@oxymot.fr',old);checks.append('other-account-password-unaffected')\nprint(json.dumps({'checks':checks}))").stdout)
    for label in value['checks']:check(label,True)
    code="""import json,email.utils,smtplib;from client import connect
out={}
for name,sender,body in [('legitimate','sender@good.sender.test','Normal controlled incoming message'),('gtube','sender@good.sender.test','XJS*C4JDBQADN1.NSBN3*2IDNEN*GTUBE-STANDARD-ANTI-UBE-TEST-EMAIL*C.34X'),('hosted-spoof','contact@oxymot.fr','Hosted identity spoof')]:
 with connect(25,None,False) as s:
  try:
   s.sendmail(sender,['contact@oxymot.fr'],'From: '+sender+'\\r\\nTo: contact@oxymot.fr\\r\\nDate: '+email.utils.formatdate()+'\\r\\nSubject: '+name+'\\r\\n\\r\\n'+body);out[name]=250
  except smtplib.SMTPResponseException as e:out[name]=e.smtp_code
assert out['legitimate']==250 and out['gtube']>=500 and out['hosted-spoof']>=500
print(json.dumps(out))"""
    value=json.loads(probe(code).stdout);check('current-filter-legitimate-gtube-hosted-spoof',True,value)
    passwords=json.loads((base/'keys/client.json').read_text());needles=[v.encode() for v in passwords.values()]+[b'-----BEGIN PRIVATE KEY-----',b'-----BEGIN RSA PRIVATE KEY-----']
    logs=b''.join(d('logs',project+'-'+role+'-1').stdout for role in current()['compose']['services'])
    check('no-fixture-password-or-private-key-in-service-stdout',not any(v in logs for v in needles))

def filter_logs():
    code="""import json,email.utils,smtplib;from client import connect
out={}
for name,sender,body in [('legitimate','sender@good.sender.test','Normal controlled incoming message'),('gtube','sender@good.sender.test','XJS*C4JDBQADN1.NSBN3*2IDNEN*GTUBE-STANDARD-ANTI-UBE-TEST-EMAIL*C.34X'),('hosted-spoof','contact@oxymot.fr','Hosted identity spoof')]:
 with connect(25,None,False) as s:
  try:
   s.sendmail(sender,['contact@oxymot.fr'],'From: '+sender+'\\r\\nTo: contact@oxymot.fr\\r\\nDate: '+email.utils.formatdate()+'\\r\\nSubject: '+name+'\\r\\n\\r\\n'+body);out[name]=250
  except smtplib.SMTPResponseException as e:out[name]=e.smtp_code
print(json.dumps(out),flush=True)
assert out['legitimate']==250 and out['gtube']>=500 and out['hosted-spoof']>=500
print(json.dumps(out))"""
    value=json.loads(probe(code).stdout);check('current-filter-legitimate-gtube-hosted-spoof',True,value)
    passwords=json.loads((base/'keys/client.json').read_text());needles=[v.encode() for v in passwords.values()]+[b'-----BEGIN PRIVATE KEY-----',b'-----BEGIN RSA PRIVATE KEY-----']
    logs=b''
    for role in current()['compose']['services']:
        result=d('logs',project+'-'+role+'-1');logs+=result.stdout+result.stderr
    check('no-fixture-password-or-private-key-in-service-logs',not any(v in logs for v in needles))

def receiving_matrix():
    dns=json.loads((base/'control/dns.json').read_text());prefix=os.environ.get('MAIL07AR_SUBNET','10.248.57.')
    for domain,policy in [('good.sender.test','pass'),('bad.sender.test','fail'),('temp.sender.test','temp'),('none.sender.test','pass'),('quarantine.sender.test','fail'),('reject.sender.test','fail'),('oxymot.fr','fail')]:
        dns[domain]={'servfail':True} if policy=='temp' else {'txt':['v=spf1 '+('ip4:'+prefix+'0/24 ' if policy=='pass' else '')+'-all']}
    for domain,policy in [('good.sender.test','reject'),('bad.sender.test','none'),('none.sender.test','none'),('quarantine.sender.test','quarantine'),('reject.sender.test','reject'),('dkim.sender.test','reject'),('oxymot.fr','none')]:dns['_dmarc.'+domain]={'txt':['v=DMARC1; p='+policy]}
    dns['mail2026a._domainkey.dkim.sender.test']={'txt':[(base/'control/dkim-txt').read_text()]};write(base/'control/dns.json',dns)
    h=pathlib.Path(json.loads((base/'professional-state.json').read_text())['harness']);rows=[]
    def receiving(case):
        write(base/'control/case.json',case)
        result=json.loads(d('run','--rm','--network',project+'-edge','--ip',prefix+'32','--user','1000:1000','--mount',f'type=bind,source={h},target=/lab,readonly','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--mount',f'type=bind,source={base}/control,target=/control,readonly','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','/lab/receiving-client.py','receiving').stdout)
        rows.append({'case':case,'result':result});write(r/'evidence/final-receiving-matrix.json',rows);return result
    for name,envelope,header,low,high,symbol in [
        ('spf-aligned-dmarc-pass','sender@good.sender.test','sender@good.sender.test',250,251,'spf=pass'),
        ('spf-failure-alone-not-rejected','sender@bad.sender.test','sender@bad.sender.test',250,251,'spf=fail'),
        ('dmarc-none-unaligned-accepted','sender@good.sender.test','sender@none.sender.test',250,251,'dmarc=fail'),
        ('dmarc-quarantine-marked','sender@good.sender.test','sender@quarantine.sender.test',250,251,'dmarc=fail'),
        ('dmarc-reject-unaligned','sender@good.sender.test','sender@reject.sender.test',500,600,None),
        ('spf-temporary-dns-failure','sender@temp.sender.test','sender@temp.sender.test',400,500,None),
        ('hosted-domain-spoof-with-dmarc-none-refused','sender@good.sender.test','sender@oxymot.fr',500,600,None),
        ('gtube-detected','sender@good.sender.test','sender@good.sender.test',500,600,None)]:
        case={'envelope':envelope,'from':header}
        if name=='gtube-detected':case['body']='XJS*C4JDBQADN1.NSBN3*2IDNEN*GTUBE-STANDARD-ANTI-UBE-TEST-EMAIL*C.34X'
        value=receiving(case);check(name,low<=value['code']<high,value)
        if symbol:
            check(name+'-authentication-results',any(symbol in x for x in value.get('authentication_results',[])),value)
            check(name+'-forged-results-stripped',all('forged.invalid' not in x for x in value['authentication_results']))
    import email.utils
    tag='dkim-'+uuid.uuid4().hex;unsigned=('From: sender@dkim.sender.test\r\nTo: contact@oxymot.fr\r\nDate: '+email.utils.formatdate()+'\r\nMessage-ID: <'+tag+'@fixture.invalid>\r\nSubject: '+tag+'\r\n\r\nSigned legitimate payload\r\n').encode()
    signed=d('run','--rm','-i','--network','none','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--entrypoint','opendkim-testmsg','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d','-d','dkim.sender.test','-s','mail2026a','-k','/keys/dkim.pem','-C',input=unsigned).stdout;write(base/'control/signed.eml',signed)
    value=receiving({'signed':True,'tag':tag,'envelope':'sender@bad.sender.test'});check('aligned-dkim-dmarc-pass-despite-spf-fail',value['code']==250 and any('dkim=pass' in x and 'dmarc=pass' in x for x in value.get('authentication_results',[])),value)
    value=receiving({'signed':True,'tamper':True,'tag':tag,'envelope':'sender@bad.sender.test'});check('invalid-dkim-dmarc-rejected',500<=value['code']<600,value)
    logs=d('logs',project+'-rspamd-1');logs=(logs.stdout+logs.stderr).decode();check('native-dkim-reject-and-hosted-spoof-symbols-observed','R_DKIM_REJECT' in logs and 'HOSTED_DOMAIN_FROM' in logs and 'FORCE_ACTION_HOSTED_SPOOF' in logs)
    stats=d('exec',project+'-filter-cache-1','redis-cli','INFO','commandstats').stdout.decode();check('rspamd-redis-script-or-eval-operations-observed','cmdstat_script' in stats or 'cmdstat_evalsha' in stats,stats)
    p=current();d('compose','-p',project,'-f',p['compose_file'],'stop','rspamd')
    try:
        value=receiving({'from':'sender@good.sender.test','envelope':'sender@good.sender.test'});check('scanner-outage-temporary-rejection',400<=value['code']<500,value)
    finally:d('compose','-p',project,'-f',p['compose_file'],'start','rspamd')

def tls():
    keys=base/'keys';run(['openssl','req','-newkey','rsa:2048','-nodes','-subj','/CN=mail.oxymot.fr','-keyout',keys/'renewed.key','-out',keys/'renewed.csr'])
    write(keys/'renewed.ext',b'subjectAltName=DNS:mail.oxymot.fr\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n')
    run(['openssl','x509','-req','-in',keys/'renewed.csr','-CA',keys/'ca.pem','-CAkey',keys/'ca.key','-set_serial','4242','-days','30','-extfile',keys/'renewed.ext','-out',keys/'renewed.pem'])
    value=ctl('mail','tls','rotate','mail.oxymot.fr','--certificate-file',str(keys/'renewed.pem'),'--key-file',str(keys/'renewed.key'),'--ca-file',str(keys/'ca.pem'),'--if-revision',current()['revision'],'--request-id',str(uuid.uuid4()),'--execute','--json')
    check('real-cli-tls-renewal-and-native-endpoint-probes',value['ok'] and value['data']['changed'],value)
    check('tls-secret-references-follow-renewal',any(x['file']==str(keys/'renewed.pem') for x in json.loads((base/'config.json').read_text())['secret_sources']))
    check('code-maintenance-after-tls-renewal-preserves-live-tls',maintenance('upgrade','runtime')['ok'])

def closeout():
    p=current();tag='generic-'+uuid.uuid4().hex;state['generic_tag']=tag;save()
    value=json.loads(probe("import json,email.utils;from client import connect\nwith connect(1587) as s:s.sendmail('contact@oxymot.fr',['second@oxymot.fr'],'From: contact@oxymot.fr\\r\\nTo: second@oxymot.fr\\r\\nDate: '+email.utils.formatdate()+'\\r\\nMessage-ID: <"+tag+"@fixture.invalid>\\r\\nSubject: generic private delivery\\r\\n\\r\\nControlled generic application')\nprint(json.dumps({'accepted':True}))").stdout)
    check('generic-authorized-private-submission-final-candidate',value['accepted'])
    code="""import json,time,hashlib,email;from client import IMAP,ctx,cfg
with IMAP('dovecot',993,ssl_context=ctx) as s:
 s.login('second@oxymot.fr',cfg['second']);s.select('INBOX')
 for _ in range(120):
  ids=s.search(None,'HEADER','Message-ID','TAG')[1][0].split()
  if ids:break
  time.sleep(.25)
 assert len(ids)==1;raw=s.fetch(ids[0],'(BODY.PEEK[])')[1][0][1];m=email.message_from_bytes(raw);dkim=m.get_all('DKIM-Signature',[]);assert len(dkim)==1
 print(json.dumps({'copies':len(ids),'dkim_count':len(dkim),'sha256':hashlib.sha256(raw).hexdigest()}))
""".replace('TAG',tag)
    value=json.loads(probe(code).stdout);check('generic-private-message-read-imaps-single-signature',value['copies']==1 and value['dkim_count']==1,value)
    record=json.loads((pathlib.Path(p['backup_storage']['root'])/'metadata'/(state['backup_id']+'.json')).read_text());files=record['files'];dates=sorted(int(v['internaldate_mtime_ns']) for v in files.values() if 'internaldate_mtime_ns' in v)
    check('backup-seals-original-message-internaldate-timestamps',dates==[1600000000000000000,1610000000000000000],dates)
    need=[]
    for folder in ['native-professional3','native-public9']:
        k=r/'work'/folder/'keys';need += [v.encode() for v in json.loads((k/'client.json').read_text()).values()]
        for path in k.glob('*password*'):
            if path.is_file():need.append(path.read_bytes())
    need += [b'-----BEGIN PRIVATE KEY-----',b'-----BEGIN RSA PRIVATE KEY-----']
    logs=b''
    for pr in [project,'mail07ar-prof-f91c9ddb']:
        for role in p['compose']['services']:
            result=d('logs',pr+'-'+role+'-1');logs+=result.stdout+result.stderr
    result=d('logs','mail07ar-ghost-726ad8-ghost-1');logs+=result.stdout+result.stderr
    check('no-fixture-passwords-or-private-keys-in-complete-service-logs',not any(value and value in logs for value in need))
    core=json.loads(d('image','inspect','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d').stdout)[0]
    scanner=json.loads(d('image','inspect','sha256:6e42aca6db6336a43b3241925d7e9e680ffd8e76cefa3f6ebbf4c3ba3007411c').stdout)[0]
    check('filter-image-retains-immutable-native-base-layers',scanner['RootFS']['Layers'][:len(core['RootFS']['Layers'])]==core['RootFS']['Layers'])
    version=d('exec',project+'-rspamd-1','dpkg-query','-W','rspamd').stdout.decode().strip();check('selected-rspamd-package-version',version.split()[-1]=='4.3.1-1~73b8fe1~trixie',version)
    d('run','--rm','--network','none','--read-only','--cap-drop','ALL','--cap-add','NET_ADMIN','--cap-add','DAC_OVERRIDE','--mount',f'type=bind,source={r}/evidence/firewall.nft.example,target=/firewall.nft,readonly','--entrypoint','nft','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d','-c','-f','/firewall.nft');check('staged-ipv4-ipv6-firewall-native-syntax-check',True)
    code="""const fs=require('node:fs');const cfg=JSON.parse(fs.readFileSync(process.argv[1]));const registry=JSON.parse(fs.readFileSync(cfg.service.deployment.root+'/durable/registry/public/current.json'));const old=require(process.argv[2]);const next=require(process.argv[3]);const a=old.planMailService(cfg.service,{registry,secret_sources:cfg.secret_sources}),b=next.planMailService(cfg.service,{registry,secret_sources:cfg.secret_sources});console.log(JSON.stringify({same_configuration:JSON.stringify(a.artifacts)===JSON.stringify(b.artifacts)}));"""
    old=r/'work/debian-professional9/profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service';next=deb/'profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service'
    value=json.loads(run(['node','-e',code,base/'config.json',old,next]).stdout);check('receiving-proof-configurations-byte-identical-final-source',value['same_configuration'])
    check('controlled-queue-drained',not queue())

def closeout_metadata():
    p=current()
    version=d('exec',project+'-rspamd-1','dpkg-query','-W','rspamd').stdout.decode().strip();check('selected-rspamd-package-version',version.split()[-1]=='4.3.1-1~73b8fe1~trixie',version)
    d('run','--rm','--network','none','--read-only','--cap-drop','ALL','--cap-add','NET_ADMIN','--cap-add','DAC_OVERRIDE','--mount',f'type=bind,source={r}/evidence/firewall.nft.example,target=/firewall.nft,readonly','--entrypoint','nft','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d','-c','-f','/firewall.nft');check('staged-ipv4-ipv6-firewall-native-syntax-check',True)
    code="""const fs=require('node:fs');const cfg=JSON.parse(fs.readFileSync(process.argv[1]));const registry=JSON.parse(fs.readFileSync(cfg.service.deployment.root+'/durable/registry/public/current.json'));const old=require(process.argv[2]);const next=require(process.argv[3]);const a=old.planMailService(cfg.service,{registry,secret_sources:cfg.secret_sources}),b=next.planMailService(cfg.service,{registry,secret_sources:cfg.secret_sources});console.log(JSON.stringify({same_configuration:JSON.stringify(a.artifacts)===JSON.stringify(b.artifacts)}));"""
    old=r/'work/debian-professional9/profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service';next=deb/'profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer/capabilities/mail-service'
    value=json.loads(run(['node','-e',code,base/'config.json',old,next]).stdout);check('receiving-proof-configurations-byte-identical-final-source',value['same_configuration'])
    check('controlled-queue-drained',not queue())

def capacity():
    check('final-code-only-maintenance',maintenance('upgrade','runtime')['ok'])
    password=base/'keys/capacity-password';write(password,secrets.token_urlsafe(36).encode())
    box=admin('mailbox','create','capacity@oxymot.fr',password=password)['data'];ident=box['id'];p=current()
    record=json.loads((pathlib.Path(p['backup_storage']['root'])/'metadata'/(state['backup_id']+'.json')).read_text());seed=next(name for name in record['files'] if '/cur/' in '/'+name)
    source=(pathlib.Path(p['backup_storage']['data'])/state['backup_id']/seed).parent;target=base/'service/durable/mailboxes'/ident/'Maildir/cur'
    code="const fs=require('node:fs');const body=fs.readFileSync('/seed/'+fs.readdirSync('/seed')[0]);for(let i=0;i<6000;i++){const p='/target/capacity-'+String(i).padStart(6,'0')+':2,S';fs.writeFileSync(p,body,{mode:0o600,flag:'wx'});fs.utimesSync(p,1600000000,1600000000);}console.log(JSON.stringify({seeded:6000}));"
    value=json.loads(d('run','--rm','--network','none','--read-only','--memory','134217728','--cpus','1','--pids-limit','32','--user','5000:5000','--cap-drop','ALL','--mount',f'type=bind,source={source},target=/seed,readonly','--mount',f'type=bind,source={target},target=/target','--entrypoint','node',p['compose']['services']['policy']['image'],'-e',code).stdout);check('capacity-synthetic-maildir-seed',value['seeded']==6000)
    value=maintenance('backup-mailbox','capacity@oxymot.fr');check('native-dsync-6000-message-backup',value['ok'],value)
    file=pathlib.Path(p['backup_storage']['root'])/'metadata'/(value['data']['id']+'.json');manifest=json.loads(file.read_text());count=sum(1 for name in manifest['files'] if '/cur/' in '/'+name or '/new/' in '/'+name)
    check('backup-inventory-exceeds-previous-one-mib-buffer',file.stat().st_size>1048576 and count==6000,{'manifest_bytes':file.stat().st_size,'messages':count})
    check('final-existing-snapshot-restore',admin('mailbox','disable','recovery@oxymot.fr',extra=['--scope','all'])['ok'])
    check('final-sealed-snapshot-restores-after-renewal-and-upgrade',maintenance('restore-mailbox','recovery@oxymot.fr','--backup-id',state['backup_id'],'--confirm-mailbox',state['backup_target'])['ok'])
    check('final-recovery-account-reactivated',admin('mailbox','enable','recovery@oxymot.fr',extra=['--scope','all'])['ok'])

def submissions():
    import email
    for port in [465,587]:
        tag='submission-'+str(port)+'-'+uuid.uuid4().hex
        code="import json,email.utils;from client import connect\nwith connect("+str(port)+") as s:s.sendmail('contact@oxymot.fr',['second@oxymot.fr','sink@dest.invalid'],'From: contact@oxymot.fr\\r\\nTo: second@oxymot.fr\\r\\nDate: '+email.utils.formatdate()+'\\r\\nMessage-ID: <"+tag+"@fixture.invalid>\\r\\nSubject: controlled submission\\r\\n\\r\\nNative SMTP submission controlled recipients')\nprint(json.dumps({'accepted':True}))"
        check('authenticated-submission-body-'+str(port),json.loads(probe(code).stdout)['accepted'])
        witness=None
        for _ in range(120):
            for path in (base/'witness').glob('*.eml'):
                if tag.encode() in path.read_bytes():witness=path;break
            if witness:break
            time.sleep(.25)
        check('controlled-mx25-received-'+str(port),witness is not None)
        raw=witness.read_bytes();m=email.message_from_bytes(raw);check('outgoing-single-dkim-'+str(port),len(m.get_all('DKIM-Signature',[]))==1)
        d('run','--rm','-i','--network',project+'-edge','--dns',os.environ.get('MAIL07AR_SUBNET','10.248.57.')+'53','--entrypoint','opendkim-testmsg','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d',input=raw);check('native-outgoing-dkim-verification-'+str(port),True)
        code="import json,time;from client import IMAP,ctx,cfg\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('second@oxymot.fr',cfg['second']);s.select('INBOX')\n for _ in range(120):\n  ids=s.search(None,'HEADER','Message-ID','"+tag+"')[1][0].split()\n  if ids:break\n  time.sleep(.25)\n assert len(ids)==1\nprint(json.dumps({'copies':len(ids)}))"
        check('submission-delivered-imaps-once-'+str(port),json.loads(probe(code).stdout)['copies']==1)
    code="import json,hashlib;from client import IMAP,ctx,cfg\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('contact@oxymot.fr',cfg['contact']);s.select('INBOX');values=[hashlib.sha256(s.fetch(i,'(BODY.PEEK[])')[1][0][1]).hexdigest() for i in s.search(None,'ALL')[1][0].split()]\nprint(json.dumps(values))"
    current_hashes=json.loads(probe(code).stdout);received=json.loads((r/'evidence/final-receiving-matrix.json').read_text());expected=[v['result']['message_sha256'] for v in received if v['result'].get('message_sha256')]
    check('received-messages-persist-after-config-recreations-and-renewal',all(h in current_hashes for h in expected),{'retained_messages':len(expected)})
    check('final-controlled-queue-drained',not queue())

def capacity_resume():
    box=admin('mailbox','show','capacity@oxymot.fr')['data'];ident=box['id'];p=current()
    record=json.loads((pathlib.Path(p['backup_storage']['root'])/'metadata'/(state['backup_id']+'.json')).read_text());seed=next(name for name in record['files'] if '/cur/' in '/'+name)
    source=(pathlib.Path(p['backup_storage']['data'])/state['backup_id']/seed).parent;target=base/'service/durable/mailboxes'/ident/'Maildir/cur'
    code="const fs=require('node:fs');const body=fs.readFileSync('/seed/'+fs.readdirSync('/seed')[0]);for(let i=0;i<6000;i++){const p='/target/capacity-'+String(i).padStart(6,'0')+':2,S';fs.writeFileSync(p,body,{mode:0o600,flag:'wx'});fs.utimesSync(p,1600000000,1600000000);}console.log(JSON.stringify({seeded:6000}));"
    value=json.loads(d('run','--rm','--network','none','--read-only','--memory','134217728','--cpus','1','--pids-limit','32','--user','5000:5000','--cap-drop','ALL','--mount',f'type=bind,source={source},target=/seed,readonly','--mount',f'type=bind,source={target},target=/target','--entrypoint','node',p['compose']['services']['policy']['image'],'-e',code).stdout);check('capacity-synthetic-maildir-seed',value['seeded']==6000)
    value=maintenance('backup-mailbox','capacity@oxymot.fr');check('native-dsync-6000-message-backup',value['ok'],value)
    file=pathlib.Path(p['backup_storage']['root'])/'metadata'/(value['data']['id']+'.json');manifest=json.loads(file.read_text());count=sum(1 for name in manifest['files'] if '/cur/' in '/'+name or '/new/' in '/'+name)
    check('backup-inventory-exceeds-previous-one-mib-buffer',file.stat().st_size>1048576 and count==6000,{'manifest_bytes':file.stat().st_size,'messages':count})
    check('final-existing-snapshot-restore',admin('mailbox','disable','recovery@oxymot.fr',extra=['--scope','all'])['ok'])
    check('final-sealed-snapshot-restores-after-renewal-and-upgrade',maintenance('restore-mailbox','recovery@oxymot.fr','--backup-id',state['backup_id'],'--confirm-mailbox',state['backup_target'])['ok'])
    check('final-recovery-account-reactivated',admin('mailbox','enable','recovery@oxymot.fr',extra=['--scope','all'])['ok'])

def final_logs():
    import tarfile
    p=current();need=[]
    for folder in ['native-professional3','native-public9']:
        k=r/'work'/folder/'keys';need += [v.encode() for v in json.loads((k/'client.json').read_text()).values()]
        for path in k.glob('*password*'):
            if path.is_file():need.append(path.read_bytes())
    ghost=r/'work/ghost-real';need.append(json.loads((ghost/'owner.json').read_text())['password'].encode())
    for name in ['db-password','db-root-password','smtp-password']:need.append((ghost/name).read_bytes())
    logs=b''
    for pr in [project,'mail07ar-prof-f91c9ddb']:
        for role in p['compose']['services']:
            result=d('logs',pr+'-'+role+'-1');logs+=result.stdout+result.stderr
    result=d('logs','mail07ar-ghost-726ad8-ghost-1');logs+=result.stdout+result.stderr
    check('final-all-service-logs-exclude-all-fixture-credentials-and-private-keys',not any(value and value in logs for value in need+[b'-----BEGIN PRIVATE KEY-----',b'-----BEGIN RSA PRIVATE KEY-----']))
    with tarfile.open(next((r/'evidence/professional12').glob('*.tgz'))) as archive:
        packed=b''.join(archive.extractfile(member).read() for member in archive if member.isfile())
    check('final-package-excludes-actual-fixture-credentials',not any(value and value in packed for value in need))

def lock_folder_integrity():
    check('final-snapshot-integrity-runtime-upgrade',maintenance('upgrade','runtime')['ok'])
    code="import json;from client import IMAP,ctx\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('snapshot@oxymot.fr',open('/keys/backup-password').read());assert s.create('Archive/lock')[0]=='OK';assert s.append('Archive/lock','(\\\\Seen)',None,b'From: fixture@example.test\\r\\nSubject: retained lock suffix folder\\r\\n\\r\\nIntegrity fixture')[0]=='OK'\nprint(json.dumps({'created':True}))"
    check('ordinary-imap-folder-with-lock-suffix',json.loads(probe(code).stdout)['created'])
    good=maintenance('backup-mailbox','snapshot@oxymot.fr')['data']['id'];bad=maintenance('backup-mailbox','snapshot@oxymot.fr')['data']['id'];p=current();root=pathlib.Path(p['backup_storage']['root']);manifest=json.loads((root/'metadata'/(good+'.json')).read_text())
    check('lock-suffix-folder-message-in-sealed-manifest',any(name.startswith('.Archive.lock/cur/') for name in manifest['files']))
    bad_data=pathlib.Path(p['backup_storage']['data'])/bad
    code="const fs=require('node:fs');const d='/snapshot/.Archive.lock/cur';fs.appendFileSync(d+'/'+fs.readdirSync(d)[0],'controlled corruption');"
    d('run','--rm','--network','none','--read-only','--user','5000:5000','--cap-drop','ALL','--mount',f'type=bind,source={bad_data},target=/snapshot','--entrypoint','node',p['compose']['services']['policy']['image'],'-e',code)
    admin('mailbox','disable','recovery@oxymot.fr',extra=['--scope','all'])
    args=['mail','restore-mailbox','recovery@oxymot.fr','--backup-id',bad,'--confirm-mailbox',state['backup_target'],'--if-revision',current()['revision'],'--request-id',str(uuid.uuid4()),'--execute','--json','--config',base/'config.json']
    value=json.loads(run(['bash',deb/'bin/drumee-ctl','--profile','mail',*args],ok=False).stdout);check('modified-message-in-lock-suffix-folder-refused',not value['ok'] and value['code']=='MAIL_BACKUP_INTEGRITY_FAILURE',value)
    bad_file=root/'metadata'/(bad+'.json');record=json.loads(bad_file.read_text());record['phase']='rejected-tamper-fixture';write(bad_file,record)
    check('untampered-lock-suffix-folder-restores',maintenance('restore-mailbox','recovery@oxymot.fr','--backup-id',good,'--confirm-mailbox',state['backup_target'])['ok'])
    admin('mailbox','enable','recovery@oxymot.fr',extra=['--scope','all'])
    code="import json;from client import IMAP,ctx\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('recovery@oxymot.fr',open('/keys/backup-password').read());assert s.select('Archive/lock')[0]=='OK';ids=s.search(None,'ALL')[1][0].split();assert len(ids)==1;assert b'Integrity fixture' in s.fetch(ids[0],'(BODY.PEEK[])')[1][0][1]\nprint(json.dumps({'messages':len(ids)}))"
    check('restored-lock-suffix-folder-message-readable',json.loads(probe(code).stdout)['messages']==1)
    state['final_good_backup']=good;state['tamper_fixture']=bad;save()

def lock_folder_integrity_resume():
    code="import json;from client import IMAP,ctx\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('snapshot@oxymot.fr',open('/keys/backup-password').read());assert s.create('Archive/lock')[0]=='OK';assert s.append('Archive/lock','(\\\\Seen)',None,b'From: fixture@example.test\\r\\nSubject: retained lock suffix folder\\r\\n\\r\\nIntegrity fixture')[0]=='OK'\nprint(json.dumps({'created':True}))"
    check('ordinary-imap-folder-with-lock-suffix',json.loads(probe(code).stdout)['created'])
    good=maintenance('backup-mailbox','snapshot@oxymot.fr')['data']['id'];bad=maintenance('backup-mailbox','snapshot@oxymot.fr')['data']['id'];p=current();root=pathlib.Path(p['backup_storage']['root']);manifest=json.loads((root/'metadata'/(good+'.json')).read_text())
    check('lock-suffix-folder-message-in-sealed-manifest',any(name.startswith('.Archive.lock/cur/') for name in manifest['files']))
    bad_data=pathlib.Path(p['backup_storage']['data'])/bad
    code="const fs=require('node:fs');const d='/snapshot/.Archive.lock/cur';fs.appendFileSync(d+'/'+fs.readdirSync(d)[0],'controlled corruption');"
    d('run','--rm','--network','none','--read-only','--user','5000:5000','--cap-drop','ALL','--mount',f'type=bind,source={bad_data},target=/snapshot','--entrypoint','node',p['compose']['services']['policy']['image'],'-e',code)
    admin('mailbox','disable','recovery@oxymot.fr',extra=['--scope','all'])
    args=['mail','restore-mailbox','recovery@oxymot.fr','--backup-id',bad,'--confirm-mailbox',state['backup_target'],'--if-revision',current()['revision'],'--request-id',str(uuid.uuid4()),'--execute','--json','--config',base/'config.json']
    value=json.loads(run(['bash',deb/'bin/drumee-ctl','--profile','mail',*args],ok=False).stdout);check('modified-message-in-lock-suffix-folder-refused',not value['ok'] and value['code']=='MAIL_BACKUP_INTEGRITY_FAILURE',value)
    bad_file=root/'metadata'/(bad+'.json');record=json.loads(bad_file.read_text());record['phase']='rejected-tamper-fixture';write(bad_file,record)
    check('untampered-lock-suffix-folder-restores',maintenance('restore-mailbox','recovery@oxymot.fr','--backup-id',good,'--confirm-mailbox',state['backup_target'])['ok'])
    admin('mailbox','enable','recovery@oxymot.fr',extra=['--scope','all'])
    code="import json;from client import IMAP,ctx\nwith IMAP('dovecot',993,ssl_context=ctx) as s:\n s.login('recovery@oxymot.fr',open('/keys/backup-password').read());assert s.select('Archive/lock')[0]=='OK';ids=s.search(None,'ALL')[1][0].split();assert len(ids)==1;assert b'Integrity fixture' in s.fetch(ids[0],'(BODY.PEEK[])')[1][0][1]\nprint(json.dumps({'messages':len(ids)}))"
    check('restored-lock-suffix-folder-message-readable',json.loads(probe(code).stdout)['messages']==1)
    state['final_good_backup']=good;state['tamper_fixture']=bad;save()
