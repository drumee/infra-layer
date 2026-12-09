#!/usr/bin/python3
import pathlib,subprocess,json,uuid,os,datetime,hashlib
os.umask(0o077)
if subprocess.run(['systemctl','is-active','--quiet','infra-mail-pilot.service']).returncode:raise SystemExit(0)
root=pathlib.Path('/srv/infra-mail-pilot/service');out=pathlib.Path('/srv/infra-mail-pilot-backups/exports');out.mkdir(mode=0o700,exist_ok=True)
revision=json.loads((root/'durable/operator-state/prepared.json').read_text())['revision']
args=['node','/opt/infra-mail-pilot/debian/profiles/mail/operator.js','mail','backup-mailbox','test@pilot.oxymot.fr','--if-revision',revision,'--request-id',str(uuid.uuid4()),'--execute','--config','/srv/infra-mail-pilot/config.json','--json']
x=subprocess.run(args,capture_output=True,text=True,timeout=300)
if x.returncode:raise RuntimeError('Native mailbox backup failed: '+x.stdout[-1000:])
v=json.loads(x.stdout);assert v['ok'] and v['data']['complete'];ident=v['data']['id'];uuid.UUID(ident)
archive=out/(ident+'.tar.gz');temporary=out/(ident+'.partial')
with temporary.open('xb') as f:
 os.chmod(temporary,0o600)
 x=subprocess.run(['sudo','-n','tar','--format=pax','--numeric-owner','--acls','--xattrs','-C','/srv/infra-mail-pilot-backups/selective-infra-mail-pilot','-czf','-','owner.json','metadata/'+ident+'.json','data/'+ident],stdout=f,stderr=subprocess.PIPE,timeout=180)
 assert x.returncode==0,x.stderr.decode();f.flush();os.fsync(f.fileno())
os.replace(temporary,archive)
h=hashlib.sha256()
with archive.open('rb') as f:
 for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'backup_id':ident,'coherent_snapshot':True,'archive_sha256':h.hexdigest(),'bytes':archive.stat().st_size,'offhost_export':'PENDING_PULL'}
p=out/(ident+'.json');p.write_text(json.dumps(receipt,indent=2));p.chmod(0o600)
print(json.dumps(receipt))
