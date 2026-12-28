# SPDX-License-Identifier: AGPL-3.0-only
"""Root-administered, hash-bound host authorization migration. No service lifecycle."""
import base64,contextlib,copy,datetime,fcntl,hashlib,json,os,pathlib,re,stat,subprocess,time,uuid
from pathlib import Path
VERSION='drumee.host-identity/1'
RUNTIME_FILES={'engine.py','cli.py','mail_professional_v1.py','legacy-preflight.js'}
class Refusal(Exception):
 def __init__(self,code):self.code=code;super().__init__(code)
def refuse(code):raise Refusal(code)
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:refuse('HOST_IDENTITY_JSON_DUPLICATE')
  d[k]=v
 return d
def decode(b):
 try:return json.loads(b,object_pairs_hook=unique,parse_constant=lambda _:refuse('HOST_IDENTITY_JSON_INVALID'))
 except (ValueError,UnicodeError):refuse('HOST_IDENTITY_JSON_INVALID')
def capsule_hash():
 folder=Path(__file__).parent
 if {p.name for p in folder.iterdir()}!=RUNTIME_FILES:refuse('HOST_IDENTITY_CAPSULE_INVENTORY')
 return digest(canonical({n:digest((folder/n).read_bytes()) for n in sorted(RUNTIME_FILES)}))
def safe_path(p,owners=(0,),missing=False):
 p=Path(p)
 if not p.is_absolute() or str(p.resolve())!=str(p):refuse('HOST_IDENTITY_PATH_UNSAFE')
 for n in [*reversed(p.parents),p]:
  try:s=n.lstat()
  except FileNotFoundError:
   if missing and n==p:return None
   refuse('HOST_IDENTITY_PATH_MISSING')
  if stat.S_ISLNK(s.st_mode) or s.st_uid not in owners or s.st_mode&0o022 and not (s.st_uid==0 and s.st_mode&stat.S_ISVTX):refuse('HOST_IDENTITY_PATH_UNSAFE')
 return p.lstat()
def file_bytes(p,owners=(0,),missing=False):
 s=safe_path(p,owners,missing)
 if s is None:return None
 if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:refuse('HOST_IDENTITY_FILE_UNSAFE')
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  x=os.fstat(fd)
  if (x.st_dev,x.st_ino)!=(s.st_dev,s.st_ino):refuse('HOST_IDENTITY_FILE_RACE')
  with os.fdopen(os.dup(fd),'rb') as f:return f.read()
 finally:os.close(fd)
def snapshot(p,owners):
 b=file_bytes(p,owners,True)
 if b is None:return {'exists':False,'sha256':None}
 s=Path(p).stat()
 return {'exists':True,'sha256':digest(b),'bytes':base64.b64encode(b).decode(),'uid':s.st_uid,'gid':s.st_gid,'mode':stat.S_IMODE(s.st_mode),'xattrs':{k:base64.b64encode(os.getxattr(p,k)).decode() for k in os.listxattr(p)}}
def metadata_matches(p,expected):
 if not expected.get('exists',True):return not Path(p).exists()
 s=Path(p).stat()
 attrs={k:base64.b64encode(os.getxattr(p,k)).decode() for k in os.listxattr(p)}
 return (s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),attrs)==(expected['uid'],expected['gid'],expected['mode'],expected.get('xattrs',{}))
def fsync_dir(p):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:os.fsync(fd)
 finally:os.close(fd)
