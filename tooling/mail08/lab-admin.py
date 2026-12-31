#!/usr/bin/env python3
"""Actual owner CLI and native mail witness on synthetic production-shaped data."""
import importlib.util,pathlib,sys,secrets
s=importlib.util.spec_from_file_location('common',pathlib.Path(__file__).with_name('lab-common.py'));m=importlib.util.module_from_spec(s);sys.modules['common']=m;s.loader.exec_module(m)
from common import *
report={'checks':[]};baseline='--baseline' in sys.argv
reportfile=R/'evidence'/('legacy-admin.json' if baseline else 'administration.json')
if reportfile.exists():reportfile.rename(reportfile.with_name(reportfile.stem+'-attempt-'+str(time.time_ns())+'.json'))
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});save('legacy-admin.json' if baseline else 'administration.json',report);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
def wait(fn):
 for _ in range(60):
  v=fn()
  if v:return v
  time.sleep(.25)
 return False
if baseline:
 run(['node',L/'profiles/mail/lifecycle.cjs','install','--config',C,'--execute'])
 value=status(old=True);check('historical-authority-bootstrap-with-native-frozen-sdk',value['ok'])
 registry=json.loads((B/'service/durable/registry/public/current.json').read_text());check('eleven-mailboxes-two-receiving-domains',len(registry['mailboxes'])==11 and len(json.loads(C.read_text())['service']['domains'])==2)
 for user,sender in [('ghost','contact@oxymot.fr'),('pilot-app','send@pilot.oxymot.fr')]:
  check('legacy-'+user+'-smtp-delivers',probe(dict(action='send',user=user,sender=sender,tag='legacy-'+user))['ok'])
 check('legacy-inbound-primary',probe(dict(action='send',user='ghost',sender='contact@oxymot.fr',to=['second@oxymot.fr'],tag='mail08-inbound'))['ok'])
 check('legacy-imaps-actual-message',bool(wait(lambda:probe(dict(action='imap',user='second@oxymot.fr',tag='mail08-inbound')).get('messages'))))
 check('legacy-mx-receives-both-domain-signatures',wait(lambda:len(list((B/'witness').glob('message-*.eml')))>=2))
 report['status']='PASS_LEGACY_AUTHORITY';save('legacy-admin.json',report);raise SystemExit(0)
if not (R/'evidence/historical-backup.json').exists():raise RuntimeError('HISTORICAL_BACKUP_REQUIRED_BEFORE_MIGRATION')
before=json.loads((B/'prepared.json').read_text())['plan']['registry'];db=B/'service/durable/operator-state/admin/registry.sqlite3';inode=db.stat().st_ino
for box in before['mailboxes']:box.setdefault('credential_generation',1)
if '--verify-existing' not in sys.argv:
 current=prepared()
 pending=B/'service/durable/operator-state/professional-maintenance-pending'
 request=json.loads(pending.read_text())['id'] if pending.exists() else str(uuid.uuid4())
 result=run(['bash',P/'bin/drumee-ctl','--profile','mail','mail','upgrade','runtime','--config',C,'--if-revision',current['revision'],'--request-id',request,'--execute','--json'])
 check('native-code-only-upgrade-through-owner-maintenance',json.loads(result.stdout)['ok'])
 value=cli('schema','up',mutate=True);check('explicit-schema-migration-no-authority-replacement',value['data']['schema_version']==2 and db.stat().st_ino==inode)
 key=B/'keys/somanos.pem';run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',key]);key.chmod(0o600)
 cli('sender-domain','create','somanos.com',opts=['--dkim-selector','mail08','--key-ref','secret:mail-dkim/somanos','--key-file',str(key)],mutate=True)
 check('sender-domain-is-not-a-receiving-domain','somanos.com' not in json.loads(C.read_text())['service']['domains'])
 password=secrets.token_urlsafe(36);(PRIVATE/'passwords.json').write_text(json.dumps({'ghost-somanos':password}));(PRIVATE/'passwords.json').chmod(0o600)
 cli('account','create','ghost-somanos',opts=['--sender-only','--envelope-from','contact@somanos.com','--header-from','contact@somanos.com','--per-minute','10','--per-day','100','--max-recipients','5'],password=password,mutate=True)
 check('new-identity-disabled-until-explicit-enable',not probe(dict(action='verify',user='ghost-somanos'))['ok'])
 cli('account','enable','ghost-somanos',mutate=True)
check('dedicated-app-authenticates',probe(dict(action='verify',user='ghost-somanos'))['ok'])
check('integrated-app-delivers',probe(dict(action='send',user='ghost-somanos',sender='contact@somanos.com',tag='integrated-somanos'))['ok'])
for which,extra in [('oxymot',dict(sender='contact@oxymot.fr')),('arbitrary',dict(sender='evil@unregistered.test')),('header',dict(sender='contact@somanos.com',header_from='contact@oxymot.fr'))]:
 check('refuse-'+which+'-sender',not probe(dict(action='send',user='ghost-somanos',tag='negative-'+which,**extra))['ok'])
check('tls-name-refused',not probe(dict(action='verify',user='ghost-somanos',tls_name='wrong.invalid'))['ok'])
check('tls-untrusted-refused',not probe(dict(action='verify',user='ghost-somanos',untrusted=True))['ok'])
check('plaintext-auth-refused',not probe(dict(action='verify',user='ghost-somanos',plaintext=True))['ok'])
check('anonymous-relay-refused',not probe(dict(action='send',sender='contact@somanos.com'))['ok'])
after=json.loads((B/'service/durable/registry/public/current.json').read_text());check('receiving-mailbox-and-alias-identities-preserved',before['mailboxes']==after['mailboxes'] and before['aliases']==after['aliases'])
check('no-fictitious-mailbox-created',len(after['mailboxes'])==11 and not any(b['address'].endswith('@somanos.com') for b in after['mailboxes']))
value=status();check('sqlite-native-projection-supervision-coherent',value['data']['schema_version']==2 and value['desired_revision']==value['applied_revision']==value['data']['native_generation'] and value['data']['pending_operation'] is None)
report['status']='PASS_INITIAL_INTEGRATED_ADMINISTRATION';save('administration.json',report)
