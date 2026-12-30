#!/usr/bin/env python3
"""Synthetic legacy provider on new dedicated ext4 storage; no Internet listeners."""
import base64,hashlib,json,os,pathlib,shutil,subprocess,sys
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/MAIL-08/candidate-20261230-01';S=R/'work/infra';H=R/'work/native-harness';B=R/'work/native'
assert os.getuid()==1000 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
resume='--resume-unformatted' in sys.argv
if '--resume-preparation' in sys.argv:
 assert B.is_dir() and H.is_dir() and not list((B/'service').iterdir())
 assert not subprocess.check_output(['docker','ps','-aq','--filter','label=com.docker.compose.project=mail08-authority']).strip()
 for parent in [R.parent,R,R/'work',R/'inputs',R/'evidence']:
  assert not parent.is_symlink() and parent.stat().st_uid==1000
  parent.chmod(0o700)
 old=B/'failed-preparation-01';old.mkdir(mode=0o700)
 for name in ['keys','control','witness','input.json','verifiers.json']:
  item=B/name
  if item.exists():item.rename(old/name)
 consumer=R/'work/legacy-producer-release/profiles/mail/.cache/consumer'
 env={**os.environ,'DRUMEE_ARTIFACT_RUN':str(R),'MAIL02_CONSUMER':str(consumer),'MAIL02_NODE_IMAGE':'sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36','MAIL02_RETAIN_RUNTIME':'1'}
 subprocess.run(['python3','-B',H/'test/mail-service/run.py'],env=env,check=True)
 saved=json.loads((B/'prepared.json').read_text());cfg={'distribution':{'profile':'mail'},'service':saved['plan']['spec'],'registry_file':str(B/'service/durable/registry/public/current.json'),'verifiers_file':str(B/'verifiers.json'),'secret_sources':saved['plan']['secret_sources'],'acceptance':True}
 (B/'config.json').write_text(json.dumps(cfg));(B/'config.json').chmod(0o600)
 print('PASS_RESUMED_LEGACY_BOOTSTRAP');raise SystemExit(0)
def call(a):return subprocess.check_output(list(map(str,a)),stderr=subprocess.PIPE,timeout=120)
if not resume:
 assert not B.exists() and not H.exists(),'fresh owned fixture required'
 B.mkdir(mode=0o700);H.mkdir(mode=0o700);shutil.copytree(S/'test/mail-service',H/'test/mail-service');shutil.copytree(S/'docs/mail-01',H/'docs/mail-01')
mount=B/'service';image=B/'storage-source.ext4'
if not resume:
 mount.mkdir(mode=0o700)
 with image.open('xb') as f:f.truncate(256*1024*1024)
else:
 assert set(p.name for p in B.iterdir())=={'service','storage-source.ext4'} and not list(mount.iterdir())
 assert not image.is_symlink() and image.stat().st_uid==1000 and image.stat().st_nlink==1 and image.stat().st_size==256*1024*1024
 assert subprocess.run(['/usr/sbin/blkid','-p',str(image)],capture_output=True).returncode==2,'never reformat a recognized filesystem'
