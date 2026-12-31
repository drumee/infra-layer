#!/usr/bin/env python3
"""Integrated synthetic authority/SMTP/DKIM security witnesses."""
import importlib.util,pathlib,sys,base64,email
s=importlib.util.spec_from_file_location('common',pathlib.Path(__file__).with_name('lab-common.py'));m=importlib.util.module_from_spec(s);sys.modules['common']=m;s.loader.exec_module(m)
from common import *
report={'checks':[]}
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});save('security.json',report);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
cfg=json.loads(C.read_text());dns=json.loads((B/'control/dns.json').read_text())
for key in cfg['service']['dkim']:
 source=next(s['file'] for s in cfg['secret_sources'] if s['ref']==key['key_ref']);public=run(['openssl','pkey','-in',source,'-pubout','-outform','DER']).stdout
 dns[key['selector']+'._domainkey.'+key['domain']]={'txt':['v=DKIM1; k=rsa; p='+base64.b64encode(public).decode()]}
(B/'control/dns.json').write_text(json.dumps(dns))
for user,sender in [('ghost','contact@oxymot.fr'),('pilot-app','send@pilot.oxymot.fr'),('ghost-somanos','contact@somanos.com')]:
 check('valid-rfc-message-submitted-'+user,probe(dict(action='send',user=user,sender=sender,tag='dkim-'+user))['ok'])
time.sleep(3)
domains=set()
for file in sorted((B/'witness').glob('message-*.eml')):
 raw=file.read_bytes();message=email.message_from_bytes(raw);signature=message.get('DKIM-Signature','');domain=next((part.strip()[2:] for part in signature.replace('\n','').split(';') if part.strip().startswith('d=')),None)
 if not message.get('Date') or domain in domains or domain not in ['somanos.com','oxymot.fr','pilot.oxymot.fr']:continue
 verify=run(['docker','run','--rm','-i','--network','mail08-authority-edge','--dns','10.248.80.53','--entrypoint','opendkim-testmsg','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d'],input=raw,ok=False)
 check('actual-native-signature-verifies-'+domain,verify.returncode==0);domains.add(domain)
check('three-independent-dkim-identities-witnessed',domains=={'somanos.com','oxymot.fr','pilot.oxymot.fr'})
names=['mail08-authority-'+role+'-1' for role in ['postfix','dovecot','opendkim','policy']]
def process_ids():return {c['Name']:(c['Id'],c['State']['StartedAt']) for c in json.loads(run(['docker','inspect',*names]).stdout)}
before=process_ids()
if '--resume-quota' not in sys.argv:
 passwords=json.loads((PRIVATE/'passwords.json').read_text());password=uuid.uuid4().hex+'-MAIL08-test'
 passwords['quota-app']=password;(PRIVATE/'passwords.json').write_text(json.dumps(passwords))
 cli('account','create','quota-app',opts=['--sender-only','--envelope-from','contact@somanos.com','--header-from','contact@somanos.com','--per-minute','2','--per-day','3','--max-recipients','1'],password=password,mutate=True);cli('account','enable','quota-app',mutate=True)
else:
 passwords=json.loads((PRIVATE/'passwords.json').read_text());cli('account','password','quota-app',password=passwords['quota-app'],mutate=True);cli('account','enable','quota-app',mutate=True)
passwords=json.loads((PRIVATE/'passwords.json').read_text());password=passwords['quota-app']
check('quota-rejects-multiple-recipients',not probe(dict(action='send',user='quota-app',sender='contact@somanos.com',to=['one@dest.invalid','two@dest.invalid'],tag='quota-multi'))['ok'])
accepted=0
for i in range(3):
 result=probe(dict(action='send',user='quota-app',sender='contact@somanos.com',tag='quota-minute-'+str(i)))
 if result['ok']:accepted+=1
check('rolling-minute-quota-enforced',0<accepted<=2 and not result['ok'])
check('independent-account-not-blocked-by-other-quota',probe(dict(action='verify',user='ghost-somanos'))['ok'])
old=password;password=uuid.uuid4().hex+'-MAIL08-rotated';passwords['quota-app-old']=old;passwords['quota-app']=password;(PRIVATE/'passwords.json').write_text(json.dumps(passwords))
cli('account','password','quota-app',password=password,mutate=True)
check('old-credential-rejected-after-native-rotation',not probe(dict(action='verify',user='quota-app',credential_key='quota-app-old'))['ok'])
check('replacement-credential-authenticates',probe(dict(action='verify',user='quota-app'))['ok'])
cli('account','disable','quota-app',mutate=True);check('revoked-account-refused',not probe(dict(action='verify',user='quota-app'))['ok'])
cli('schema','down',mutate=True,expected='MAIL_SCHEMA_FEATURES_IN_USE');check('schema-rollback-refuses-active-features',True)
check('all-hot-operations-preserve-provider-container-lifetimes',process_ids()==before)
check('historical-imaps-remains-readable',bool(probe(dict(action='imap',user='second@oxymot.fr',tag='mail08-inbound')).get('messages')))
value=status();check('authority-revisions-remain-coherent',value['desired_revision']==value['applied_revision'] and value['data']['pending_operation'] is None)
report['status']='PASS_INTEGRATED_SECURITY';save('security.json',report)
