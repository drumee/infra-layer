#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Restore one received production snapshot inside the disconnected owned VM."""
import datetime,hashlib,json,os,pathlib,re,subprocess,tarfile,uuid
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert str(R)=='/root/artifacts/infra-layer/MAIL-07C-R/production-restore-20261228-01'
assert os.getuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
W=R/'work';W.mkdir(mode=0o700,exist_ok=True);attempt=uuid.uuid4().hex
def sha(b):return hashlib.sha256(b).hexdigest()
def run(n,a):
 p=subprocess.run(a,capture_output=True,timeout=300);(R/'evidence'/(n+'-'+attempt+'.stdout')).write_bytes(p.stdout);(R/'evidence'/(n+'-'+attempt+'.stderr')).write_bytes(p.stderr)
 if p.returncode:raise RuntimeError('ISOLATED_RESTORE_COMMAND_FAILED '+n)
 return p.stdout
receipt=json.loads((W/'transfer.json').read_text());archive=W/'selected.tar.gz';assert sha(archive.read_bytes())==receipt['selected_sha256'];ident=receipt['selected_id'];assert re.fullmatch('[a-f0-9-]{36}',ident)
with tarfile.open(archive) as a:
 for m in a.getmembers():
  p=pathlib.PurePosixPath(m.name);assert not p.is_absolute() and '..' not in p.parts and (m.isfile() or m.isdir())
  assert m.name=='owner.json' or m.name=='metadata/'+ident+'.json' or p.parts[:2]==('data',ident)
sealed=W/('sealed-'+attempt);sealed.mkdir(mode=0o700);run('extract',['tar','--numeric-owner','--acls','--xattrs','-xzf',str(archive),'-C',str(sealed)])
meta=json.loads((sealed/'metadata'/(ident+'.json')).read_text());snapshot=sealed/'data'/ident
for n,x in meta['files'].items():
 p=snapshot/n;s=p.stat();assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==x['sha256'] and s.st_uid==x['uid'] and s.st_gid==x['gid'] and s.st_mode&0o7777==x['mode']
 if 'internaldate_mtime_ns' in x:assert s.st_mtime_ns==int(x['internaldate_mtime_ns'])
live=W/('restore-'+attempt);live.mkdir(mode=0o700);os.chmod(live,0o755)
run('copy-source',['cp','-a',str(snapshot),str(live/'source')]);(live/'target').mkdir(mode=0o700);os.chown(live/'target',5000,5000);(live/'home').mkdir(mode=0o700);os.chown(live/'home',5000,5000)
conf='''dovecot_config_version = 2.4.1
dovecot_storage_version = 2.4.1
base_dir = /run/dovecot
state_dir = /run/dovecot-state
protocols =
log_path = /dev/stderr
ssl = no
mail_driver = maildir
mail_home = /restore/home
mail_path = /restore/target
mailbox_list_index = no
mail_fsync = always
maildir_copy_with_hardlinks = no
namespace inbox {
 inbox = yes
 separator = /
}
'''
(live/'restore.conf').write_text(conf);os.chmod(live/'restore.conf',0o644)
containers=json.loads(subprocess.check_output(['docker','inspect',*subprocess.check_output(['docker','ps','-q','--filter','label=com.docker.compose.service=dovecot']).decode().split()]));assert len(containers)==1;image=containers[0]['Image']
before={x['Id']:(x['Image'],x['State']['StartedAt']) for x in json.loads(subprocess.check_output(['docker','inspect',*subprocess.check_output(['docker','ps','-q']).decode().split()]))}
base=['docker','run','--rm','--network','none','--read-only','--user','5000:5000','--env','USER=restorer','--env','HOME=/restore/home','--cap-drop','ALL','--security-opt','no-new-privileges','--memory','268435456','--cpus','1','--pids-limit','64','--tmpfs','/run:rw,nosuid,nodev,mode=1777','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777','--mount','type=bind,source='+str(live)+',target=/restore','--entrypoint','doveadm',image,'-c','/restore/restore.conf']
run('actual-dsync-selective-restore',base+['backup','--no-userdb-lookup','-R','maildir:/restore/source'])
def messages(root):
 out=[]
 for p in root.rglob('*'):
  if p.is_file() and p.parent.name in ['cur','new']:
   out.append((str(p.parent.parent.relative_to(root)),sha(p.read_bytes()),p.stat().st_mtime_ns,p.name.split(':2,',1)[1] if ':2,' in p.name else ''))
 return sorted(out)
expected=messages(snapshot);actual=messages(live/'target');assert expected and actual==expected
after={x['Id']:(x['Image'],x['State']['StartedAt']) for x in json.loads(subprocess.check_output(['docker','inspect',*before]))};assert before==after
result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ciphertext_sha256':receipt['ciphertext_sha256'],'selected_sha256':receipt['selected_sha256'],'selected_snapshot':ident,'sealed_file_integrity':True,'sealed_file_owners_modes_mtimes':True,'actual_dovecot_dsync_restore':True,'messages':len(actual),'folders_bytes_flags_internaldates_match':True,'network':'none','public_ports':False,'existing_vm_containers_preserved':True,'production_modified':False,'image':image}
(R/'evidence/selective-restore.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
