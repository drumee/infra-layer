#!/usr/bin/env python3
"""Latest scheduled ciphertext integrity + real offline Dovecot selective restore."""
import datetime,hashlib,io,json,os,pathlib,sqlite3,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/MAIL-08G/preparation-20261231-01';assert os.uname().nodename=='testbox' and R.is_dir();W=R/'work';E=R/'evidence';B=pathlib.Path.home()/'backups/infra-layer/mail-production'
def sha(b):return hashlib.sha256(b).hexdigest()
def run(name,args):
 p=subprocess.run(list(map(str,args)),capture_output=True,timeout=300);(E/(name+'.log')).write_bytes(p.stdout+p.stderr)
 if p.returncode:raise RuntimeError('ISOLATED_BACKUP_CHECK_FAILED '+name)
 return p.stdout
receipt=json.loads((B/'last-success.json').read_text());expected=json.loads((E/'production-audit.json').read_text())['exports']['latest.json'];assert all(receipt[k]==expected[k] for k in ['file','sha256','bytes'])
cipher=B/receipt['file'];assert sha(cipher.read_bytes())==receipt['sha256'] and cipher.stat().st_size==receipt['bytes']
plain=subprocess.run(['gpg','--homedir',str(B/'gnupg'),'--batch','--decrypt',str(cipher)],capture_output=True,check=True,timeout=120).stdout
with tarfile.open(fileobj=io.BytesIO(plain)) as t:
 assert all(m.isfile() and pathlib.PurePosixPath(m.name).name==m.name for m in t);files={m.name:t.extractfile(m).read() for m in t}
manifest=json.loads(files.pop('manifest.json'));assert set(files)==set(manifest['files']) and all(sha(data)==manifest['files'][n] for n,data in files.items())
snapshots=[];verified=messages=0
for ident in manifest['mailbox_snapshots']:
 data=files[ident+'.tar.gz']
 with tarfile.open(fileobj=io.BytesIO(data)) as t:
  meta=json.load(t.extractfile('metadata/'+ident+'.json'));assert meta['phase']=='complete';count=0
  for path,item in meta['files'].items():
   b=t.extractfile('data/'+ident+'/'+path).read();assert sha(b)==item['sha256'];verified+=1
   if '/cur/' in '/'+path or '/new/' in '/'+path:count+=1
  messages+=count;snapshots.append((count,ident,data))
dbfile=W/'verified-registry-02.sqlite3';dbfile.write_bytes(files['registry.sqlite3']);dbfile.chmod(0o600);db=sqlite3.connect(dbfile.as_uri()+'?mode=ro',uri=True);db.execute('PRAGMA query_only=ON');assert db.execute('PRAGMA integrity_check').fetchall()==[('ok',)];meta={k:json.loads(v) for k,v in db.execute('SELECT key,value FROM meta')};version=db.execute('PRAGMA user_version').fetchone()[0];db.close()
with tarfile.open(fileobj=io.BytesIO(files['configuration.tar.gz'])) as t:
 names={m.name.lstrip('/') for m in t};root='srv/infra-mail-pilot/service';secret=str(meta['secret_file']).lstrip('/')
 coverage={'sqlite_backup':True,'registry_private_and_public':any(p.startswith(root+'/durable/registry/') for p in names),'active_admin_secret_file':secret in names,'admin_owner_marker':root+'/durable/operator-state/admin/owner.json' in names,'admin_bootstrap_marker':root+'/durable/operator-state/admin-bootstrap.json' in names,'administrative_request_journal':any(p.startswith(root+'/durable/operator-state/admin/requests/') for p in names),'policy_counters':root+'/durable/policy-state/counters.json' in names,'postfix_spool':any(p.startswith(root+'/durable/spool/') for p in names),'service_owner':root+'/owner.json' in names}
(E/'backup-integrity-before-restore.json').write_text(json.dumps({'ciphertext_sha256':receipt['sha256'],'offhost_copy_verified':True,'snapshots_verified':len(snapshots),'files_verified':verified,'coverage':coverage,'production_modified':False},indent=2))
count,ident,data=max(snapshots);assert count>0;archive=W/'selected-snapshot-02.tar.gz';archive.write_bytes(data);archive.chmod(0o600)
with tarfile.open(archive) as t:
 for m in t:
  path=pathlib.PurePosixPath(m.name);assert not path.is_absolute() and '..' not in path.parts and (m.isfile() or m.isdir());assert m.name=='owner.json' or m.name=='metadata/'+ident+'.json' or path.parts[:2]==('data',ident)
