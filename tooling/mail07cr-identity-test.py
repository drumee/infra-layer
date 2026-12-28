#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Root-only isolated filesystem/transaction tests. Never targets a real deployment."""
import base64,copy,fcntl,hashlib,json,os,pathlib,signal,sys,time,unittest,uuid
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv.pop(1));import engine as E
ROOT=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])/'work/unit'
ROOT.mkdir(mode=0o700,parents=True,exist_ok=True)
def write(p,b,uid=0,mode=0o600):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True,mode=0o755);p.write_bytes(b if isinstance(b,bytes) else E.canonical(b));os.chown(p,uid,uid);p.chmod(mode);return p
class FakeSystem:
 def __init__(self,r,b):self.r=r;self.b=b
 def hostname(self):return (self.r/'runtime-hostname').read_text()
 def set_hostname(self,n):write(self.r/'runtime-hostname',n.encode())
 def binding(self,root):return self.b
 def policy(self,profile):return getattr(self,'policy_value',{'cloud-context':'synthetic'})
 def preflight(self,profile,request):
  i=E.adapter(profile).inputs(profile)
  if i['receipt']['target_hostname']!=self.hostname():E.refuse('MAIL_PROFESSIONAL_HOST_MISMATCH')
class Fixture:
 def __init__(self):
  self.r=ROOT/str(uuid.uuid4());self.r.mkdir(mode=0o700);r=self.r;root=r/'service';root.mkdir(mode=0o700);os.chown(root,1000,1000)
  b={'machine_id':'synthetic-machine','docker_version':'29.9.2','root_dev':root.stat().st_dev,'root_ino':root.stat().st_ino,'filesystem_uuid':'fs-anchor','provider_id':'provider-anchor','dmi_uuid':'dmi-anchor'}
  self.system=FakeSystem(r,b);self.system.set_hostname('mail-old-qualification');rev='a'*64
  state=root/'durable/operator-state';state.mkdir(parents=True,mode=0o700);os.chown(state,1000,1000)
  receipt={**{k:b[k] for k in ['machine_id','docker_version','root_dev','root_ino']},'contract':'drumee.mail-professional-activation/1','approval_id':str(uuid.uuid4()),'environment':'controlled','target_hostname':self.system.hostname(),'transport_digest':'b'*64}
  a=write(r/'original.json',receipt,1000,0o400)
  comp=write(root/'candidates'/rev/'compose.json',b'{}',1000)
  prep={'root':str(root),'revision':rev,'transport_digest':'b'*64,'professional_activation':receipt,'compose_file':str(comp),'files':{'compose.json':'unused'}}
  write(state/'prepared.json',prep,1000);write(comp.parent/'prepared.json',prep,1000)
  write(state/'runtime-revision',rev.encode(),1000);write(root/'durable/registry/public/current.json',b'{"generation":1}',1000)
  cfg={'service':{'deployment':{'root':str(root),'owner_uid':1000,'owner_gid':1000}},'professional_activation':{'file':str(a),'sha256':E.digest(a.read_bytes())}}
  write(r/'config.json',cfg,1000);source=r/'producer';source.mkdir()
  for n in ['consumer.cjs','private-activation.cjs','professional-activation.cjs']:write(source/n,b'// test fixture',1000)
  write(source/'infra-source-lock.json',{'files':{'index.js':E.digest(b'// frozen')}},1000);write(source/'.cache/consumer/node_modules/@drumee/infra-layer/index.js',b'// frozen',1000)
  write(r/'hostname',b'mail-old-qualification\n',0,0o644);write(r/'hosts',b'127.0.0.1 localhost\n127.0.1.1 provider.example mail-old-qualification\n',0,0o644)
  os.setxattr(r/'hostname','user.qualification',b'preserve-me')
  (r/'cloud').mkdir();(r/'state').mkdir(mode=0o700)
  self.profile={'adapter':'mail-professional-v1','contract':'drumee.host-identity-profile/1','id':'generic-test','configuration':str(r/'config.json'),'state':str(r/'state'),'producer':str(source),'uid':1000,'gid':1000,'hostname_file':str(r/'hostname'),'hosts_file':str(r/'hosts'),'cloud_dropin':str(r/'cloud/99-drumee-host-identity.cfg')}
  self.p=E.plan(self.profile,'mail-new-qualification',str(uuid.uuid4()),self.system);self.m=E.Migration(self.p,self.system);self.a,self.fd,self.h=self.grant()
 def grant(self,action='apply',**changes):
  v={'contract':'drumee.host-identity-approval/1','approval_id':str(uuid.uuid4()),'action':action,'operation_id':self.p['operation_id'],'plan_sha256':E.digest(E.canonical(self.p)),'capsule_sha256':E.capsule_hash(),'binding_sha256':E.digest(E.canonical(self.p['binding'])),'from':self.p['from'],'to':self.p['to'],'not_before':int(time.time())-10,'expires_at':int(time.time())+3600,'journal_sha256':E.digest(E.canonical(self.m._journal())) if action=='rollback' else None};v.update(changes)
  p=write(self.r/('authority-'+str(uuid.uuid4())+'.json'),v,0,0o400);fd=os.open(p,os.O_RDONLY);return p,fd,E.digest(p.read_bytes())
 def applied(self):return self.m.apply(self.fd,self.h)
 def original(self):
  self.m._verify_files(self.m._journal(),False);assert self.system.hostname()==self.p['initial_hostname']
 def crash(self,phase,action,fd,h):
  pid=os.fork()
  if pid==0:
   E._phase_hook=lambda n:os.kill(os.getpid(),signal.SIGKILL) if n==phase else None
   try:getattr(self.m,action)(fd,h)
   except BaseException:os._exit(3)
   os._exit(4)
  _,status=os.waitpid(pid,0)
  assert os.WIFSIGNALED(status) and os.WTERMSIG(status)==signal.SIGKILL,(phase,status)
