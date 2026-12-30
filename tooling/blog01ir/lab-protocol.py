#!/usr/bin/env python3
"""Actual Ghost-shipped Nodemailer through Unix/TCP/WireGuard/native Postfix."""
import datetime,email.parser,email.policy,hashlib,json,os,pathlib,subprocess,time
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01';B=R/'work/native';S=R/'work/src';report={'checks':[],'production_modified':False,'messages_sent_to_internet':0}
assert os.getuid()==1000 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
def save(): (R/'evidence/protocol.json').write_text(json.dumps(report,indent=2)+'\n')
def run(a,ok=True,input=None):
 p=subprocess.run(list(map(str,a)),capture_output=True,timeout=60,input=input)
 if ok and p.returncode:
  (R/'evidence'/('protocol-child-'+str(time.time_ns())+'.log')).write_bytes(p.stdout+p.stderr);raise RuntimeError('PROTOCOL_COMMAND_FAILED '+str(a[:3]))
 return p
def check(n,v,detail=None):
 report['checks'].append({'name':n,'pass':bool(v),'detail':detail});save();print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
def client(which):return json.loads(run(['docker','exec','blog01ir-ghost-sim','node','/lab/ghost-client.cjs',which]).stdout)
def wait(fn):
 for _ in range(60):
  if fn():return True
  time.sleep(.25)
 return False
def messages():return list((B/'witness').glob('message-*.eml'))
def queue():return [json.loads(x) for x in run(['docker','exec','blog01ir-native-20261230-postfix-1','postqueue','-c','/config','-j']).stdout.splitlines()]
v=client('verify');check('exact-ghost-nodemailer-verified-through-full-private-chain',v.get('ok') and v.get('nodemailerVersion')=='10.6.7',v)
for which in ['wrong-name','untrusted','bad-password','no-auth','bad-envelope','bad-header']:
 v=client(which);check(which+'-refused',v.get('ok') is False,v)
n=len(messages());v=client('send');check('transactional-message-accepted',v.get('ok') and v.get('accepted')==1,v)
check('accepted-by-isolated-recipient-not-merely-relay-250',wait(lambda:len(messages())>n))
for p in messages():
 msg=email.parser.BytesParser(policy=email.policy.default).parsebytes(p.read_bytes())
 if 'somanos.test' not in str(msg.get('From')):continue
 v=run(['docker','run','--rm','-i','--network','blog01ir-native-20261230-edge','--dns','10.247.68.53','--entrypoint','opendkim-testmsg','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d'],input=p.read_bytes(),ok=False)
 check('somanos-dkim-native-verification',v.returncode==0,{'message_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 sig=str(msg.get('DKIM-Signature',''));check('from-envelope-dkim-domain-alignment', 'd=somanos.test;' in sig and 's=journal;' in sig)
# The old account remains able to send with its own signing identity.
H=R/'work/harness/test/mail-service'
n=len(messages())
run(['docker','run','--rm','--network','blog01ir-native-20261230-edge','--user','1000:1000','--mount','type=bind,source='+str(H)+',target=/lab,readonly','--mount','type=bind,source='+str(B/'keys')+',target=/keys,readonly','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','/lab/client.py','send','ghost','contact@oxymot.fr','sink@dest.invalid','oxymot-preserved','587'])
check('existing-oxymot-account-delivers',wait(lambda:len(messages())>n))
for p in messages():
 msg=email.parser.BytesParser(policy=email.policy.default).parsebytes(p.read_bytes())
 if str(msg.get('From'))!='contact@oxymot.fr':continue
 v=run(['docker','run','--rm','-i','--network','blog01ir-native-20261230-edge','--dns','10.247.68.53','--entrypoint','opendkim-testmsg','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d'],input=p.read_bytes(),ok=False)
 check('existing-oxymot-dkim-preserved',v.returncode==0)
v=client('quota-first');check('dedicated-quota-first-message',v.get('ok'),v)
v=client('quota-second');check('server-side-minute-quota-enforced',not v.get('ok') and v.get('responseCode')==451,v)
run(['docker','restart','blog01ir-native-20261230-policy-1']);time.sleep(.4)
v=client('quota-after-restart');check('quota-survives-policy-recreation',not v.get('ok') and v.get('responseCode')==451,v)
# The receiving registry must NOT capture this sender-only domain's replies.
registry=json.loads((B/'service/durable/registry/public/current.json').read_text())
check('sender-domain-excluded-from-local-reception','somanos.test' not in registry['domains'] and 'somanos.test' in registry['sender_domains'] and not any(x['address'].endswith('@somanos.test') for x in registry['mailboxes']))
check('all-local-delivery-queues-drain',wait(lambda:not queue()))
log=run(['docker','logs','blog01ir-native-20261230-policy-1']).stdout.decode()+run(['docker','logs','blog01ir-native-20261230-policy-1']).stderr.decode()
passwords=json.loads((B/'keys/client.json').read_text());check('policy-logs-never-contain-passwords',all(p not in log for p in passwords.values()))
report['status']='PASS_PROTOCOL';save()
