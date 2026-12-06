"""Continue only uncompleted receiving assertions on the same sealed runtime.

The original assertion expected 550 instead of Rspamd's valid 554 rejection;
its failed receipt remains intact. No daemon/configuration bytes are changed.
"""
import email.utils,hashlib,json,os,pathlib,subprocess,time,uuid
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);base=r/'work/native-verification';here=r/'work/harness-verification/test/mail-service'
initial=json.loads((base/'report.json').read_text());project=initial['project'];out={'checks':[],'commands':[]};resume=os.environ.get('MAIL07AR_RESUME')=='logs';destination=r/('evidence/receiving-continuation-v2.json' if resume else 'evidence/receiving-continuation.json')
def save():destination.write_text(json.dumps(out,indent=2)+'\n')
def d(*args,input=None):
    p=subprocess.run(['docker',*map(str,args)],input=input,capture_output=True,timeout=90);out['commands'].append({'argv':['docker',*map(str,args)],'exit':p.returncode,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest()});save()
    if p.returncode:raise RuntimeError('CONTROLLED_COMMAND_FAILED')
    return p.stdout + (p.stderr if args and args[0]=='logs' else b'')
def check(name,condition,detail=None):
    out['checks'].append({'name':name,'pass':bool(condition),'detail':detail});save();print(('PASS ' if condition else 'FAIL ')+name,flush=True)
    if not condition:raise AssertionError(name)
def write(p,v):p.write_bytes(v if isinstance(v,bytes) else json.dumps(v).encode());p.chmod(0o600)
address=[30]
def receiving(case):
    address[0]+=1;write(base/'control/case.json',case)
    return json.loads(d('run','--rm','--network',project+'-edge','--ip','10.245.57.'+str(address[0]),'--user','1000:1000','--mount',f'type=bind,source={here},target=/lab,readonly','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--mount',f'type=bind,source={base}/control,target=/control,readonly','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','/lab/receiving-client.py','receiving'))
try:
    if not resume:
        for name,envelope,header,body,low,high in [
            ('dmarc-reject-unaligned','sender@good.sender.test','sender@reject.sender.test','Business message',500,600),
            ('spf-temporary-dns-failure','sender@temp.sender.test','sender@temp.sender.test','Business message',400,500),
            ('hosted-domain-spoof-refused','sender@good.sender.test','sender@oxymot.fr','Business message',500,600),
            ('gtube-detected','sender@good.sender.test','sender@good.sender.test','XJS*C4JDBQADN1.NSBN3*2IDNEN*GTUBE-STANDARD-ANTI-UBE-TEST-EMAIL*C.34X',500,600)]:
            result=receiving({'from':header,'envelope':envelope,'body':body});check(name,low<=result['code']<high,result)
        tag='dkim-'+uuid.uuid4().hex
        unsigned=('From: sender@dkim.sender.test\r\nTo: contact@oxymot.fr\r\nDate: '+email.utils.formatdate()+'\r\nMessage-ID: <'+tag+'@fixture.invalid>\r\nSubject: '+tag+'\r\n\r\nSigned legitimate payload\r\n').encode()
        signed=d('run','--rm','-i','--network','none','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--entrypoint','opendkim-testmsg','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d','-d','dkim.sender.test','-s','mail2026a','-k','/keys/dkim.pem','-C',input=unsigned)
        write(base/'control/signed.eml',signed)
        result=receiving({'signed':True,'tag':tag,'envelope':'sender@bad.sender.test'})
        check('dkim-aligned-dmarc-pass',result['code']==250 and any('dkim=pass' in x and 'dmarc=pass' in x for x in result.get('authentication_results',[])),result)
        result=receiving({'signed':True,'tamper':True,'tag':tag,'envelope':'sender@bad.sender.test'});check('invalid-dkim-dmarc-rejected',500<=result['code']<600,result)
    logs=d('logs',project+'-rspamd-1').decode();check('invalid-dkim-symbol-observed','R_DKIM_REJECT' in logs)
    d('compose','-p',project,'-f',str(base/'compose.json'),'stop','rspamd')
    result=receiving({'from':'sender@good.sender.test','envelope':'sender@good.sender.test'});check('filter-outage-tempfails-before-acceptance',400<=result['code']<500,result)
    d('compose','-p',project,'-f',str(base/'compose.json'),'start','rspamd');out['status']='PASS';save()
except Exception as error:out['status']='FAIL';out['error_type']=type(error).__name__;out['error']=str(error);save();raise
