#!/usr/bin/python3
"""Native mailbox snapshots, locked configuration export and public-key sealing."""
import datetime,fcntl,hashlib,json,os,pathlib,sqlite3,subprocess,sys,uuid
os.umask(0o077)
BASE=pathlib.Path('/srv/infra-mail-pilot')
ROOT=BASE/'service'
BACK=pathlib.Path('/srv/infra-mail-pilot-backups')
EXPORT=BACK/'production-exports'
CLI=['node','/opt/infra-mail-pilot/debian/profiles/mail/operator.js']
CFG=['--config',str(BASE/'config.json'),'--json']
def call(args,**kw):
 p=subprocess.run(args,capture_output=True,timeout=600,**kw)
 if p.returncode:raise RuntimeError('backup command failed: '+args[0])
 return p.stdout
def ctl(args):
 v=json.loads(call(CLI+args+CFG))
 if not v.get('ok'):raise RuntimeError('native backup refused')
 return v
if subprocess.run(['systemctl','is-active','--quiet','infra-mail-pilot.service']).returncode:
 raise SystemExit('mail service is inactive; backup not claimed')
EXPORT.mkdir(mode=0o700,exist_ok=True)
lock=open(BACK/'production-backup.lock','a');fcntl.flock(lock,fcntl.LOCK_EX)
run=EXPORT/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex)
run.mkdir(mode=0o700)
initial=ctl(['mail','mailbox','list']);assert initial['data']['next_cursor'] is None
ids=[]
for box in initial['data']['items']:
 if box['deleted']:continue
 rev=json.loads((ROOT/'durable/operator-state/prepared.json').read_text())['revision']
 v=ctl(['mail','backup-mailbox',box['address'],'--if-revision',rev,'--request-id',str(uuid.uuid4()),'--execute'])['data']
 assert v['complete'];ident=str(uuid.UUID(v['id']));ids.append(ident)
 with (run/(ident+'.tar.gz')).open('xb') as out:
  x=subprocess.run(['sudo','-n','tar','--format=pax','--numeric-owner','--acls','--xattrs','-C',str(BACK/'selective-infra-mail-pilot'),'-czf','-','owner.json','metadata/'+ident+'.json','data/'+ident],stdout=out,stderr=subprocess.PIPE,timeout=600)
  assert x.returncode==0;out.flush();os.fsync(out.fileno())
sys.path.insert(0,'/opt/infra-mail-pilot/debian/profiles/mail/admin')
from storage import service_lock
with service_lock(ROOT,timeout=30):
 final=json.loads((ROOT/'durable/registry/public/current.json').read_text())
 assert final['generation']==initial['applied_revision'],'administration changed; no export promoted'
 config=json.loads((BASE/'config.json').read_text())
 sources={str(BASE/'config.json'),str(BASE/'registry.json'),str(BASE/'secrets/verifiers.json'),config['professional_activation']['file']}
 sources.update(s['file'] for s in config['secret_sources'])
 sources.add(str(BASE/'secrets'))
 sources.update([str(ROOT/'durable/registry'),str(ROOT/'candidates'),'/opt/infra-mail-pilot/debian','/etc/systemd/system/infra-mail-pilot.service','/etc/systemd/system/infra-mail-pilot-firewall.service','/etc/systemd/system/infra-mail-pilot-backup.service','/etc/systemd/system/infra-mail-pilot-backup.timer','/usr/local/sbin/infra-mail-pilot-backup','/usr/local/sbin/infra-mail-pilot-tls-deploy'])
 for optional in ['/etc/infra-mail-production','/etc/infra-mail-pilot','/etc/nginx/sites-enabled/infra-mail-production-acme.conf','/etc/nginx/sites-enabled/zz-infra-mail-production-tls.conf','/etc/systemd/system/infra-mail-oxymot-private.socket','/etc/systemd/system/infra-mail-oxymot-private.service','/usr/local/sbin/infra-mail-pilot-firewall','/usr/local/sbin/infra-mail-private-netns','/etc/systemd/system/infra-mail-private-client.service','/srv/oxy-form/deployment/durable/operator-state/mail07c']:
  if subprocess.run(['sudo','-n','test','-e',optional],capture_output=True,timeout=10).returncode == 0:sources.add(optional)
 db=ROOT/'durable/operator-state/admin/registry.sqlite3'
 with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as src,sqlite3.connect(run/'registry.sqlite3') as dst:src.backup(dst)
 (run/'prepared.json').write_bytes((ROOT/'durable/operator-state/prepared.json').read_bytes())
 with (run/'configuration.tar.gz').open('xb') as out:
  x=subprocess.run(['sudo','-n','tar','--format=pax','--numeric-owner','--acls','--xattrs','-czf','-',*sorted(sources)],stdout=out,stderr=subprocess.PIPE,timeout=600)
  assert x.returncode==0;out.flush();os.fsync(out.fileno())
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
manifest={'contract':'drumee.mail-production-backup/1','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'mailbox_snapshots':ids,'files':{p.name:digest(p) for p in run.iterdir() if p.is_file()},'recipient_fingerprint':'CF777E3628BC12F55FC92EB7133B9622DE159C08','retention_days':30,'automatic_deletion':False}
(run/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
plain=run/'bundle.tar'
call(['tar','-C',str(run),'-cf',str(plain),*sorted(manifest['files']),'manifest.json'])
partial=EXPORT/(run.name+'.gpg.partial');sealed=EXPORT/(run.name+'.gpg')
call(['gpg','--homedir',str(BACK/'gnupg-public'),'--batch','--yes','--trust-model','always','--recipient',manifest['recipient_fingerprint'],'--output',str(partial),'--encrypt',str(plain)])
with partial.open('rb') as f:os.fsync(f.fileno())
os.replace(partial,sealed)
receipt={'contract':'drumee.mail-production-export/1','file':sealed.name,'sha256':digest(sealed),'bytes':sealed.stat().st_size,'mailboxes':len(ids),'at':manifest['at']}
receipt_file=EXPORT/(run.name+'.json');receipt_file.write_text(json.dumps(receipt,indent=2)+'\n')
tmp=EXPORT/'latest.json.partial';tmp.write_text(json.dumps(receipt));os.replace(tmp,EXPORT/'latest.json')
print(json.dumps(receipt))
