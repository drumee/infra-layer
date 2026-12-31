#!/usr/bin/env python3
"""Authenticated orchestration of the owned disconnected MAIL qualification VM."""
import datetime,hashlib,json,os,pathlib,re,shlex,subprocess,sys
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/MAIL-08/candidate-20261230-01';G='/home/lab/artifacts/infra-layer/MAIL-08/candidate-20261230-01'
assert os.uname().nodename=='testbox' and R.is_dir()
P=['sudo','-n','docker'];vm='mail07cr-identity-vm'
state=json.loads(subprocess.check_output(P+['inspect',vm]))[0]
assert state['Config']['Labels']['org.drumee.qualification']=='mail07cr' and not state['HostConfig'].get('PortBindings')
prefix=P+['exec','-i','-u','0',vm,'ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-p','2222','lab@127.0.0.1']
def guest(args,**kw):
 p=subprocess.run(prefix+[shlex.join(list(map(str,args)))],capture_output=True,timeout=1800,**kw)
 if p.returncode:
  (R/'evidence'/('driver-child-'+datetime.datetime.now().strftime('%Y%m%dT%H%M%SZ')+'.log')).write_bytes(p.stdout+p.stderr)
  raise subprocess.CalledProcessError(p.returncode,args,p.stdout,p.stderr)
 return p.stdout
assert guest(['cat','/var/lib/cloud/data/instance-id']).strip()==b'mail07cr-isolated-20261228'
action=sys.argv[1]
if action=='harness':
 for f in (R/'inputs').iterdir():
  if f.name.startswith('lab-') and f.suffix=='.py' or f.name in ['mail08-probe.py','custodian.asc']:
   f.chmod(0o600);guest(['sh','-c','umask 077; cat > '+G+'/work/harness/'+f.name],input=f.read_bytes())
elif action=='custodian':
 home=R/'work/custodian';home.mkdir(mode=0o700)
 subprocess.run(['gpg','--homedir',str(home),'--batch','--pinentry-mode','loopback','--passphrase','','--quick-generate-key','MAIL08 isolated backup custodian','rsa2048','encr','1d'],check=True,capture_output=True)
 public=subprocess.check_output(['gpg','--homedir',str(home),'--armor','--export'])
 (R/'inputs/custodian.asc').write_bytes(public)
elif action in ['images','images-debian']:
 references=['ghost:6.85.1-bookworm@sha256:ed828750b117c82aa6d35fcb65e8581df2ac68a1820bc4cd10a0d81df1449295','mysql:8.4@sha256:40cbe63f35f4ebcf8261d4bf3eceabce8a7d0043fef38b36315206a0c91a60ea'] if action=='images' else ['mysql:8.0.44-debian']
 selected=json.loads(subprocess.check_output(P+['image','inspect',*references]));assert len(selected)==len(references)
 ids=[image['Id'] for image in selected];target=R/'work'/('ghost-mysql-images.tar' if action=='images' else 'mysql-debian-image.tar');assert not target.exists()
 subprocess.run(P+['save','--output',str(target),*ids],check=True,capture_output=True);subprocess.run(['sudo','-n','chown',str(os.getuid())+':'+str(os.getgid()),str(target)],check=True);target.chmod(0o600)
 with target.open('rb') as stream:
  result=subprocess.run(prefix+[shlex.join(['sudo','-n','docker','load'])],stdin=stream,capture_output=True,timeout=1800);assert result.returncode==0
 name='application-images.json' if action=='images' else 'mysql-debian-image.json'
 record=json.dumps({'references':references,'image_ids':ids,'repo_digests':[x.get('RepoDigests') for x in selected],'no_production_change':True});(R/'evidence'/name).write_text(record)
 guest(['sh','-c','umask 077; cat > '+G+'/inputs/'+name],input=record.encode())
elif action=='baseline':
 target=G+'/work/legacy-producer-release'
 guest(['sh','-c','umask 077; git clone -q --no-hardlinks --no-checkout '+G+'/work/producer-release-02 '+target+' && git -C '+target+' checkout -q --detach b59220b9bac5e2f0ea6e465c05b64c7446087f59'])
 code="import hashlib,json,os,pathlib,shutil;os.umask(0o077);g=pathlib.Path("+repr(G)+");p=pathlib.Path('/home/lab/debian/profiles/mail');lock=json.loads((p/'infra-source-lock.json').read_text());d=g/'work/legacy-producer-release/profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer';d.mkdir(parents=True,mode=0o700);assert len(lock['files'])==58\nfor n,h in lock['files'].items():\n s=p/'.cache/consumer/node_modules/@drumee/infra-layer'/n;assert hashlib.sha256(s.read_bytes()).hexdigest()==h;t=d/n;t.parent.mkdir(parents=True,exist_ok=True,mode=0o700);shutil.copy2(s,t)\n(g/'work/legacy-producer-release/profiles/mail/.cache/consumer/package.json').write_text('{}')\n"
 guest(['python3','-B','-c',code])
 guest(['node','-e',"const p=process.argv[1];require(p+'/consumer.cjs').verify(p+'/.cache/consumer/node_modules/@drumee/infra-layer',require(p+'/infra-source-lock.json'));console.log('58_BASELINE_MEMBERS_VERIFIED')",target+'/profiles/mail'])
 receipt=json.dumps({'directory':'legacy-producer-release','source':'b59220b9bac5e2f0ea6e465c05b64c7446087f59','sdk_snapshot':'f2d6f5dc2536f8a9c5079a64f4322d948443adf3','members_verified':58,'archive_reacquisition_claimed':False})
 guest(['sh','-c','umask 077; cat > '+G+'/inputs/legacy-active.json'],input=receipt.encode());(R/'evidence/legacy-active.json').write_text(receipt)
