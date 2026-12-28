#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""R5A stage verified code/preimages and generate a plan; NEVER mint/apply a grant."""
import base64,datetime,hashlib,io,json,os,pathlib,re,shutil,stat,subprocess,sys,tarfile,uuid
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01');assert os.getuid()==0 and os.uname().nodename=='oxymot-fr'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def write(n,v):
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True,mode=0o700);p.write_bytes(v if isinstance(v,bytes) else json.dumps(v,indent=2).encode()+b'\n');p.chmod(0o600)
def run(a,**kw):
 p=subprocess.run(list(map(str,a)),capture_output=True,timeout=120,**kw)
 if p.returncode:write('evidence/plan-command-error.log',p.stdout+p.stderr);raise RuntimeError('PLAN_PREPARATION_COMMAND_FAILED')
 return p
baseline=json.loads((R/'evidence/preflight.json').read_text());assert not baseline['blockers'] and all(baseline['checks'].values())
archive=R/'inputs/authorized.tar.gz';assert sha(archive.read_bytes())=='71d98b6f4e2e40270bf006668317e9f9377eeb14cd1d17b79c70d9daebefadc9'
with tarfile.open(archive) as t:
 members=t.getmembers();assert all(m.isfile() and not m.issym() and not m.islnk() and m.name.startswith('host-identity-1/') and '..' not in pathlib.PurePosixPath(m.name).parts for m in members)
 payload={m.name.removeprefix('host-identity-1/'):t.extractfile(m).read() for m in members}
manifest=json.loads(payload.pop('MANIFEST.json'));assert manifest['source_revision']=='a387b41e478a0f193d8ca8393c55c93f47719a5d' and manifest['capsule_sha256']=='e64257fc37fd7765a6207171a78d73ee8ca66c8af6d5f7ccfb16ca6cfff7a083';assert set(payload)==set(manifest['files']) and all(sha(b)==manifest['files'][n] for n,b in payload.items())
release=pathlib.Path('/opt/infra-host-identity/releases/a387b41e478a-e64257fc37fd')
for p in [release.parent.parent,release.parent]:
 if not p.exists():p.mkdir(mode=0o755)
 p.chmod(0o755)
 assert not p.is_symlink() and p.stat().st_uid==0 and not p.stat().st_mode&0o022
if release.exists():
 assert {str(p.relative_to(release)) for p in release.rglob('*') if p.is_file()}==set(payload)|{'MANIFEST.json'}
 assert all(sha((release/n).read_bytes())==manifest['files'][n] for n in payload)
