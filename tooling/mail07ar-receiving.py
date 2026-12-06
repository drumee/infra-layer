"""Differential native receiving qualification on a new retained testbox fixture."""
import base64,hashlib,json,os,pathlib,re,shutil,socket,subprocess,tarfile
os.umask(0o077)
run=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])
if socket.gethostname()!='testbox' or run!=pathlib.Path.home()/'artifacts/infra-layer/MAIL-07AR/finalization-20261205':raise RuntimeError('TESTBOX_RUN_REQUIRED')
attempt=os.environ.get('MAIL07AR_ATTEMPT','receiving')
if not re.fullmatch('[a-z0-9-]{1,32}',attempt):raise RuntimeError('ATTEMPT_INVALID')
src=run/'work/src';h=run/('work/harness-'+attempt)
if h.exists():raise RuntimeError('ATTEMPT_ALREADY_EXISTS')
shutil.copytree(src/'test/mail-service',h/'test/mail-service');shutil.copytree(src/'docs/mail-01',h/'docs/mail-01')
here=h/'test/mail-service'
for p in here.iterdir():
    if p.is_file():p.write_text(p.read_text().replace('10.243.47.','10.245.57.').replace('[10, 243, 47,','[10, 245, 57,').replace('sha256:ab41ba434fa20afd54f71f43fc31ad2aaa94260193a4e9b56cc0e5c971fb1a56','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d').replace('sha256:36afa984f1187ff7fef17356fa7ead13af9a756681ac4a0c234a58fdc38f47e8','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b'))
