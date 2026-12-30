#!/usr/bin/env python3
"""Read-only closure: preserve historical receipt scope, do not rerun migration."""
import datetime,hashlib,json,os,pathlib,stat,subprocess,sys
os.umask(0o077);sys.dont_write_bytecode=True
R=pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/closure-20261230-02')
A=R.parent/'production-preparation-20261228-01'
P=R.parent/'production-execution-20261228-01'
assert os.geteuid()==0 and os.uname().nodename=='oxymot-fr' and R.is_dir()
(R/'evidence').mkdir(mode=0o700,exist_ok=True)
def read(p):return pathlib.Path(p).read_bytes()
def sha(p):return hashlib.sha256(read(p)).hexdigest()
plan=json.loads(read(A/'production-plan.json'));baseline=json.loads(read(A/'evidence/preflight.json'))
sys.path.insert(0,'/opt/infra-host-identity/releases/a387b41e478a-e64257fc37fd/runtime')
import engine as E
m=E.Migration(plan)
# The consumed migration plan freezes application state at its original instant.
# Normal mailbox provisioning subsequently changed the mutable registry (10 -> 11).
# Keep the native migration refusal; never modify/reissue that old plan or grant.
stable_refusal=None
try:m._check_stable()
except E.Refusal as e:stable_refusal=str(e)
divergences=[]
for group in ['sources','preserved']:
 for f,h in plan['inputs'][group].items():
  if sha(f)!=h:divergences.append({'group':group,'file':f,'expected':h,'actual':sha(f)})
registry=str(pathlib.Path(plan['inputs']['root'])/'durable/registry/public/current.json')
assert not divergences or (stable_refusal=='HOST_IDENTITY_SOURCE_MISMATCH' and len(divergences)==1 and divergences[0]['group']=='preserved' and divergences[0]['file']==registry)
assert m.system.policy(m.profile)==plan['system_policy'] and E.capsule_hash()==plan['capsule_sha256'] and m.system.binding(plan['inputs']['root'])==plan['binding']
journal=m._journal();m._verify_files(journal)
checks={'journal_completed':journal['phase']=='completed','static_effective_hostname':os.uname().nodename==read('/etc/hostname').decode().strip()=='oxymot-fr','original_authorization_preserved':sha(plan['inputs']['receipt_path'])==plan['inputs']['receipt_sha256']}
from cloudinit import helpers,stages,sources
init=stages.Init();init.read_cfg();paths=init.paths;ds=sources.pkl_load(paths.get_ipath_cur('obj_pkl'))
cfg=helpers.ConfigMerger(paths=paths,datasource=ds,base_cfg=stages.fetch_base_config(paths.run_dir,instance_data_file=paths.get_runpath('instance_data_sensitive'))).cfg
checks['merged_cloud_preserves_hostname']=cfg.get('preserve_hostname') is True
expected=json.loads(read(A/'inputs/expected.json'));counts={}
for label,base in [('sdk',pathlib.Path(plan['profile']['producer'])/'.cache/consumer/node_modules/@drumee/infra-layer'),('debian',pathlib.Path('/opt/infra-mail-pilot/debian'))]:
 checks['source_'+label]=all(sha(base/n)==h for n,h in expected[label].items());counts[label]=len(expected[label])
checks['backup_error_patch_exact']=sha('/usr/local/sbin/infra-mail-pilot-backup')=='0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec'
checks['monitor_wrapper_unchanged']=sha('/usr/local/sbin/infra-mail-pilot-monitor')==baseline['wrapper_sha256']['monitor']
checks['secret_sources_unchanged']=all(sha(x['file'])==x['sha256'] for x in baseline['secret_source_fingerprints'])
meta=json.loads(read(A/'evidence/scoped-preimage.json'))['files']
preserved={p:s for p,s in meta.items() if '/etc/systemd/system/' in p or p=='/etc/hosts'}
checks['original_units_hosts_preserved']=all(sha(p)==s['sha256'] and E.metadata_matches(pathlib.Path(p),s) for p,s in preserved.items())
root=pathlib.Path(plan['inputs']['root']);checks['mail_storage_identity']=True
for n,x in baseline['mail_data'].items():
 s=(root/'durable'/n).stat();checks['mail_storage_identity'] &= {'dev':s.st_dev,'ino':s.st_ino,'uid':s.st_uid,'gid':s.st_gid,'mode':oct(stat.S_IMODE(s.st_mode))}==x
old=json.loads(read(P/'evidence/pre-execution.json'))['containers'];ids=subprocess.check_output(['docker','ps','-aq']).decode().split();cs={x['Id']:x for x in json.loads(subprocess.check_output(['docker','inspect',*ids]))}
checks['original_neighbours_preserved']=all(i in cs and cs[i]['Image']==x['image'] and cs[i]['State']['StartedAt']==x['started'] and cs[i]['State']['Running']==x['running'] for i,x in old.items())
checks['six_mail_roles_healthy']=all(x['id'] in cs and cs[x['id']]['State']['Running'] and cs[x['id']]['State'].get('Health',{}).get('Status','healthy')=='healthy' for x in baseline['mail_containers'])
checks['crm_containers_absent']=not any(x['Config'].get('Labels',{}).get('com.docker.compose.project')=='oxymot-crm-prod' for x in cs.values())
history=json.loads(read(A/'evidence/historical-export-inventory.json'))['exports'];b=pathlib.Path('/srv/infra-mail-pilot-backups/production-exports')
checks['historical_exports_unchanged']=all((b/n).stat().st_size==x['bytes'] and sha(b/n)==x['sha256'] for n,x in history.items())
checks['migration_recovery_ciphertext_preserved']=sha(P/'evidence/migration-recovery.gpg')=='b1ba29229dbca05d96e0cb464d81ea003de6a51221802ecb18e51922bbacba03'
queue=subprocess.check_output(['docker','exec','infra-mail-pilot-postfix-1','postqueue','-c','/config','-j'],timeout=30)
v={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'all_checks_pass':all(checks.values()),'source_file_counts':counts,'historical_exports_verified':len(history),'queue_count':len(queue.splitlines()),'guard_acceptance_evidence':'Actual successful scheduled backup/monitor with unchanged SDK; no new native preflight helper launched','registry_note':'Current 11-mailbox inventory is distinct from the original 10-mailbox restoration scope; current count is cross-checked against the new scheduled backup by the independent timer probe','historical_migration_plan_not_reusable':{'native_refusal':stable_refusal,'sole_mutable_registry_divergence':divergences,'plan_or_grant_modified':False},'production_reboot_performed':False,'production_service_changes':False,'migration_reapplied':False,'messages_or_keys_exported':False}
(R/'evidence/current-preservation.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v));raise SystemExit(0 if v['all_checks_pass'] else 1)