else:
 release.mkdir(mode=0o755)
 for n,b in payload.items():
  p=release/n;p.parent.mkdir(mode=0o755,parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
 (release/'MANIFEST.json').write_bytes(json.dumps(manifest,sort_keys=True,indent=2).encode()+b'\n');(release/'MANIFEST.json').chmod(0o644)
# Code must be traversable by the deployment UID for the read-only legacy reader.
for p in [release,*[p for p in release.rglob('*') if p.is_dir()]]:
 assert not p.is_symlink() and p.stat().st_uid==0;p.chmod(0o755)
assert {p.name for p in (release/'runtime').iterdir()}=={'engine.py','cli.py','legacy-preflight.js','mail_professional_v1.py'}
for n,h in manifest['files'].items():assert sha((release/n).read_bytes())==h and (release/n).stat().st_uid==0 and not (release/n).stat().st_mode&0o022
sys.dont_write_bytecode=True;sys.path.insert(0,str(release/'runtime'));import engine as E
assert E.capsule_hash()==manifest['capsule_sha256']
state=pathlib.Path('/var/lib/drumee-host-identity')
if not state.exists():state.mkdir(mode=0o700)
assert state.resolve()==state and state.stat().st_uid==0 and stat.S_IMODE(state.stat().st_mode)==0o700 and not list(state.iterdir())
mount=json.loads(run(['findmnt','-J','-T',state,'-o','UUID,FSTYPE,OPTIONS']).stdout)['filesystems'][0];assert mount['fstype']=='ext4' and 'ro' not in mount['options'].split(',')
probe=state/'.r5a-write-probe';fd=os.open(probe,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,b'R5A journal storage probe\n');os.fsync(fd);os.close(fd);assert probe.read_bytes()==b'R5A journal storage probe\n';probe.unlink();E.fsync_dir(state)
profile={'contract':'drumee.host-identity-profile/1','adapter':'mail-professional-v1','id':'oxymot-mail-host','configuration':'/srv/infra-mail-pilot/config.json','producer':'/opt/infra-mail-pilot/debian/profiles/mail','state':str(state),'uid':1000,'gid':1000,'hostname_file':'/etc/hostname','hosts_file':'/etc/hosts','cloud_dropin':'/etc/cloud/cloud.cfg.d/99-drumee-host-identity.cfg'}
profilepath=R/'work/production-profile.json'
if profilepath.exists():assert profilepath.read_bytes()==canon(profile)+b'\n' and stat.S_IMODE(profilepath.stat().st_mode)==0o400
else:E.atomic(profilepath,canon(profile)+b'\n',mode=0o400)
write('evidence/production-profile.snapshot.json',profilepath.read_bytes())
planpath=R/'production-plan.json'
if planpath.exists():
 plan=json.loads(planpath.read_bytes());request=plan['operation_id'];assert plan['profile']==profile and plan['capsule_sha256']==manifest['capsule_sha256'];E.Migration(plan)._check_stable();E.Migration(plan)._verify_original()
else:
 request=str(uuid.uuid4());p=run(['python3','-I','-B',release/'runtime/cli.py','plan','--profile',profilepath,'--target','oxymot-fr','--request-id',request,'--out',planpath]);write('evidence/plan-command.json',p.stdout);plan=json.loads(planpath.read_bytes())
assert plan['capsule_sha256']==manifest['capsule_sha256'] and plan['from']=='vps-c5f4cd75' and plan['to']==plan['initial_hostname']=='oxymot-fr'
# Read-only compatibility check through the unchanged legacy reader, as the real
# deployment UID. The existing refusal is evidence; no simulated hostname/bypass.
p=subprocess.run(['/usr/bin/setpriv','--reuid=1000','--regid=1000','--init-groups','/usr/bin/node',str(release/'runtime/legacy-preflight.js'),profile['producer'],profile['configuration'],request],capture_output=True,timeout=60);write('evidence/native-preflight-before.stdout',p.stdout);write('evidence/native-preflight-before.stderr',p.stderr);v=json.loads(p.stdout);assert p.returncode!=0 and v['code']=='MAIL_PROFESSIONAL_HOST_MISMATCH';write('evidence/native-preflight-before.json',v)
# Produce but do not install/run the exact approved backup error patch.
patched=R/'work/backup.patched.py';p=run(['python3','-I','-B',release/'backup-patch/mail07cr-patch-backup.py','/usr/local/sbin/infra-mail-pilot-backup',patched]);assert sha(patched.read_bytes())=='0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec'
# Scoped verified recovery preimage, NOT a mailbox/provider/application backup.
files={f['path'] for f in plan['inputs']['files'].values() if f['snapshot']['exists']};files.update([plan['inputs']['receipt_path'],'/usr/local/sbin/infra-mail-pilot-backup','/usr/local/sbin/infra-mail-pilot-monitor'])
for unit in ['infra-mail-pilot.service','infra-mail-pilot-firewall.service','infra-mail-pilot-backup.service','infra-mail-pilot-backup.timer','infra-mail-pilot-monitor.service','infra-mail-pilot-monitor.timer','infra-mail-production-backup-alert.service']:
 p=pathlib.Path('/etc/systemd/system')/unit
 if p.is_file():files.add(str(p))
 if p.with_name(p.name+'.d').is_dir():files.update(str(x) for x in p.with_name(p.name+'.d').glob('*.conf') if x.is_file())
preimage={f:{'sha256':sha(pathlib.Path(f).read_bytes()),'uid':pathlib.Path(f).stat().st_uid,'gid':pathlib.Path(f).stat().st_gid,'mode':stat.S_IMODE(pathlib.Path(f).stat().st_mode),'xattrs':{k:base64.b64encode(os.getxattr(f,k)).decode() for k in os.listxattr(f)}} for f in sorted(files)}
backup=R/'inputs/scoped-preimage.tar.gz';run(['tar','--format=pax','--numeric-owner','--acls','--xattrs','--no-recursion','-czf',backup,*sorted(files)])
with tarfile.open(backup) as t:
 contents={m.name:t.extractfile(m).read() for m in t if m.isfile()};assert set(contents)=={f.lstrip('/') for f in files}
 for f,meta in preimage.items():assert sha(contents[f.lstrip('/')])==meta['sha256']
# Verify extraction into an independent shadow directory, never the live paths.
shadow=R/'work/preimage-verified';shadow.mkdir(mode=0o700)
with tarfile.open(backup) as t:t.extractall(shadow,filter='data')
assert all(sha((shadow/f.lstrip('/')).read_bytes())==meta['sha256'] for f,meta in preimage.items())
write('evidence/scoped-preimage.json',{'files':preimage,'archive_sha256':sha(backup.read_bytes()),'members':len(files),'extracted_hash_verification':True,'absent_original_cloud_dropin':not plan['inputs']['files']['cloud']['snapshot']['exists']})
# Only calculate proposed hashes in memory. No successor receipt or grant exists.
changes=E.Migration(plan)._newfiles();changes={n:{k:v for k,v in f.items() if k not in ['bytes','xattrs']} for n,f in changes.items()}
recep={'contract':'drumee.host-identity-reception/1','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'operation_id':request,'from':plan['from'],'to':plan['to'],'initial_hostname':plan['initial_hostname'],'plan_path':str(planpath),'plan_canonical_sha256':sha(canon(plan)),'plan_file_sha256':sha(planpath.read_bytes()),'binding_sha256':sha(canon(plan['binding'])),'capsule_sha256':manifest['capsule_sha256'],'archive_sha256':sha(archive.read_bytes()),'profile_file_sha256':sha(profilepath.read_bytes()),'scoped_preimage_sha256':sha(backup.read_bytes()),'release':str(release),'state':str(state),'state_filesystem':mount['fstype'],'state_uuid_sha256':sha(mount['uuid'].encode()),'state_writability_and_fsync_verified':True,'proposed_files':changes,'native_refusal_before':v['code'],'backup_patch_input_sha256':sha(pathlib.Path('/usr/local/sbin/infra-mail-pilot-backup').read_bytes()),'backup_patch_output_sha256':sha(patched.read_bytes()),'grant_created':False,'successor_receipt_created':False,'migration_applied':False,'wrapper_installed':False,'reboot_performed':False,'active_configuration_modified':False}
write('evidence/reception.json',recep);print(json.dumps(recep,indent=2))