p=here/'prepare.cjs';t=p.read_text().replace('const registry =','spec.filtering = i.filtering; spec.security = {auth_attempts:8,auth_window_seconds:60};\nconst registry =',1);p.write_text(t)
p=here/'run.py';whole=p.read_text();prefix=whole.split('    # First real submission')[0];suffix='except Exception as e:'+whole.split('except Exception as e:',1)[1]
prefix=prefix.replace("base=pathlib.Path(tempfile.mkdtemp(prefix='mail02-native-'));project='mail02-'+uuid.uuid4().hex[:8]", "base=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'work/native-"+attempt+"';base.mkdir(mode=0o700);project='mail07ar-'+uuid.uuid4().hex[:8]")
prefix=prefix.replace("    return r\n", "    write(base/'incremental-report.json',report)\n    return r\n",1)
prefix=prefix.replace("'verifiers':verifiers,'output':", "'verifiers':verifiers,'filtering':json.loads(os.environ['MAIL07AR_FILTERING']),'output':")
prefix=prefix.replace("'/lab/dns.cjs'","'/lab/receiving-dns.cjs'")
marker="    d('compose','-p',project,'-f',str(file),'up','-d')"
dns_setup="""    dns={'mx.dest.invalid':{'a':['10.245.57.54']},'dest.invalid':{'mx':['mx.dest.invalid']}}
    for domain,policy in [('good.sender.test','pass'),('bad.sender.test','fail'),('temp.sender.test','temp'),('none.sender.test','pass'),('quarantine.sender.test','fail'),('reject.sender.test','fail')]:
        dns[domain]={'servfail':True} if policy=='temp' else {'txt':['v=spf1 '+('ip4:10.245.57.0/24 ' if policy=='pass' else '')+'-all']}
    for domain,policy in [('good.sender.test','reject'),('bad.sender.test','none'),('none.sender.test','none'),('quarantine.sender.test','quarantine'),('reject.sender.test','reject'),('dkim.sender.test','reject'),('oxymot.fr','reject')]:dns['_dmarc.'+domain]={'txt':['v=DMARC1; p='+policy]}
    dns['mail2026a._domainkey.dkim.sender.test']={'txt':[(base/'control/dkim-txt').read_text()]}
    write(base/'control/dns.json',dns)
"""
assert marker in prefix;prefix=prefix.replace(marker,dns_setup+marker,1)
body="""    wait(lambda:json.loads(d('inspect',project+'-rspamd-1').stdout)[0]['State'].get('Health',{}).get('Status')=='healthy')
    d('exec',project+'-rspamd-1','rspamadm','configtest')
    incoming_probe = [11]
    def receiving(case):
        incoming_probe[0] += 1
        write(base/'control/case.json',case)
        response=d('run','--rm','--network',project+'-edge','--ip','10.245.57.'+str(incoming_probe[0]),'--user','1000:1000','--mount',f'type=bind,source={HERE},target=/lab,readonly','--mount',f'type=bind,source={keys},target=/keys,readonly','--mount',f'type=bind,source={base}/control,target=/control,readonly','--entrypoint','python3',CLIENT_IMAGE,'/lab/receiving-client.py','receiving')
        return json.loads(response.stdout)
    for name,sender,header,expect,symbol in [
        ('spf-aligned-dmarc-pass','sender@good.sender.test','sender@good.sender.test',250,'spf=pass'),
        ('spf-failure-alone-not-rejected','sender@bad.sender.test','sender@bad.sender.test',250,'spf=fail'),
        ('dmarc-none-unaligned-accepted','sender@good.sender.test','sender@none.sender.test',250,'dmarc=fail'),
        ('dmarc-quarantine-marked','sender@good.sender.test','sender@quarantine.sender.test',250,'dmarc=fail'),
        ('dmarc-reject-unaligned','sender@good.sender.test','sender@reject.sender.test',550,''),
        ('spf-temporary-dns-failure','sender@temp.sender.test','sender@temp.sender.test',451,''),
        ('hosted-domain-spoof-refused','sender@good.sender.test','sender@oxymot.fr',550,''),
        ('gtube-detected','sender@good.sender.test','sender@good.sender.test',550,'')]:
        case={'from':header,'envelope':sender}
        if name=='gtube-detected':case['body']='XJS*C4JDBQADN1.NSBN3*2IDNEN*GTUBE-STANDARD-ANTI-UBE-TEST-EMAIL*C.34X'
        result=receiving(case);write(base/(name+'.json'),result)
        check(name,result['code']==expect,(result['code'],result.get('authentication_results')))
        if symbol:check(name+'-authentication-results',any(symbol in x for x in result['authentication_results']))
        if result['code']==250:check(name+'-forged-results-stripped',all('forged.invalid' not in x for x in result['authentication_results']))
    tag='signed-'+uuid.uuid4().hex
    unsigned=('From: sender@dkim.sender.test\\r\\nTo: contact@oxymot.fr\\r\\nDate: '+__import__('email.utils').utils.formatdate()+'\\r\\nMessage-ID: <'+tag+'@fixture.invalid>\\r\\nSubject: '+tag+'\\r\\n\\r\\nSigned legitimate payload\\r\\n').encode()
    signed=d('run','--rm','-i','--network','none','--mount',f'type=bind,source={keys},target=/keys,readonly','--entrypoint','opendkim-testmsg',IMAGE,'-d','dkim.sender.test','-s','mail2026a','-k','/keys/dkim.pem','-C',input=unsigned).stdout
    write(base/'control/signed.eml',signed)
    result=receiving({'signed':True,'tag':tag,'envelope':'sender@bad.sender.test'})
    check('dkim-aligned-dmarc-pass',result['code']==250 and any('dkim=pass' in x and 'dmarc=pass' in x for x in result['authentication_results']),result)
    result=receiving({'signed':True,'tamper':True,'tag':tag,'envelope':'sender@bad.sender.test'})
    check('invalid-dkim-unaligned-dmarc-rejected',result['code']==550,result)
    d('compose','-p',project,'-f',str(file),'stop','rspamd')
    result=receiving({'from':'sender@good.sender.test','envelope':'sender@good.sender.test'})
    check('filter-outage-tempfails-before-acceptance',400<=result['code']<500,result)
    d('compose','-p',project,'-f',str(file),'start','rspamd')
    report['status']='PASS_RECEIVING_DIFFERENTIAL'
"""
p.write_text(prefix+body+suffix)
for role in ['rspamd','filter-cache']:
    # Existing harness retains all logs; add the two new services to its finalizer.
    pass
t=p.read_text().replace("['postfix','dovecot','opendkim','policy','mx','dns']","['postfix','dovecot','opendkim','policy','rspamd','filter-cache','mx','dns']");p.write_text(t)
f={'engine':'rspamd','rspamd_image':'local/rspamd@sha256:6e42aca6db6336a43b3241925d7e9e680ffd8e76cefa3f6ebbf4c3ba3007411c','redis_image':'local/redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf','dns_servers':['10.245.57.53']}
archive=pathlib.Path(os.environ.get('MAIL07AR_ARCHIVE',str(run/'evidence/drumee-infra-layer-0.1.0-alpha.7-mail07.1.tgz')))
consumer=run/('work/consumer-'+attempt)
module=consumer/'node_modules/@drumee/infra-layer';module.mkdir(parents=True,mode=0o700)
subprocess.run(['tar','-xzf',str(archive),'-C',str(module),'--strip-components=1'],check=True)
(consumer/'package.json').write_text('{}')
(consumer/'mail02-receipt.json').write_text(json.dumps({'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}))
env={**os.environ,'MAIL02_CONSUMER':str(consumer),'MAIL02_NODE_IMAGE':'sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36','MAIL02_RETAIN_RUNTIME':'1','MAIL07AR_FILTERING':json.dumps(f)}
result=subprocess.run(['python3','-B',str(p)],env=env)
raise SystemExit(result.returncode)
