"""Targeted security checks on the already qualified retained synthetic fixture."""
import hashlib,json,os,pathlib,re,subprocess,time
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);base=r/'work/native-final';h=r/'work/harness-final/test/mail-service'
report=json.loads((base/'report.json').read_text());project=report['project']
if not re.fullmatch('mail07a-[a-f0-9]{8}',project):raise RuntimeError('FOREIGN_PROJECT')
out={'checks':[],'commands':[]};dest=r/'evidence/security-supplement.json'
def save():dest.write_text(json.dumps(out,indent=2)+'\n')
def run(args,ok=True):
    p=subprocess.run(args,capture_output=True,timeout=90)
    out['commands'].append({'argv':args,'exit':p.returncode,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest()});save()
    if ok and p.returncode:raise RuntimeError('SUPPLEMENT_COMMAND_FAILED')
    return p
def check(name,value=True):
    if not value:raise AssertionError(name)
    out['checks'].append({'name':name,'status':'PASS'});save();print('PASS '+name,flush=True)
compose=['docker','compose','-p',project,'-f',str(base/'compose.json')]
client='sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b'
def probe(code,ip='10.244.57.12'):
    args=['docker','run','--rm','--network',project+'-edge','--ip',ip,'--user','1000:1000','--mount',f'type=bind,source={base}/keys,target=/keys,readonly','--mount',f'type=bind,source={h},target=/lab,readonly','--entrypoint','python3',client,'-c',"import sys;sys.path.insert(0,'/lab');sys.argv=['probe','probe'];"+code]
    return json.loads(run(args).stdout)
legacy=run(['docker','ps','--format','{{.ID}}']).stdout.splitlines()
try:
    run([*compose,'up','-d'])
    for _ in range(60):
        health=json.loads(run(['docker','inspect',project+'-postfix-1']).stdout)[0]['State'].get('Health',{}).get('Status')
        if health=='healthy':break
        time.sleep(.5)
    else:raise RuntimeError('MAIL_NOT_READY')
    value=probe("""import json,imaplib
from client import IMAP,ctx,cfg,connect
with IMAP('dovecot',993,ssl_context=ctx,timeout=15) as s:
 try:s.login('fourth@other.invalid',cfg['second']+'-invalid')
 except imaplib.IMAP4.error:pass
 else:raise AssertionError('invalid IMAP accepted')
with IMAP('dovecot',993,ssl_context=ctx,timeout=15) as s:
 s.login('fourth@other.invalid',cfg['second']);s.select('INBOX');ids=s.search(None,'SUBJECT','mail07a-')[1][0].split();assert len(ids)==1
with connect(1587,'ghost') as s:
 assert s.mail('contact@oxymot.fr')[0]==250;s.rset()
print(json.dumps({'imap_invalid_refused':True,'pre_restart_message_retained':True,'private_authenticated_submission':True}))
""")
    for name in value:check(name,value[name])
    value=probe("""import runpy,sys,io,contextlib,json
sys.argv=['probe','postfix','forbidden'];output=io.StringIO()
with contextlib.redirect_stdout(output):runpy.run_path('/lab/private-probe.py',run_name='__main__')
value=json.loads(output.getvalue());assert value['status']=='PASS' and value['access_blocked'];print(json.dumps({'private_unapproved_source_refused':True}))
""",'10.244.57.200')
    check('private_unapproved_source_refused',value['private_unapproved_source_refused'])
    value=probe("""import json
from client import connect
codes=[]
with connect() as s:
 for _ in range(65):
  code=s.mail('contact@oxymot.fr')[0];codes.append(code)
  if code>=400:break
  s.rset()
assert 400<=codes[-1]<500
with connect(auth='oxymotion') as s:assert s.mail('second@oxymot.fr')[0]==250;s.rset()
print(json.dumps({'account_rate_limit_refuses':True,'other_account_unaffected':True,'accepted_attempts':sum(c==250 for c in codes)}))
""")
    check('account_rate_limit_refuses',value['account_rate_limit_refuses']);check('other_account_unaffected',value['other_account_unaffected']);out['rate_observation']=value
    run([*compose,'restart','policy']);time.sleep(1)
    value=probe("""import json
from client import connect
with connect() as s:assert 400<=s.mail('contact@oxymot.fr')[0]<500
print(json.dumps({'rate_limit_survives_policy_restart':True}))
""")
    check('rate_limit_survives_policy_restart',value['rate_limit_survives_policy_restart'])
    secrets=list(json.loads((base/'keys/client.json').read_text()).values())
    for role in ['postfix','dovecot','opendkim','policy']:
        logs=run([*compose,'logs','--no-color',role]).stdout
        if any(isinstance(v,str) and v.encode() in logs for v in secrets):raise RuntimeError('SECRET_IN_LOG')
        if b'-----BEGIN PRIVATE KEY-----' in logs:raise RuntimeError('PRIVATE_KEY_IN_LOG')
    check('current_fixture_passwords_and_private_keys_absent_from_service_logs')
    out['status']='PASS'
except Exception as error:
    out['status']='FAIL';out['error_type']=type(error).__name__;out['error']=str(error);raise
finally:
    run([*compose,'stop'],ok=False)
    after=run(['docker','ps','--format','{{.ID}}']).stdout.splitlines()
    out['legacy_running_containers_preserved']=set(legacy).issubset(after);save()
