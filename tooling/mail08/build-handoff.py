#!/usr/bin/env python3
"""Deterministic source delivery, not a publisher, installer or approval issuer."""
import argparse,gzip,hashlib,io,json,os,pathlib,subprocess,tarfile
os.umask(0o077)
p=argparse.ArgumentParser();p.add_argument('--producer',required=True);p.add_argument('--producer-revision',required=True);p.add_argument('--sdk-archive',required=True);p.add_argument('--output',required=True);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[2];producer=pathlib.Path(a.producer).resolve()
def git(directory,*args):return subprocess.check_output(['git','-C',str(directory),*args])
source=git(root,'rev-parse','HEAD').decode().strip();target=git(producer,'rev-parse',a.producer_revision+'^{commit}').decode().strip();sdk_source='f77b1791c97727a3c8dcaa805107df60d3d98b65';tested='022e4903f56bf96ce6bd7cc06025f474b0526710';transport_source='4a348886a2d283fbf0b590a5408298d98c0bd2ab'
receipt=json.loads(git(producer,'show',target+':profiles/mail/infra-source-lock.json'));sdk=pathlib.Path(a.sdk_archive).read_bytes();assert hashlib.sha256(sdk).hexdigest()==receipt['sha256'] and receipt['revision']==sdk_source
tested_files=set(git(producer,'ls-tree','-r','--name-only',tested,'profiles/mail').decode().splitlines());delivered_files=set(git(producer,'ls-tree','-r','--name-only',target,'profiles/mail').decode().splitlines())
assert delivered_files==tested_files|{'profiles/mail/create-mailbox'},'UNTESTED_PRODUCER_RUNTIME'
for path in tested_files:assert git(producer,'show',target+':'+path)==git(producer,'show',tested+':'+path),'UNTESTED_PRODUCER_RUNTIME'
wrapper_source='b87a10eedffb2e80f82175d5aed3dff6bbc95360';assert git(producer,'show',target+':profiles/mail/create-mailbox')==git(producer,'show',wrapper_source+':profiles/mail/create-mailbox')
with tarfile.open(fileobj=io.BytesIO(sdk)) as t:
 files={}
 for member in t:
  assert member.isfile() and member.name.startswith('package/') and '..' not in pathlib.PurePosixPath(member.name).parts
  name=member.name[len('package/'):];assert name not in files;files[name]=hashlib.sha256(t.extractfile(member).read()).hexdigest()
assert files==receipt['files'] and len(files)==58
for name in files:assert git(root,'show',source+':'+name)==git(root,'show',sdk_source+':'+name),'UNTESTED_SDK_SOURCE'
qualification=json.loads(git(root,'show',source+':docs/mail-08/evidence/public-qualification.json'));assert qualification['verdict']=='MAIL_08_MULTIDOMAIN_SMTP_CANDIDATE_QUALIFIED' and qualification['production_modified'] is False and qualification['internet_email_count']==0
items={}
def put(name,data,mode=0o644):
 assert name not in items and not pathlib.PurePosixPath(name).is_absolute() and '..' not in pathlib.PurePosixPath(name).parts;items[name]=(data,mode)
def scoped_archive(directory,revision,paths):
 raw=git(directory,'archive','--format=tar',revision,*paths)
 with tarfile.open(fileobj=io.BytesIO(raw)) as t:
  for member in t:assert member.isdir() or member.isfile(),'UNSAFE_SOURCE_MEMBER'
 return gzip.compress(raw,mtime=0)
producer_paths=['profiles/mail','bin/drumee-ctl','config/render.mjs','config/drumee.schema.json','config/drumee.mail.schema.json','config/drumee.mail.example.json','tests/mail','LICENSE','docs/mail-08','docs/mail-07c/create-mailbox.md']
put('producer-source.tar.gz',scoped_archive(producer,target,producer_paths))
put('sdk/drumee-infra-layer-0.1.0-alpha.8-mail08.2.tgz',sdk)
transport=['connector.py','loopback.cjs','vpn.py','client.example.json','server.example.json','ghost-smtp-client.service','ghost-smtp-server.service','compose.smtp.json']
for name in transport:
 path='deployment/blog01ir/'+name;data=git(root,'show',source+':'+path);assert data==git(root,'show',transport_source+':'+path);put('transport/'+name,data,0o755 if name.endswith('.py') else 0o644)
put('transport/rollback-vpn.py',git(root,'show',transport_source+':deployment/vpn/vpn.py'),0o755)
for directory in ['docs/mail-08','tooling/mail08']:
 for path in git(root,'ls-tree','-r','--name-only',source,directory).decode().splitlines():
  if path.endswith(('.md','.json','.py','.cjs')):put('qualification/'+path,git(root,'show',source+':'+path))
put('LICENSE',git(root,'show',source+':LICENSE'))
readme='''MAIL-08 isolated qualified candidate. No production authorization is included.
Read qualification/docs/mail-08/MAIL-08-Qualification.md and the production runbook.
The producer source distribution supports only the explicit MAIL profile. Retain the
original installed program/SDK and authority; acquire the complete new SDK into a
fresh immutable program release. Never overlay the old SDK or reset SQLite.
Transport files are unchanged received examples, not an approved production plan.
Do not install the earlier standalone provider prototype. No installation runs
automatically. All private keys/credentials/DNS values are provisioned separately
only after exact reception and explicit production approval.
''';put('RECEIVE.txt',readme.encode())
inventory={name:{'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'mode':oct(mode)} for name,(data,mode) in sorted(items.items())}
manifest={'contract':'drumee.mail08-candidate/1','verdict':qualification['verdict'],'qualification_source':source,'sdk_source':sdk_source,'producer_source':target,'producer_tested_source':tested,'producer_preserved_wrapper_source':wrapper_source,'producer_runtime_tree':git(producer,'rev-parse',target+':profiles/mail').decode().strip(),'transport_source':transport_source,'sdk_archive_sha256':receipt['sha256'],'sdk_members':58,'published':False,'production_installed':False,'administrative_approval_issued':False,'files':inventory}
put('candidate.json',(json.dumps(manifest,indent=2)+'\n').encode())
buffer=io.BytesIO()
with tarfile.open(fileobj=buffer,mode='w',format=tarfile.PAX_FORMAT) as t:
 for name,(data,mode) in sorted(items.items()):
  member=tarfile.TarInfo('mail08-candidate/'+name);member.size=len(data);member.mode=mode;member.mtime=0;member.uid=member.gid=0;member.uname=member.gname='';t.addfile(member,io.BytesIO(data))
archive=gzip.compress(buffer.getvalue(),mtime=0);out=pathlib.Path(a.output).resolve();out.mkdir(mode=0o700,parents=True,exist_ok=True);name='mail08-candidate-'+source[:12]+'.tar.gz';(out/name).write_bytes(archive)
manifest['archive']={'file':name,'sha256':hashlib.sha256(archive).hexdigest(),'bytes':len(archive)};(out/'delivery.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({k:v for k,v in manifest.items() if k!='files'}))
