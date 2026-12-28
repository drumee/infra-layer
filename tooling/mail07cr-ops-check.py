#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Verify actual timers, native error propagation and off-host ciphertext restore."""
import ast,datetime,hashlib,io,json,os,pathlib,subprocess,sys,tarfile,time,uuid
sys.dont_write_bytecode=True;sys.path.insert(0,'/opt/mail07cr-src/capabilities/host-identity');import engine as E
assert os.getuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
R=pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01');L=pathlib.Path('/home/lab/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01');BASE=L/'work/native-identity';BACK=BASE/'service-backups';P=pathlib.Path('/home/lab/debian/profiles/mail');checks=[];out=R/'evidence'/('operations-check-'+uuid.uuid4().hex+'.json')
def check(n,v,detail=None):
 checks.append({'name':n,'pass':bool(v),'detail':detail});E.record(out,{'checks':checks});print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
def run(a,ok=True,**kw):
 x=subprocess.run(list(map(str,a)),capture_output=True,timeout=600,**kw)
 if ok and x.returncode:
  E.atomic(R/'evidence'/('ops-child-'+uuid.uuid4().hex+'.log'),x.stdout+x.stderr);raise RuntimeError('OPS_CHILD_FAILED '+str(a[:2]))
 return x
def lab(a,**kw):return run(['/usr/bin/setpriv','--reuid=1000','--regid=1000','--init-groups',*a],**kw)
def ctl(*args):return json.loads(lab(['node',P/'operator.js',*args,'--config',BASE/'config.json','--json']).stdout)
def unit(name):
 x=run(['systemctl','show',name,'--property=Result,ExecMainStatus,ExecMainStartTimestamp,LastTriggerUSec,ActiveState']).stdout.decode().splitlines();result=dict(line.split('=',1) for line in x)
 # Read raw uint64 values through D-Bus; systemctl renders monotonic times as
 # human durations, which must not be interpreted as integer microseconds.
 field='LastTriggerUSecMonotonic' if name.endswith('.timer') else 'ExecMainStartTimestampMonotonic';interface='Timer' if name.endswith('.timer') else 'Service';path='/org/freedesktop/systemd1/unit/'+name.replace('-','_2d').replace('.','_2e');value=run(['busctl','get-property','org.freedesktop.systemd1',path,'org.freedesktop.systemd1.'+interface,field]).stdout.decode().split();assert len(value)==2 and value[0]=='t';result[field]=int(value[1]);return result
if sys.argv[1]=='timers':
 expected=E.decode(E.file_bytes(R/'work/timer-expected.json'))['armed_monotonic_us']
 for name in ['backup','monitor']:
  for _ in range(90):
   t=unit('infra-mail-pilot-'+name+'.timer');s=unit('infra-mail-pilot-'+name+'.service')
   if int(t.get('LastTriggerUSecMonotonic','0'))>=expected and int(s.get('ExecMainStartTimestampMonotonic','0'))>=int(t.get('LastTriggerUSecMonotonic','0')) and s.get('ActiveState')!='activating':break
   time.sleep(1)
  check('actual-'+name+'-timer-trigger-and-success',int(t.get('LastTriggerUSecMonotonic','0'))>=expected and int(s.get('ExecMainStartTimestampMonotonic','0'))>=int(t.get('LastTriggerUSecMonotonic','0')) and s.get('Result')=='success' and s.get('ExecMainStatus')=='0',{'timer':t,'service':s})
  E.atomic(R/'evidence'/('scheduled-'+name+'.log'),run(['journalctl','-u','infra-mail-pilot-'+name+'.service','--no-pager','-o','cat']).stdout)
 # Deliberate isolated drift must propagate the actual guard code, and be recoverable.
 before=E.System().hostname();assert before=='mail-renamed-qualification'
 try:
  E.System().set_hostname('mail-drift-qualification');x=lab(['/usr/local/sbin/infra-mail-pilot-backup'],ok=False)
  check('real-wrapper-propagates-native-host-code',x.returncode!=0 and b'code=MAIL_PROFESSIONAL_HOST_MISMATCH' in x.stderr)
 finally:E.System().set_hostname(before)
 x=lab(['/usr/local/sbin/infra-mail-pilot-backup']);check('real-wrapper-success-after-restoring-authorized-name',bool(json.loads(x.stdout)['mailboxes']))
 x=run(['/usr/local/sbin/infra-mail-pilot-monitor']);v=json.loads(x.stdout);check('fresh-snapshot-and-sealed-export-monitor-nominal',v['critical']==v['warnings']==[])
 E.record(R/'work/approved-offhost-export.json',json.loads(x.stdout) if False else json.loads((BACK/'production-exports/latest.json').read_text()))