elif action=='stage-release':
 name,bundle=sys.argv[2:4]
 assert re.fullmatch('producer-release-[0-9]{2}',name) and re.fullmatch('producer-candidate-[0-9]{2}\\.bundle',bundle)
 data=(R/'inputs'/bundle).read_bytes();guest(['sh','-c','umask 077; cat > '+G+'/inputs/'+bundle],input=data)
 guest(['sh','-c','umask 077; git clone -q --branch feat/mail-08-multidomain '+G+'/inputs/'+bundle+' '+G+'/work/'+name])
 lock=json.loads(guest(['cat',G+'/work/'+name+'/profiles/mail/infra-source-lock.json']));version=lock['delivery']['sdk_version'];assert re.fullmatch(r'0\.1\.0-alpha\.8-mail08\.[0-9]+',version)
 archive='drumee-infra-layer-'+version+'.tgz';guest(['sh','-c','umask 077; cat > '+G+'/inputs/'+archive],input=(R/'inputs'/archive).read_bytes())
 output=guest(['node',G+'/work/'+name+'/profiles/mail/acquire.cjs',G+'/inputs/'+archive]);(R/'evidence'/('sdk-acquisition-'+name+'.log')).write_bytes(output)
 revision=guest(['git','-C',G+'/work/'+name,'rev-parse','HEAD']).decode().strip()
 receipt=json.dumps({'directory':name,'producer_source':revision,'bundle_sha256':hashlib.sha256(data).hexdigest()})
 guest(['sh','-c','umask 077; cat > '+G+'/inputs/producer-active.json'],input=receipt.encode());(R/'evidence/producer-active.json').write_text(receipt)
 print(output.decode())
elif action=='stage':
 guest(['mkdir','-p','-m','0700',G+'/inputs',G+'/evidence',G+'/work'])
 for name in ['producer-candidate-01.tar.gz','legacy-producer-b59220b.tar.gz','infra-source-70a985f.tar.gz','drumee-infra-layer-0.1.0-alpha.8-mail08.1.tgz']:
  guest(['sh','-c','umask 077; cat > '+G+'/inputs/'+name],input=(R/'inputs'/name).read_bytes())
 for folder,archive in [('producer-release-01','producer-candidate-01.tar.gz'),('legacy-producer','legacy-producer-b59220b.tar.gz'),('infra','infra-source-70a985f.tar.gz')]:
  guest(['mkdir','-m','0700',G+'/work/'+folder]);guest(['tar','-xzf',G+'/inputs/'+archive,'-C',G+'/work/'+folder])
 # Clone only the complete known qualified SDK snapshot, with the original lock.
 code="import hashlib,json,pathlib,shutil;g=pathlib.Path("+repr(G)+");p=pathlib.Path('/home/lab/debian/profiles/mail');lock=json.loads((p/'infra-source-lock.json').read_text());d=g/'work/legacy-producer/profiles/mail/.cache/consumer/node_modules/@drumee/infra-layer';d.mkdir(parents=True,mode=0o700);assert len(lock['files'])==58\nfor n,h in lock['files'].items():\n s=p/'.cache/consumer/node_modules/@drumee/infra-layer'/n;assert hashlib.sha256(s.read_bytes()).hexdigest()==h;t=d/n;t.parent.mkdir(parents=True,exist_ok=True,mode=0o700);shutil.copyfile(s,t)\n(g/'work/legacy-producer/profiles/mail/.cache/consumer/package.json').write_text('{}')\n"
 guest(['python3','-B','-c',code])
 output=guest(['node',G+'/work/producer-release-01/profiles/mail/acquire.cjs',G+'/inputs/drumee-infra-layer-0.1.0-alpha.8-mail08.1.tgz']);(R/'evidence/sdk-acquisition-01.log').write_bytes(output)
 print(output.decode())
