#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Verify actual off-host ciphertext and delegate selective restore to owned VM."""
import datetime,hashlib,io,json,os,pathlib,shlex,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/production-observer-20261228-01'
B=pathlib.Path.home()/'backups/infra-layer/mail-production';W=R/'work';W.mkdir(mode=0o700,exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def run(a,**kw):return subprocess.run(a,capture_output=True,check=True,timeout=600,**kw).stdout
receipt=json.loads((B/'last-success.json').read_text());assert receipt['file']=='20261228T141253Z-549df09d54b749f58bc47878c7ae3a66.gpg' and receipt['sha256']=='602c94b5c23c04ebeb073c46160204ebfca21ffced5300c1c11c3d05796eb51f';cipher=B/receipt['file'];assert sha(cipher.read_bytes())==receipt['sha256'] and cipher.stat().st_size==receipt['bytes']
plain=run(['gpg','--homedir',str(B/'gnupg'),'--batch','--decrypt',str(cipher)])
with tarfile.open(fileobj=io.BytesIO(plain)) as a:
 members=a.getmembers();assert all(m.isfile() and pathlib.PurePosixPath(m.name).name==m.name for m in members);files={m.name:a.extractfile(m).read() for m in members}
manifest=json.loads(files.pop('manifest.json'));assert set(files)==set(manifest['files']) and all(sha(b)==manifest['files'][n] for n,b in files.items())
candidates=[];verified=0
for ident in manifest['mailbox_snapshots']:
 b=files[ident+'.tar.gz']
 with tarfile.open(fileobj=io.BytesIO(b)) as a:
  meta=json.loads(a.extractfile('metadata/'+ident+'.json').read());assert meta['phase']=='complete';count=0
  for n,x in meta['files'].items():
   assert sha(a.extractfile('data/'+ident+'/'+n).read())==x['sha256'];verified+=1
   if '/cur/' in '/'+n or '/new/' in '/'+n:count+=1
  candidates.append((count,ident,b))
count,ident,selected=max(candidates);assert count>0
transfer={'selected_id':ident,'selected_sha256':sha(selected),'ciphertext_sha256':receipt['sha256']}
vm=json.loads(run(['docker','inspect','mail07cr-identity-vm']))[0];assert vm['Config']['Labels']['org.drumee.qualification']=='mail07cr' and vm['NetworkSettings']['Networks']=={} and not vm['HostConfig'].get('PortBindings')
prefix=['docker','exec','-i','-u','0','mail07cr-identity-vm','ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-p','2222','lab@127.0.0.1']
def guest(a,**kw):return run(prefix+[shlex.join(list(map(str,a)))],**kw)
tool='/opt/mail07cr-src/tooling/artifacts.py';G='/root/artifacts/infra-layer/MAIL-07C-R/production-restore-20261228-01'
assert guest(['sha256sum',tool]).decode().split()[0]=='9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76'
exists=subprocess.run(prefix+[shlex.join(['sudo','test','-f',G+'/artifact-manifest.json'])],capture_output=True).returncode==0
if not exists:guest(['sudo','python3',tool,'init','infra-layer','MAIL-07C-R','production-restore-20261228-01'])
guest(['sudo','python3',tool,'update','infra-layer','MAIL-07C-R','production-restore-20261228-01','--pinned','yes']);guest(['sudo','mkdir','-p','-m','0700',G+'/work'])
for name,b in [('work/selected.tar.gz',selected),('work/transfer.json',json.dumps(transfer).encode()),('restore.py',(R/'restore-guest.py').read_bytes())]:guest(['sudo','sh','-c','umask 077; cat > '+shlex.quote(G+'/'+name)],input=b)
try:
 output=guest(['sudo','python3',tool,'exec','infra-layer','MAIL-07C-R','production-restore-20261228-01','--','python3','-I','-B',G+'/restore.py']);(R/'evidence/guest-restore-command.stdout').write_bytes(output)
finally:
 # Mirror required guest evidence to persistent testbox storage, with no reboot.
 mirror=guest(['sudo','tar','-C',G,'-czf','-','artifact-manifest.json','checksums.json','events.jsonl','evidence']);(R/'evidence/production-restore-guest-evidence.tar.gz').write_bytes(mirror)
actual=json.loads(guest(['sudo','cat',G+'/evidence/selective-restore.json']));result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'receipt':receipt,'all_inner_hashes_pass':True,'snapshots_verified':len(candidates),'files_verified':verified,'selective_restore':actual,'private_key_exported':False,'plaintext_configuration_not_deployed':True}
(R/'evidence/production-backup-integrity-and-restore.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
