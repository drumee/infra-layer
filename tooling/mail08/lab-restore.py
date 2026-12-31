#!/usr/bin/env python3
"""Real restoration from the custodian's verified off-server copy, on a new ext4 device."""
import importlib.util,pathlib,sys,tarfile,sqlite3
s=importlib.util.spec_from_file_location('common',pathlib.Path(__file__).with_name('lab-common.py'));m=importlib.util.module_from_spec(s);sys.modules['common']=m;s.loader.exec_module(m)
from common import *
historical='--historical' in sys.argv;name='historical' if historical else 'multidomain';program=L if historical else P;report={'checks':[]}
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});save(name+'-restore.json',report);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
resume='--resume-alias-refusal' in sys.argv
incoming=PRIVATE/(name+'-offserver.tar');archive=PRIVATE/(name+'-offserver-checkpoint')
if not resume:
 archive.mkdir(mode=0o700)
 with tarfile.open(incoming) as t:
  assert sorted(t.getnames())==['manifest.json','payload.tar']
  for member in t:
   assert member.isfile();p=archive/member.name;p.write_bytes(t.extractfile(member).read());p.chmod(0o600)
manifest=hashlib.sha256((archive/'manifest.json').read_bytes()).hexdigest()
metadata=json.loads((archive/'manifest.json').read_text())['metadata']
with tarfile.open(archive/'payload.tar') as t:
 item=next(x for x in t if x.name in ('recovery-config.json','./recovery-config.json'));saved_config=json.load(t.extractfile(item))
temporary=PRIVATE/(name+'-restore-config.json');temporary.write_text(json.dumps(saved_config));temporary.chmod(0o600)
original_config=C.read_bytes();source_image=B/'storage-source.ext4';root=B/'service';image=B/('storage-restored-'+name+'.ext4')
if resume:
 assert json.loads((R/'evidence'/ (name+'-restore-refusal.json')).read_text())['result']['code']=='MAIL_RESTORE_SOURCE_TARGET_ALIAS'
 assert not list(root.iterdir())
 run(['sudo','-n','umount',root]);run(['sudo','-n','mount','-o','loop,nodev,nosuid',source_image,root])
else:
 fence=root/'recovery-fence.json'
 if fence.exists() and json.loads(fence.read_text())['phase']=='captured':
  assert not run(['docker','ps','-q','--filter','label=com.docker.compose.project=mail08-authority']).stdout.strip()
 else:run(['node',P/'profiles/mail/lifecycle.cjs','stop','--config',C,'--execute'])
 with image.open('xb') as f:f.truncate(256*1024*1024)
 run(['/usr/sbin/mkfs.ext4','-q','-F',image])
check('source-device-inode-still-match-captured-authority',root.stat().st_dev==metadata['source_identity']['device'] and root.stat().st_ino==metadata['source_identity']['inode'])
source_uuid=json.loads(run(['findmnt','-J','-o','UUID','--target',root]).stdout)['filesystems'][0]['uuid']
# Keep the cold source device mounted read-only while replacing its logical root.
# This prevents loop-device reuse from masquerading as source/target aliasing.
if not historical:
 prior=json.loads((root.parent/('.mail-restore-'+hashlib.sha256(str(root).encode()).hexdigest()+'.json')).read_text())
 previous=B/'historical-target-held';previous.mkdir(mode=0o700)
 run(['sudo','-n','mount','-o','loop,ro,nodev,nosuid',B/'storage-restored-historical.ext4',previous])
 check('historical-target-device-retained-without-journal-edit',previous.stat().st_dev==prior['target']['device'])
held=B/(name+'-source-held');held.mkdir(mode=0o700)
run(['sudo','-n','mount','--bind',root,held]);run(['sudo','-n','mount','-o','remount,bind,ro',held])
old=prepared();run(['docker','compose','-p','mail08-authority','-f',old['compose_file'],'rm','-f'])
run(['sudo','-n','umount',root]);run(['sudo','-n','mount','-o','loop,nodev,nosuid',image,root])
if (root/'lost+found').exists():run(['sudo','-n','rmdir',root/'lost+found'])
run(['sudo','-n','chown','1000:1000',root]);root.chmod(0o700)
target_uuid=json.loads(run(['findmnt','-J','-o','UUID','--target',root]).stdout)['filesystems'][0]['uuid'];check('distinct-dedicated-replacement-filesystem',source_uuid!=target_uuid and root.stat().st_dev!=metadata['source_identity']['device'])
def checkpoint(operation,more,reader=program):
 p=run(['python3','-I',reader/'profiles/mail/admin/checkpoint.py',operation,'--config',temporary,'--execute',*more],ok=False)
 v=json.loads(p.stdout)
 if not v['ok']:save(name+'-restore-refusal.json',{'result':v});raise RuntimeError('RESTORE_REFUSED '+v['code'])
 return v['data']
value=checkpoint('restore',['--archive',archive,'--manifest-sha256',manifest,'--target-uuid',target_uuid]);check('native-cold-restore-reaches-held-validated-state',value['phase']=='validated-held' and value['queue_held'])
checkpoint('recovery-release',['--manifest-sha256',manifest]);C.write_bytes((root/'recovery-config.json').read_bytes());C.chmod(0o600)
run(['node',program/'profiles/mail/lifecycle.cjs','start','--config',C,'--execute'])
for _ in range(60):
 result=probe(dict(action='imap',user='second@oxymot.fr',tag='mail08-inbound'))
 if result.get('messages'):break
 time.sleep(.5)
check('actual-historical-mail-readable-over-imaps',bool(result.get('messages')))
value=status(old=historical);check('restored-authority-and-native-registry-coherent',value['ok'] and value['desired_revision']==value['applied_revision'])
db=sqlite3.connect(root/'durable/operator-state/admin/registry.sqlite3');version=db.execute('PRAGMA user_version').fetchone()[0];check('schema-version-preserved',version==(0 if historical else 2));check('sqlite-integrity-restored',db.execute('PRAGMA integrity_check').fetchall()==[('ok',)]);db.close()
if historical:
 run(['node',program/'profiles/mail/lifecycle.cjs','stop','--config',C,'--execute']);old=prepared();run(['docker','compose','-p','mail08-authority','-f',old['compose_file'],'rm','-f']);run(['sudo','-n','umount',root]);run(['sudo','-n','mount','-o','loop,nodev,nosuid',source_image,root]);C.write_bytes(original_config);C.chmod(0o600)
 check('original-current-source-and-uuid-preserved',json.loads(run(['findmnt','-J','-o','UUID','--target',root]).stdout)['filesystems'][0]['uuid']==source_uuid)
 run(['node',P/'profiles/mail/lifecycle.cjs','start','--config',C,'--execute']);check('current-authority-resumes-after-historical-recovery-test',status()['ok'])
else:
 check('restored-application-credential-authenticates',probe(dict(action='verify',user='ghost-somanos'))['ok'])
 check('restored-daily-policy-does-not-reset-consumed-quota',not probe(dict(action='send',user='quota-day',sender='contact@somanos.com',tag='restored-day-cap'))['ok'])
report.update(status='PASS_ACTUAL_RESTORATION',manifest_sha256=manifest,restoration_qualified=True);save(name+'-restore.json',report)