elif action in ['unit','profile','bootstrap','admin','backup','restore','security','daily','faults','network','isolation','ghost','rollback','postflight','cleanup','candidate']:
 if action in ['unit','profile']:
  active=json.loads(guest(['cat',G+'/inputs/producer-active.json']));assert re.fullmatch('producer-release-[0-9]{2}',active['directory']);args=['bash',G+'/work/'+active['directory']+'/tests/run-all.sh'] if action=='unit' else ['node','--test',G+'/work/'+active['directory']+'/tests/mail/profile.cjs']
 else:
  extra=sys.argv[2:];assert not extra or action=='bootstrap' and extra in [['--resume-unformatted'],['--resume-preparation']] or action=='admin' and extra in [['--baseline'],['--verify-existing']] or action in ['backup','restore'] and extra==['--historical'] or action=='restore' and extra==['--historical','--resume-alias-refusal'] or action=='security' and extra==['--resume-quota'] or action=='network' and extra==['--resume-firewall'] or action=='ghost' and extra==['--mysql-debian'] or action=='faults' and extra==['--concurrency-only'] or action=='backup' and extra in [['--continue-captured'],['--post-restore']]
  if action=='restore':
   name='historical' if '--historical' in extra else 'postrestore' if '--post-restore' in extra else 'multidomain';clear=R/'work'/(name+'-decrypted.tar')
   guest(['sh','-c','umask 077; cat > '+G+'/work/private/'+name+'-offserver.tar'],input=clear.read_bytes())
  if action=='candidate':
   receipt=json.loads((R/'inputs/candidate-delivery.json').read_text());name=receipt['archive']['file'];assert re.fullmatch(r'mail08-candidate-[a-f0-9]{12}\.tar\.gz',name)
   for file in ['candidate-delivery.json',name]:guest(['sh','-c','umask 077; cat > '+G+'/inputs/'+file],input=(R/'inputs'/file).read_bytes())
  args=(['sudo','-n'] if action in ['network','isolation','cleanup'] else [])+['python3','-B',G+'/work/harness/lab-'+action+'.py',*extra]
 try:
  output=guest(args);(R/'evidence'/(action+'-'+datetime.datetime.now().strftime('%Y%m%dT%H%M%SZ')+'.log')).write_bytes(output);print(output.decode()[-6000:])
  if action=='backup':
   name='historical' if '--historical' in extra else 'postrestore' if '--post-restore' in extra else 'multidomain'
   data=guest(['cat',G+'/work/private/'+name+'.tar.gpg']);cipher=R/'work'/(name+'.tar.gpg');cipher.write_bytes(data);cipher.chmod(0o600)
   clear=R/'work'/(name+'-decrypted.tar')
   subprocess.run(['gpg','--homedir',str(R/'work/custodian'),'--batch','--output',str(clear),'--decrypt',str(cipher)],check=True,capture_output=True)
   import tarfile
   with tarfile.open(clear) as archive:
    manifest=json.load(archive.extractfile('manifest.json'));payload=archive.extractfile('payload.tar').read()
    assert hashlib.sha256(payload).hexdigest()==manifest['archive_sha256']
   receipt=json.dumps({'backup':name,'ciphertext_sha256':hashlib.sha256(data).hexdigest(),'off_server_copy_verified':True,'custodian_decryption_verified':True,'payload_integrity_verified':True,'restoration_qualified':False,'production_modified':False})
   (R/'evidence'/(name+'-backup.json')).write_text(receipt)
   guest(['sh','-c','umask 077; cat > '+G+'/evidence/'+name+'-backup.json'],input=receipt.encode())
  if action=='cleanup':
   data=guest(['cat',G+'/work/private/network-runtime.tar.gpg']);target=R/'work/network-runtime.tar.gpg';target.write_bytes(data);target.chmod(0o600)
   result=subprocess.run(['gpg','--homedir',str(R/'work/custodian'),'--batch','--decrypt',str(target)],capture_output=True,check=True)
   import io,tarfile
   with tarfile.open(fileobj=io.BytesIO(result.stdout)) as archive:assert any(member.name.endswith('private.key') for member in archive)
   (R/'evidence/network-private-retention.json').write_text(json.dumps({'encrypted_sha256':hashlib.sha256(data).hexdigest(),'off_vm_decryption_verified':True,'private_keys_versioned':False}))
  if action=='candidate':(R/'evidence/candidate-reception.json').write_bytes(guest(['cat',G+'/evidence/candidate-reception.json']))
 except subprocess.CalledProcessError as e:
  p=R/'evidence'/(action+'-failure-'+datetime.datetime.now().strftime('%Y%m%dT%H%M%SZ')+'.log');p.write_bytes(e.stdout+e.stderr);print((e.stdout+e.stderr).decode()[-6000:]);raise
 finally:
  data=guest(['tar','-czf','-','-C',G,'evidence']);(R/'evidence'/(action+'-guest-evidence.tar.gz')).write_bytes(data)
else:raise ValueError('action')
print(json.dumps({'action':action,'production_modified':False,'old_vm_preserved':True}))