def atomic(p,b,uid=0,gid=0,mode=0o600,xattrs=None):
 p=Path(p);safe_path(p.parent,(0,uid));old=file_bytes(p,(0,uid),True)
 tmp=p.parent/('.host-identity-'+uuid.uuid4().hex);fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 try:
  os.fchown(fd,uid,gid);os.fchmod(fd,mode)
  with os.fdopen(os.dup(fd),'wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  for k,v in (xattrs or {}).items():os.setxattr(tmp,k,base64.b64decode(v))
  os.fsync(fd);os.replace(tmp,p);fsync_dir(p.parent)
 finally:
  os.close(fd)
  if tmp.exists():tmp.unlink()
def record(p,v):atomic(p,canonical(v)+b'\n')
def execute(args,native=False):
 p=subprocess.run(args,capture_output=True,timeout=30)
 if p.returncode:
  if native:
   try:
    v=decode(p.stdout[:65537]);c=v.get('code')
    if len(p.stdout)<=65536 and v.get('ok') is False and isinstance(c,str) and re.fullmatch(r'MAIL_[A-Z0-9_]{1,96}',c):refuse(c)
   except (ValueError,TypeError,AttributeError):pass
  refuse('HOST_IDENTITY_DEPENDENCY_FAILED')
 return p.stdout.decode().strip()
def host_name(v):
 if not isinstance(v,str) or len(v)>64 or not re.fullmatch(r'[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?',v) or '..' in v:refuse('HOST_IDENTITY_HOSTNAME_INVALID')
 return v
def identifier(v):
 try:
  if str(uuid.UUID(v))!=v:raise ValueError()
 except (ValueError,TypeError,AttributeError):refuse('HOST_IDENTITY_REQUEST_INVALID')
 return v
class System:
 def hostname(self):return os.uname().nodename
 def set_hostname(self,name):
  execute(['/usr/bin/hostname',host_name(name)])
  if self.hostname()!=name:refuse('HOST_IDENTITY_HOSTNAME_DIVERGED')
 def binding(self,root):
  def hfile(p):
   try:return digest(Path(p).read_text().strip().lower().encode())
   except FileNotFoundError:return None
  s=Path(root).stat();m=decode(execute(['/usr/bin/findmnt','-J','-T',root,'-o','UUID,FSTYPE,OPTIONS']).encode())['filesystems']
  if len(m)!=1 or m[0]['fstype']!='ext4' or 'ro' in m[0]['options'].split(',') or not m[0].get('uuid'):refuse('HOST_IDENTITY_STORAGE_UNSAFE')
  return {'machine_id':Path('/etc/machine-id').read_text().strip(),'docker_version':execute(['/usr/bin/docker','version','--format','{{.Server.Version}}']),'root_dev':s.st_dev,'root_ino':s.st_ino,'filesystem_uuid':digest(m[0]['uuid'].encode()),'provider_id':hfile('/var/lib/cloud/data/instance-id'),'dmi_uuid':hfile('/sys/class/dmi/id/product_uuid')}
 def policy(self,profile):
  drop=Path(profile['cloud_dropin']);safe_path(drop.parent)
  names=[drop.parent.parent/'cloud.cfg',*[p for p in sorted(drop.parent.glob('*.cfg')) if p!=drop]]
  return {str(p):digest(file_bytes(p)) if p.exists() else None for p in names}
 def preflight(self,profile,request):
  execute(['/usr/bin/getent','hosts',self.hostname()])
  return adapter(profile).preflight(self,profile,request)

def profile_read(file):
 if os.getuid()!=0:refuse('HOST_IDENTITY_ROOT_REQUIRED')
 s=safe_path(file)
 if not stat.S_ISREG(s.st_mode) or s.st_mode&0o222 or s.st_nlink!=1:refuse('HOST_IDENTITY_PROFILE_UNSAFE')
 v=decode(file_bytes(file));fields={'contract','id','configuration','state','producer','uid','gid','hostname_file','hosts_file','cloud_dropin','adapter'}
 if set(v)!=fields or v['contract']!='drumee.host-identity-profile/1' or not re.fullmatch('[a-z0-9][a-z0-9-]{0,63}',v['id']) or type(v['uid'])!=int or type(v['gid'])!=int or v['uid']<=0:refuse('HOST_IDENTITY_PROFILE_INVALID')
 for k in ['configuration','state','producer','hostname_file','hosts_file','cloud_dropin']:
  if not Path(v[k]).is_absolute() or str(Path(v[k]).resolve())!=v[k]:refuse('HOST_IDENTITY_PATH_UNSAFE')
 if not v['cloud_dropin'].endswith('/99-drumee-host-identity.cfg'):refuse('HOST_IDENTITY_PROFILE_INVALID')
 adapter(v)
 return v

def adapter(profile):
 if profile.get('adapter')!='mail-professional-v1':refuse('HOST_IDENTITY_ADAPTER_UNSUPPORTED')
 import mail_professional_v1
 return mail_professional_v1

def plan(profile,target,request,system=None):
 system=system or System();host_name(target);identifier(request);i=adapter(profile).inputs(profile);b=system.binding(i['root']);a=i['receipt']
 for k in ['machine_id','docker_version','root_dev','root_ino']:
  if a[k]!=b[k]:refuse('HOST_IDENTITY_MACHINE_MISMATCH')
 if system.hostname() not in [a['target_hostname'],target] or target==a['target_hostname']:refuse('HOST_IDENTITY_HOSTNAME_INVALID')
 cloud=i['files']['cloud']['snapshot']
 if cloud['exists'] and not base64.b64decode(cloud['bytes']).startswith(b'# Managed by drumee.host-identity/1\n'):refuse('HOST_IDENTITY_CLOUD_CONFLICT')
 return {'contract':VERSION,'operation_id':request,'profile':profile,'capsule_sha256':capsule_hash(),'from':a['target_hostname'],'to':target,'initial_hostname':system.hostname(),'binding':b,'system_policy':system.policy(profile),'inputs':i}

def open_authority(file):
 safe_path(file)
 return os.open(file,os.O_RDONLY|os.O_NOFOLLOW)
def authority(fd,expected,action,p,journal=None,allow_completed=False):
 s=os.fstat(fd)
 if not stat.S_ISREG(s.st_mode) or s.st_uid!=0 or stat.S_IMODE(s.st_mode)!=0o400 or s.st_nlink!=1 or fcntl.fcntl(fd,fcntl.F_GETFL)&os.O_ACCMODE!=os.O_RDONLY:refuse('HOST_IDENTITY_AUTHORITY_UNSAFE')
 b=os.pread(fd,65537,0)
 if len(b)>65536 or digest(b)!=expected:refuse('HOST_IDENTITY_AUTHORITY_TAMPERED')
 a=decode(b);keys={'contract','approval_id','action','operation_id','plan_sha256','capsule_sha256','binding_sha256','from','to','not_before','expires_at','journal_sha256'}
 if set(a)!=keys or a['contract']!='drumee.host-identity-approval/1':refuse('HOST_IDENTITY_AUTHORITY_INVALID')
 identifier(a['approval_id'])
 if a['action']!=action or a['operation_id']!=p['operation_id'] or a['plan_sha256']!=digest(canonical(p)) or a['capsule_sha256']!=capsule_hash() or a['capsule_sha256']!=p['capsule_sha256'] or a['binding_sha256']!=digest(canonical(p['binding'])) or a['from']!=p['from'] or a['to']!=p['to']:refuse('HOST_IDENTITY_AUTHORITY_SCOPE')
 if type(a['not_before']) not in (int,float) or type(a['expires_at']) not in (int,float) or not a['not_before']<=time.time()<=a['expires_at']:refuse('HOST_IDENTITY_AUTHORITY_EXPIRED')
 if action=='rollback' and a['journal_sha256']!=(journal.get('_expected_digest') if journal and set(journal)=={'_expected_digest'} else digest(canonical(journal))):refuse('HOST_IDENTITY_AUTHORITY_STALE')
 if action=='apply' and a['journal_sha256'] is not None:refuse('HOST_IDENTITY_AUTHORITY_INVALID')
 return a
@contextlib.contextmanager
def held_lock(file,uid=0,gid=0):
 safe_path(Path(file).parent,(0,uid))
 try:
  fd=os.open(file,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600);os.fchown(fd,uid,gid)
 except FileExistsError:fd=os.open(file,os.O_RDWR|os.O_NOFOLLOW)
 try:
  s=os.fstat(fd)
  if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or s.st_uid!=uid or stat.S_IMODE(s.st_mode)!=0o600:refuse('HOST_IDENTITY_LOCK_UNSAFE')
  try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:refuse('HOST_IDENTITY_BUSY')
  yield
 finally:os.close(fd)

def _phase_hook(phase):pass
class Migration:
 def __init__(self,p,system=None):
  self.p=p;self.profile=p['profile'];self.system=system or System();self.owner=(0,self.profile['uid']);self.base=Path(self.profile['state']);safe_path(self.base);s=self.base.stat()
  if s.st_uid!=0 or stat.S_IMODE(s.st_mode)!=0o700:refuse('HOST_IDENTITY_STATE_UNSAFE')
  self.dir=self.base/'operations'/p['operation_id'];self.jfile=self.dir/'journal.json'
 def _check_stable(self):
  if self.system.policy(self.profile)!=self.p['system_policy']:refuse('HOST_IDENTITY_SYSTEM_POLICY_MISMATCH')
  if self.p['capsule_sha256']!=capsule_hash() or self.system.binding(self.p['inputs']['root'])!=self.p['binding']:refuse('HOST_IDENTITY_MACHINE_MISMATCH')
  for f,h in {**self.p['inputs']['sources'],**self.p['inputs']['preserved']}.items():
   if digest(file_bytes(f,self.owner))!=h:refuse('HOST_IDENTITY_SOURCE_MISMATCH')
 def _journal(self):return decode(file_bytes(self.jfile))
 def _save(self,j,phase):
  j['phase']=phase;j.setdefault('events',[]).append({'phase':phase,'at':datetime.datetime.now(datetime.timezone.utc).isoformat()});record(self.jfile,j);_phase_hook(phase)
 def _mkdir(self,p):
  p.mkdir(mode=0o700,exist_ok=True);safe_path(p)
  if stat.S_IMODE(p.stat().st_mode)!=0o700:refuse('HOST_IDENTITY_STATE_UNSAFE')
 def _newfiles(self):return adapter(self.profile).newfiles(self)

 def _write(self,j,n):
  f=j['new'][n];b=file_bytes(f['path'],self.owner,True);cur=digest(b) if b is not None else None;old=self.p['inputs']['files'].get(n,{}).get('snapshot',{}).get('sha256')
  if cur==f['sha256']:return
  if cur!=old:refuse('HOST_IDENTITY_INPUT_DIVERGED')
  atomic(f['path'],base64.b64decode(f['bytes']),f['uid'],f['gid'],f['mode'],f['xattrs']);_phase_hook('write:'+n)
 def _verify_files(self,j,new=True):
  expected=j['new'] if new else self.p['inputs']['files']
  for n,f in expected.items():
   if not new:f={'path':f['path'],**f['snapshot']}
   b=file_bytes(f['path'],self.owner,True)
   if (digest(b) if b is not None else None)!=f['sha256'] or not metadata_matches(f['path'],f):refuse('HOST_IDENTITY_INPUT_DIVERGED')
 def _barrier(self,j,create=False):
  f=Path(self.p['inputs']['state'])/'professional-maintenance-pending';expected=canonical({'id':self.p['operation_id']});b=file_bytes(f,self.owner,True)
  if b is not None and b!=expected:refuse('HOST_IDENTITY_MAINTENANCE_PENDING')
  if create and b is None:atomic(f,expected,self.profile['uid'],self.profile['gid']);_phase_hook('write:barrier')
  return f
 @contextlib.contextmanager
 def _locks(self):
  with contextlib.ExitStack() as stack:
   stack.enter_context(held_lock(self.base/'migration.lock'))
   for file,uid,gid in adapter(self.profile).locks(self.p):stack.enter_context(held_lock(file,uid,gid))
   yield
 def apply(self,fd,approval_hash):
  with self._locks():
   self._check_stable();a=authority(fd,approval_hash,'apply',self.p)
   self._mkdir(self.base/'consumed');self._mkdir(self.base/'operations');token=self.base/'consumed'/a['approval_id']
   if token.exists():refuse('HOST_IDENTITY_APPROVAL_CONSUMED')
   if self.jfile.exists():refuse('HOST_IDENTITY_OPERATION_EXISTS')
   self._verify_original();self._mkdir(self.dir)
   j={'contract':VERSION,'operation_id':self.p['operation_id'],'plan_sha256':digest(canonical(self.p)),'approval_id':a['approval_id'],'approval_sha256':approval_hash,'phase':'approved','new':self._newfiles()}
   record(self.dir/'plan.json',self.p);self._save(j,'allocated')
   record(token,{'operation_id':self.p['operation_id'],'plan_sha256':j['plan_sha256'],'status':'reserved'});self._save(j,'approved')
   return self._forward(j)
 def _verify_original(self):
  if self.system.hostname()!=self.p['initial_hostname']:refuse('HOST_IDENTITY_AUTHORITY_STALE')
  for f in self.p['inputs']['files'].values():
   b=file_bytes(f['path'],self.owner,True)
   if (digest(b) if b is not None else None)!=f['snapshot']['sha256'] or not metadata_matches(f['path'],f['snapshot']):refuse('HOST_IDENTITY_AUTHORITY_STALE')
  if digest(file_bytes(self.p['inputs']['receipt_path'],self.owner))!=self.p['inputs']['receipt_sha256']:refuse('HOST_IDENTITY_APPROVAL_MISMATCH')
  self._barrier({},False)
 def _forward(self,j):
  if j['phase']=='completed':
   self._verify_files(j)
   if self.system.hostname()!=self.p['to']:refuse('HOST_IDENTITY_HOSTNAME_DIVERGED')
   return self.result(j)
  if j['phase']=='allocated':
   token=self.base/'consumed'/j['approval_id'];existing=decode(file_bytes(token)) if token.exists() else None
   expected={'operation_id':j['operation_id'],'plan_sha256':j['plan_sha256'],'status':'reserved'}
   if existing is not None and existing!=expected:refuse('HOST_IDENTITY_APPROVAL_CONSUMED')
   if existing is None:record(token,expected)
   self._save(j,'approved')
  if j['phase'] in ['rolled-back','rolling-back']:refuse('HOST_IDENTITY_ALREADY_ROLLED_BACK')
  if j['phase']=='approved':self._barrier(j,True);self._save(j,'fenced')
  phases=[('fenced','successor'),('successor','cloud'),('cloud','hosts'),('hosts','hostname')]
  for phase,n in phases:
   if j['phase']==phase:self._write(j,n);self._save(j,n)
  if j['phase']=='hostname':
   if self.system.hostname() not in [self.p['initial_hostname'],self.p['to']]:refuse('HOST_IDENTITY_HOSTNAME_DIVERGED')
   self.system.set_hostname(self.p['to']);_phase_hook('write:runtime-hostname');self._save(j,'runtime-hostname')
  for phase,n in [('runtime-hostname','candidate'),('candidate','prepared'),('prepared','configuration')]:
   if j['phase']==phase:self._write(j,n);self._save(j,n)
  if j['phase']=='configuration':
   self._verify_files(j);self._check_stable();self.system.preflight(self.profile,self.p['operation_id']);self._save(j,'verified')
  if j['phase']=='verified':
   f=self._barrier(j);f.unlink(missing_ok=True);fsync_dir(f.parent);_phase_hook('write:barrier-released');self._save(j,'barrier-released')
  if j['phase']=='barrier-released':
   record(self.base/'consumed'/j['approval_id'],{'operation_id':j['operation_id'],'plan_sha256':j['plan_sha256'],'status':'consumed'});self._save(j,'completed')
  return self.result(j)
 def reconcile(self,fd,approval_hash):
  with self._locks():
   self._check_stable();j=self._journal()
   if 'rollback' in j:
    rb=j['rollback'];basejournal={'_expected_digest':rb['journal_sha256']}
    a=authority(fd,approval_hash,'rollback',self.p,basejournal)
    if a['approval_id']!=rb['approval_id'] or approval_hash!=rb['approval_sha256']:refuse('HOST_IDENTITY_AUTHORITY_SCOPE')
    if j['phase']=='rolled-back':return self.result(j)
    return self._rollback_steps(j)
   a=authority(fd,approval_hash,'apply',self.p)
   if a['approval_id']!=j['approval_id'] or approval_hash!=j['approval_sha256'] or j['plan_sha256']!=digest(canonical(self.p)):refuse('HOST_IDENTITY_AUTHORITY_SCOPE')
   return self._forward(j)
 def rollback(self,fd,approval_hash):
  with self._locks():
   self._check_stable();j=self._journal()
   a=authority(fd,approval_hash,'rollback',self.p,j)
   token=self.base/'consumed'/a['approval_id']
   if token.exists():refuse('HOST_IDENTITY_APPROVAL_CONSUMED')
   previous=j.get('rollback');restored=previous['restored'] if previous else []
   if previous:
    oldtoken=self.base/'consumed'/previous['approval_id']
    if oldtoken.exists():
     value=decode(file_bytes(oldtoken));record(oldtoken,{**value,'status':'consumed'})
    j.setdefault('superseded_rollback_approvals',[]).append({'approval_id':previous['approval_id'],'approval_sha256':previous['approval_sha256']})
   # Bind renewal to the journal as presented for independent administrative review.
   jhash=a['journal_sha256']
   j['rollback']={'approval_id':a['approval_id'],'approval_sha256':approval_hash,'journal_sha256':jhash,'restored':restored}
   self._save(j,'rollback-authorized');return self._rollback_steps(j)
 def _rollback_steps(self,j):
  rb=j['rollback'];token=self.base/'consumed'/rb['approval_id']
  expected={'operation_id':j['operation_id'],'action':'rollback','status':'reserved'}
  if token.exists():
   value=decode(file_bytes(token))
   if value not in [expected,{**expected,'status':'consumed'}]:refuse('HOST_IDENTITY_APPROVAL_CONSUMED')
  if not token.exists():record(token,expected)
  self._barrier(j,True)
  for n in ['configuration','prepared','candidate','cloud','hosts','hostname']:
   f=self.p['inputs']['files'][n];s=f['snapshot'];cur=file_bytes(f['path'],self.owner,True);curhash=digest(cur) if cur is not None else None
   if curhash not in [s['sha256'],j['new'][n]['sha256']]:refuse('HOST_IDENTITY_INPUT_DIVERGED')
   if n not in rb['restored']:
    if s['exists']:atomic(f['path'],base64.b64decode(s['bytes']),s['uid'],s['gid'],s['mode'],s['xattrs'])
    elif cur is not None:Path(f['path']).unlink();fsync_dir(Path(f['path']).parent)
    _phase_hook('restore:'+n);rb['restored'].append(n);self._save(j,'rollback-'+n)
  self.system.set_hostname(self.p['initial_hostname']);_phase_hook('restore:runtime-hostname');self._save(j,'rollback-runtime-hostname');self._verify_files(j,False)
  f=self._barrier(j);f.unlink(missing_ok=True);fsync_dir(f.parent)
  record(token,{'operation_id':j['operation_id'],'action':'rollback','status':'consumed'})
  record(self.base/'consumed'/j['approval_id'],{'operation_id':j['operation_id'],'plan_sha256':j['plan_sha256'],'status':'consumed'})
  self._save(j,'rolled-back');return self.result(j)
 def result(self,j):return {'ok':True,'contract':VERSION,'operation_id':j['operation_id'],'phase':j['phase'],'from':self.p['from'],'to':self.p['to'],'servicesRestarted':False}