class Transactions(unittest.TestCase):
 def refusal(self,code,fn):
  with self.assertRaises(E.Refusal) as e:fn()
  self.assertEqual(e.exception.code,code)
 def test_valid_idempotence_and_full_rollback(self):
  f=Fixture();self.assertEqual(f.applied()['phase'],'completed');f.m.reconcile(f.fd,f.h)
  self.refusal('HOST_IDENTITY_APPROVAL_CONSUMED',f.applied)
  old=f.p['inputs']['receipt'];j=f.m._journal();new=E.decode(base64.b64decode(j['new']['successor']['bytes']))
  self.assertEqual({k:v for k,v in old.items() if k not in ['approval_id','target_hostname']},{k:v for k,v in new.items() if k not in ['approval_id','target_hostname']})
  a,fd,h=f.grant('rollback');self.assertEqual(f.m.rollback(fd,h)['phase'],'rolled-back');f.original();f.m.reconcile(fd,h)
 def test_authorization_rollback_keeps_initial_already_renamed_host(self):
  f=Fixture();f.system.set_hostname('mail-new-qualification');f.p=E.plan(f.profile,'mail-new-qualification',str(uuid.uuid4()),f.system);f.m=E.Migration(f.p,f.system);f.a,f.fd,f.h=f.grant();f.applied();a,fd,h=f.grant('rollback');f.m.rollback(fd,h);f.original();self.refusal('MAIL_PROFESSIONAL_HOST_MISMATCH',lambda:f.system.preflight(f.profile,'unused'))
 def test_binding_divergence_each_anchor(self):
  for field in ['machine_id','docker_version','root_dev','root_ino','filesystem_uuid','provider_id','dmi_uuid']:
   with self.subTest(field=field):
    f=Fixture();f.system.b=copy.deepcopy(f.system.b);f.system.b[field]='foreign';self.refusal('HOST_IDENTITY_MACHINE_MISMATCH',f.applied);self.assertFalse(f.m.jfile.exists())
 def test_plan_rejects_foreign_machine(self):
  f=Fixture();f.system.b['machine_id']='foreign';self.refusal('HOST_IDENTITY_MACHINE_MISMATCH',lambda:E.plan(f.profile,'mail-third-qualification',str(uuid.uuid4()),f.system))
 def test_authority_scope_each_field(self):
  for key in ['action','operation_id','plan_sha256','capsule_sha256','binding_sha256','from','to']:
   with self.subTest(key=key):
    f=Fixture();a,fd,h=f.grant(**{key:'foreign'});self.refusal('HOST_IDENTITY_AUTHORITY_SCOPE',lambda:f.m.apply(fd,h));self.assertFalse(f.m.jfile.exists())
 def test_expired_future_tampered(self):
  for changes,code in [({'expires_at':0},'HOST_IDENTITY_AUTHORITY_EXPIRED'),({'not_before':time.time()+900},'HOST_IDENTITY_AUTHORITY_EXPIRED')]:
   f=Fixture();a,fd,h=f.grant(**changes);self.refusal(code,lambda:f.m.apply(fd,h))
  f=Fixture();self.refusal('HOST_IDENTITY_AUTHORITY_TAMPERED',lambda:f.m.apply(f.fd,'0'*64))
 def test_unsafe_approval(self):
  f=Fixture();f.a.chmod(0o600);self.refusal('HOST_IDENTITY_AUTHORITY_UNSAFE',f.applied)
  f=Fixture();os.chown(f.a,1000,1000);self.refusal('HOST_IDENTITY_AUTHORITY_UNSAFE',f.applied)
  f=Fixture();fd=os.open(f.a,os.O_RDWR);self.refusal('HOST_IDENTITY_AUTHORITY_UNSAFE',lambda:f.m.apply(fd,f.h));os.close(fd)
  f=Fixture();os.link(f.a,f.r/'hardlink');self.refusal('HOST_IDENTITY_AUTHORITY_UNSAFE',f.applied)
 def test_source_and_input_stale(self):
  for name in ['configuration','prepared','candidate','hostname','hosts']:
   f=Fixture();path=f.p['inputs']['files'][name]['path'];pathlib.Path(path).write_bytes(b'changed');self.refusal('HOST_IDENTITY_AUTHORITY_STALE',f.applied)
  f=Fixture();next(iter(f.p['inputs']['sources']));pathlib.Path(next(iter(f.p['inputs']['sources']))).write_bytes(b'changed');self.refusal('HOST_IDENTITY_SOURCE_MISMATCH',f.applied)
 def test_busy_and_wrong_owner_lock(self):
  f=Fixture();file=f.m.base/'migration.lock'
  with E.held_lock(file):self.refusal('HOST_IDENTITY_BUSY',f.applied)
  f=Fixture();file=E.adapter(f.profile).locks(f.p)[0][0];file.touch(mode=0o600);self.refusal('HOST_IDENTITY_LOCK_UNSAFE',f.applied);self.assertEqual(file.stat().st_uid,0)
 def test_concurrent_process_and_second_plan(self):
  f=Fixture();second=E.plan(f.profile,f.p['to'],str(uuid.uuid4()),f.system)
  read,writefd=os.pipe();pid=os.fork()
  if pid==0:
   os.close(read)
   with E.held_lock(f.m.base/'migration.lock'):
    os.write(writefd,b'locked');time.sleep(2)
   os._exit(0)
  os.close(writefd);os.read(read,6);self.refusal('HOST_IDENTITY_BUSY',f.applied);os.waitpid(pid,0)
  f.applied();old=f.p;f.p=second;a,fd,h=f.grant();f.p=old
  self.refusal('HOST_IDENTITY_AUTHORITY_STALE',lambda:E.Migration(second,f.system).apply(fd,h))
 def test_system_policy_divergence(self):
  f=Fixture();f.system.policy_value={'cloud-context':'changed'};self.refusal('HOST_IDENTITY_SYSTEM_POLICY_MISMATCH',f.applied)
 def test_metadata_divergence(self):
  f=Fixture();pathlib.Path(f.p['inputs']['files']['hostname']['path']).chmod(0o600);self.refusal('HOST_IDENTITY_AUTHORITY_STALE',f.applied)
 def test_other_native_locks_block(self):
  for index in [0,1]:
   f=Fixture();p,uid,gid=E.adapter(f.profile).locks(f.p)[index]
   with E.held_lock(p,uid,gid):self.refusal('HOST_IDENTITY_BUSY',f.applied)
 def test_apply_crash_every_durable_boundary(self):
  phases=['allocated','approved','write:barrier','fenced','write:successor','successor','write:cloud','cloud','hosts','write:hostname','hostname','write:runtime-hostname','runtime-hostname','write:candidate','candidate','write:prepared','prepared','write:configuration','configuration','verified','write:barrier-released','barrier-released','completed']
  for phase in phases:
   with self.subTest(phase=phase):
    f=Fixture();f.crash(phase,'apply',f.fd,f.h);self.assertEqual(f.m.reconcile(f.fd,f.h)['phase'],'completed');f.m._verify_files(f.m._journal());self.assertEqual(f.system.hostname(),f.p['to'])
 def test_rollback_crash_every_boundary(self):
  phases=['rollback-authorized','write:barrier']
  for n in ['configuration','prepared','candidate','cloud','hosts','hostname']:phases+=['restore:'+n,'rollback-'+n]
  phases+=['restore:runtime-hostname','rollback-runtime-hostname','rolled-back']
  for phase in phases:
   with self.subTest(phase=phase):
    f=Fixture();f.applied();a,fd,h=f.grant('rollback');f.crash(phase,'rollback',fd,h);self.assertEqual(f.m.reconcile(fd,h)['phase'],'rolled-back');f.original()
 def test_expired_operation_recoverable_by_fresh_rollback_grant(self):
  from unittest.mock import patch
  f=Fixture();f.crash('runtime-hostname','apply',f.fd,f.h)
  future=time.time()+7200
  with patch.object(E.time,'time',return_value=future):
   self.refusal('HOST_IDENTITY_AUTHORITY_EXPIRED',lambda:f.m.reconcile(f.fd,f.h))
   a,fd,h=f.grant('rollback',not_before=future-10,expires_at=future+3600)
   f.crash('rollback-cloud','rollback',fd,h)
  later=future+7200
  with patch.object(E.time,'time',return_value=later):
   self.refusal('HOST_IDENTITY_AUTHORITY_EXPIRED',lambda:f.m.reconcile(fd,h))
   a,newfd,newh=f.grant('rollback',not_before=later-10,expires_at=later+3600)
   self.assertEqual(f.m.rollback(newfd,newh)['phase'],'rolled-back');f.original()
 def test_rollback_stale_and_reconcile_foreign(self):
  f=Fixture();f.applied();a,fd,h=f.grant('rollback',journal_sha256='0'*64);self.refusal('HOST_IDENTITY_AUTHORITY_STALE',lambda:f.m.rollback(fd,h))
  a,fd,h=f.grant();self.refusal('HOST_IDENTITY_AUTHORITY_SCOPE',lambda:f.m.reconcile(fd,h))
 def test_foreign_pending_and_diverged_resume(self):
  f=Fixture();p=pathlib.Path(f.p['inputs']['state'])/'professional-maintenance-pending';write(p,b'foreign',1000);self.refusal('HOST_IDENTITY_MAINTENANCE_PENDING',f.applied)
  f=Fixture();f.crash('runtime-hostname','apply',f.fd,f.h);pathlib.Path(f.p['inputs']['files']['candidate']['path']).write_bytes(b'foreign');self.refusal('HOST_IDENTITY_INPUT_DIVERGED',lambda:f.m.reconcile(f.fd,f.h))
 def test_cloud_conflict_and_unknown_adapter(self):
  f=Fixture();write(f.profile['cloud_dropin'],b'preserve_hostname: false\n');self.refusal('HOST_IDENTITY_CLOUD_CONFLICT',lambda:E.plan(f.profile,f.p['to'],str(uuid.uuid4()),f.system))
  f=Fixture();f.profile['adapter']='unknown';self.refusal('HOST_IDENTITY_ADAPTER_UNSUPPORTED',lambda:E.plan(f.profile,f.p['to'],str(uuid.uuid4()),f.system))
 def test_json_duplicate_symlink_and_host_validation(self):
  self.refusal('HOST_IDENTITY_JSON_DUPLICATE',lambda:E.decode(b'{"a":1,"a":2}'))
  f=Fixture();(f.r/'symlink').symlink_to(f.a);self.refusal('HOST_IDENTITY_PATH_UNSAFE',lambda:E.open_authority(f.r/'symlink'))
  for name in ['UPPER','-bad','a..b','', 'bad/name']:self.refusal('HOST_IDENTITY_HOSTNAME_INVALID',lambda:E.host_name(name))
if __name__=='__main__':
 if os.getuid()!=0:raise SystemExit('ISOLATED_ROOT_REQUIRED')
 unittest.main(verbosity=2)