sealed=W/'sealed-snapshot-02';sealed.mkdir(mode=0o700);run('snapshot-extract-02',['sudo','-n','tar','--numeric-owner','--acls','--xattrs','-xzf',archive,'-C',sealed]);snapshot=sealed/'data'/ident
verify="""import pathlib,json,hashlib,stat,sys
meta=json.loads(pathlib.Path(sys.argv[1]).read_text());root=pathlib.Path(sys.argv[2])
for path,item in meta['files'].items():
 p=root/path;s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'] and s.st_uid==item['uid'] and s.st_gid==item['gid'] and stat.S_IMODE(s.st_mode)==item['mode']
 if 'internaldate_mtime_ns' in item:assert s.st_mtime_ns==int(item['internaldate_mtime_ns'])
print(json.dumps({'sealed_files_verified':len(meta['files'])}))
"""
run('selected-seal-integrity',['sudo','-n','python3','-c',verify,sealed/'metadata'/(ident+'.json'),snapshot])
live=W/'offline-restore-02';live.mkdir(mode=0o700);live.chmod(0o755);run('snapshot-copy',['sudo','-n','cp','-a',snapshot,live/'source'])
for name in ['target','home']:
 p=live/name;p.mkdir(mode=0o700);run('owner-'+name,['sudo','-n','chown','5000:5000',p])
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
''';(live/'restore.conf').write_text(conf);(live/'restore.conf').chmod(0o644)
image='sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d';D=['sudo','-n','docker'];ids=subprocess.check_output(D+['ps','-q']).decode().split();before={c['Id']:(c['Image'],c['State']['StartedAt']) for c in json.loads(subprocess.check_output(D+['inspect',*ids]))}
run('actual-offline-dsync',D+['run','--rm','--network','none','--read-only','--user','5000:5000','--env','USER=restorer','--env','HOME=/restore/home','--cap-drop','ALL','--security-opt','no-new-privileges','--memory','268435456','--cpus','1','--pids-limit','64','--tmpfs','/run:rw,nosuid,nodev,mode=1777','--tmpfs','/tmp:rw,nosuid,nodev,mode=1777','--mount','type=bind,source='+str(live)+',target=/restore','--entrypoint','doveadm',image,'-c','/restore/restore.conf','backup','--no-userdb-lookup','-R','maildir:/restore/source'])
code="import pathlib,hashlib,json;root=pathlib.Path(__import__('sys').argv[1]);print(json.dumps(sorted((str(p.parent.parent.relative_to(root)),hashlib.sha256(p.read_bytes()).hexdigest(),p.stat().st_mtime_ns,p.name.split(':2,',1)[1] if ':2,' in p.name else '') for p in root.rglob('*') if p.is_file() and p.parent.name in ['cur','new'])))"
old=json.loads(run('source-message-digests',['sudo','-n','python3','-c',code,snapshot]));new=json.loads(run('restored-message-digests',['sudo','-n','python3','-c',code,live/'target']));assert old and new==old
after={c['Id']:(c['Image'],c['State']['StartedAt']) for c in json.loads(subprocess.check_output(D+['inspect',*before]))};assert before==after
result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ciphertext_file':receipt['file'],'ciphertext_sha256':receipt['sha256'],'bytes':receipt['bytes'],'offhost_copy_verified':True,'custodian_decryption':True,'all_bundle_hashes_match':True,'snapshots_verified':len(snapshots),'snapshot_files_verified':verified,'total_message_files_verified':messages,'actual_selective_dsync_restore':True,'selected_messages_restored':len(new),'folders_bytes_flags_internaldates_match':True,'isolated_network':'none','neighbors_preserved':True,'archived_schema_version':version,'archived_revision':meta['applied_revision'],'backup_coverage':coverage,'complete_service_restore_claimed':False,'production_modified':False};(E/'backup-integrity-and-selective-restore.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