call(['/usr/sbin/mkfs.ext4','-q','-F',image]);call(['sudo','-n','mount','-o','loop,nodev,nosuid',image,mount]);call(['sudo','-n','rmdir',mount/'lost+found']);call(['sudo','-n','chown','1000:1000',mount]);mount.chmod(0o700)
storage=json.loads(call(['findmnt','-J','-o','TARGET,FSTYPE,UUID','--target',mount]))['filesystems'][0];assert storage['target']==str(mount) and storage['fstype']=='ext4' and storage['uuid']
(R/'evidence/storage-source.json').write_text(json.dumps({'dedicated_ext4':True,'uuid_sha256':hashlib.sha256(storage['uuid'].encode()).hexdigest(),'root':str(mount),'production_modified':False},indent=2))
legacy=json.loads((R/'inputs/legacy-active.json').read_text());assert legacy['directory']=='legacy-producer-release'
consumer=R/'work'/legacy['directory']/'profiles/mail/.cache/consumer';(consumer/'mail02-receipt.json').write_text(json.dumps({'snapshot_member_verification':True,'source':'f2d6f5dc2536f8a9c5079a64f4322d948443adf3','members':58,'archive_reacquisition_claimed':False}))
p=H/'test/mail-service/prepare.cjs';s=p.read_text().replace('10.243.47.','10.248.80.')
s=s.replace('const registry = ','''spec.security={auth_attempts:8,auth_window_seconds:60};
spec.networks.private_submission.allowed_sources=['10.248.80.10/32'];
spec.domains.push('pilot.oxymot.fr');spec.dkim.push({domain:'pilot.oxymot.fr',selector:'mail2026b',key_ref:'secret:mail-dkim/pilot'});
spec.domain_states=spec.domains.map(domain=>({domain,enabled:true,deleted:false}));
const registry = ''')
s=s.replace('const sources = ','''for(let n=3;n<=11;n++){
 const h=n.toString(16).padStart(8,'0'),id=h+'-3333-4333-8333-333333333333';
 registry.mailboxes.push({id,address:'box'+n+'@'+(n<7?'oxymot.fr':'pilot.oxymot.fr'),quota_bytes:1048576*n,receive_enabled:n!==11,imap_enabled:false,submission_enabled:false});
 i.verifiers[id]=i.verifiers['11111111-1111-4111-8111-111111111111'];
}
registry.aliases.push({address:'send@pilot.oxymot.fr',mailbox_id:'11111111-1111-4111-8111-111111111111',receive_enabled:true});
for(const name of ['postmaster','abuse'])registry.aliases.push({address:name+'@pilot.oxymot.fr',mailbox_id:'22222222-2222-4222-8222-222222222222',receive_enabled:true});
registry.accounts.push({id:'pilot-app',enabled:true,credential_generation:1,envelope_from:['send@pilot.oxymot.fr'],header_from:['send@pilot.oxymot.fr']});
const sources = ''')
s=s.replace('const plan = ',"sources.push({ref:'secret:mail-dkim/pilot',file:i.keys+'/pilot.pem'});\nfs.writeFileSync(require('node:path').dirname(i.root)+'/verifiers.json',JSON.stringify(i.verifiers),{mode:0o600});\nconst plan = ")
p.write_text(s)
p=H/'test/mail-service/run.py';s=p.read_text().split('    # First real submission')[0]
s=s.replace('10.243.47.','10.248.80.').replace('sha256:ab41ba434fa20afd54f71f43fc31ad2aaa94260193a4e9b56cc0e5c971fb1a56','sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d').replace('sha256:36afa984f1187ff7fef17356fa7ead13af9a756681ac4a0c234a58fdc38f47e8','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b')
s=s.replace("base=pathlib.Path(tempfile.mkdtemp(prefix='mail02-native-'));project='mail02-'+uuid.uuid4().hex[:8]","base=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'work/native';project='mail08-authority'")
s=s.replace("['ghost','oxymotion','contact','second']","['ghost','oxymotion','contact','second','pilot-app']").replace("'-days','2'","'-days','30'")
s=s.replace("    public=run(","    run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',str(keys/'pilot.pem')])\n    public=run(",1)
s=s.replace("'/lab/dns.cjs'","'/lab/receiving-dns.cjs'")
s=s.replace("    d('compose','-p',project,'-f',str(file),'up','-d')",'''    pilot=run(['openssl','pkey','-in',str(keys/'pilot.pem'),'-pubout','-outform','DER']).stdout
    write(base/'control/dns.json',{'mx.dest.invalid':{'a':['10.248.80.54']},'dest.invalid':{'mx':['mx.dest.invalid']},'mail2026a._domainkey.oxymot.fr':{'txt':[(base/'control/dkim-txt').read_text()]},'mail2026b._domainkey.pilot.oxymot.fr':{'txt':['v=DKIM1; k=rsa; p='+base64.b64encode(pilot).decode()]}})
    d('compose','-p',project,'-f',str(file),'up','-d')''')
s+='''    write(pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'evidence/native-bootstrap.json',dict(status='PASS_LEGACY_BOOTSTRAP',checks=report['checks'],production_modified=False,receiving_mailboxes=11,receiving_domains=2))
except Exception as e:
    write(pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'evidence/bootstrap-failure.json',dict(error=type(e).__name__,commands=report['commands']))
    raise
''';p.write_text(s)
env={**os.environ,'DRUMEE_ARTIFACT_RUN':str(R),'MAIL02_CONSUMER':str(consumer),'MAIL02_NODE_IMAGE':'sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36','MAIL02_RETAIN_RUNTIME':'1'}
subprocess.run(['python3','-B',p],env=env,check=True)
saved=json.loads((B/'prepared.json').read_text());cfg={'distribution':{'profile':'mail'},'service':saved['plan']['spec'],'registry_file':str(B/'service/durable/registry/public/current.json'),'verifiers_file':str(B/'verifiers.json'),'secret_sources':saved['plan']['secret_sources'],'acceptance':True}
(B/'config.json').write_text(json.dumps(cfg));(B/'config.json').chmod(0o600)
print(json.dumps({'status':'PASS_LEGACY_BOOTSTRAP','production_modified':False,'synthetic_mailboxes':11,'new_storage_only':True}))