elif sys.argv[1]=='restore':
 # The input was copied onto testbox, hash-verified there and returned through the
 # pinned owned-VM SSH path. Never substitute the live plaintext backup source.
 source=pathlib.Path('/home/lab/offhost-return.gpg');receipt=E.decode(E.file_bytes(R/'work/approved-offhost-export.json'))
 check('offhost-return-ciphertext-integrity',E.digest(source.read_bytes())==receipt['sha256'])
 plain=lab(['gpg','--homedir',L/'work/gnupg-test-secret','--batch','--decrypt',source]).stdout
 recovered=R/'work'/('recovered-'+uuid.uuid4().hex);recovered.mkdir(mode=0o700)
 with tarfile.open(fileobj=io.BytesIO(plain)) as archive:
  members=archive.getmembers();assert all(m.isfile() and pathlib.PurePosixPath(m.name).name==m.name for m in members)
  payloads={m.name:archive.extractfile(m).read() for m in members}
 manifest=json.loads(payloads.pop('manifest.json'));check('decrypted-bundle-file-integrity',set(payloads)==set(manifest['files']) and all(E.digest(b)==manifest['files'][n] for n,b in payloads.items()))
 restore_state=json.loads((L/'work/restore-state.json').read_text());source_id=restore_state['backup_source'];target_id=restore_state['backup_target'];selective=BACK/('selective-'+json.loads((BASE/'professional-state.json').read_text())['project']);chosen=None;data=None
 for ident in manifest['mailbox_snapshots']:
  b=payloads[ident+'.tar.gz']
  with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz') as a:
   meta=json.loads(a.extractfile('metadata/'+ident+'.json').read())
   if meta['mailbox_id']==source_id:chosen=ident;data=b;break
 check('synthetic-source-snapshot-found-in-ciphertext',chosen is not None)
 # Prove the restored snapshot bytes come from the verified ciphertext: damage a
 # single owned-lab snapshot file, verify native integrity refuses, then recover
 # the snapshot from that ciphertext and perform native dsync into a disabled box.
 meta=json.loads((selective/'metadata'/(chosen+'.json')).read_text());name=next(n for n in meta['files'] if '/cur/' in '/'+n or '/new/' in '/'+n);victim=selective/'data'/chosen/name
 original=victim.read_bytes();victim.write_bytes(original+b'CONTROLLED_INTEGRITY_FAULT')
 revision=json.loads((BASE/'service/durable/operator-state/prepared.json').read_text())['revision']
 generation=ctl('mail','status')['applied_revision']
 ctl('mail','mailbox','disable','recovery@oxymot.fr','--scope','all','--if-revision',str(generation),'--request-id',str(uuid.uuid4()),'--execute')
 args=['mail','restore-mailbox','recovery@oxymot.fr','--backup-id',chosen,'--confirm-mailbox',target_id,'--if-revision',revision,'--request-id',str(uuid.uuid4()),'--execute']
 bad=lab(['node',P/'operator.js',*args,'--config',BASE/'config.json','--json'],ok=False);check('native-restore-rejects-corrupt-snapshot',bad.returncode!=0 and json.loads(bad.stdout)['code']=='MAIL_BACKUP_INTEGRITY_FAILURE')
 snapshot=recovered/(chosen+'.tar.gz');E.atomic(snapshot,data)
 with tarfile.open(snapshot) as a:
  for m in a.getmembers():
   parts=pathlib.PurePosixPath(m.name).parts
   assert m.name=='owner.json' or m.name=='metadata/'+chosen+'.json' or parts[:2]==('data',chosen)
   assert not pathlib.PurePosixPath(m.name).is_absolute() and '..' not in parts and (m.isfile() or m.isdir())
 run(['tar','--numeric-owner','--acls','--xattrs','-xzf',snapshot,'-C',selective])
 # GNU tar preserves the seal's message mtimes and uid/gid/modes.
 check('ciphertext-snapshot-recovery-restores-message-bytes',victim.read_bytes()==original)
 result=ctl(*args);check('actual-native-restore-from-offhost-ciphertext',result['data']['restored'])
 generation=ctl('mail','status')['applied_revision'];ctl('mail','mailbox','enable','recovery@oxymot.fr','--scope','all','--if-revision',str(generation),'--request-id',str(uuid.uuid4()),'--execute')
 # Compare decrypted seal timestamps/ownership/modes with every recovered file.
 valid=True
 for n,entry in meta['files'].items():
  f=selective/'data'/chosen/n;s=f.stat();valid &= E.digest(f.read_bytes())==entry['sha256'] and s.st_uid==entry['uid'] and s.st_gid==entry['gid'] and s.st_mode&0o7777==entry['mode']
  if 'internaldate_mtime_ns' in entry:valid &= s.st_mtime_ns==int(entry['internaldate_mtime_ns'])
 check('all-recovered-file-hashes-modes-owners-and-message-mtimes',valid)
 tree=ast.parse(pathlib.Path('/opt/mail07cr-src/tooling/mail07ar-operations-extra.py').read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='backup');code=ast.literal_eval([n.value for n in fn.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='code' for t in n.targets)][-1])
 fixture=json.loads((BASE/'professional-state.json').read_text());project=fixture['project'];h=fixture['harness']
 result=lab(['docker','run','--rm','--network',project+'-edge','--ip','10.246.57.12','--user','1000:1000','--mount','type=bind,source='+h+',target=/lab,readonly','--mount','type=bind,source='+str(BASE/'keys')+',target=/keys,readonly','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','-c',"import sys;sys.path.insert(0,'/lab');sys.argv=['probe','probe'];"+code])
 actual=json.loads(result.stdout);check('offhost-restored-imaps-folders-bytes-flags-internaldates',actual['snapshot']==actual['recovery'])
else:raise RuntimeError('INVALID_LAB_ACTION')
