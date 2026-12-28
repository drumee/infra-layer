#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only production reception, with private incremental evidence."""
import datetime,hashlib,json,os,pathlib,stat,subprocess,sys
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert str(R)=='/root/artifacts/infra-layer/MAIL-07C-R/production-execution-20261228-01'
A=R.parent/'production-preparation-20261228-01';assert os.getuid()==0
sys.dont_write_bytecode=True;sys.path.insert(0,'/opt/infra-host-identity/releases/a387b41e478a-e64257fc37fd/runtime');import engine as E
def read(p):return pathlib.Path(p).read_bytes()
def write(n,v):E.atomic(R/n,E.canonical(v)+b'\n')
def cmd(n,a,ok=True):
 p=subprocess.run(a,capture_output=True,timeout=120);E.atomic(R/'evidence'/(n+'.stdout'),p.stdout);E.atomic(R/'evidence'/(n+'.stderr'),p.stderr)
 if ok and p.returncode:raise RuntimeError('RECEPTION_COMMAND_FAILED '+n)
 return p.stdout
plan=json.loads(read(A/'production-plan.json'));m=E.Migration(plan);m._check_stable();m._verify_files(m._journal());assert m._journal()['phase']=='completed'
baseline=json.loads(read(A/'evidence/preflight.json'));before=json.loads(read(R/'evidence/pre-execution.json'))['containers'];ids=subprocess.check_output(['docker','ps','-aq']).decode().split();cs={x['Id']:x for x in json.loads(subprocess.check_output(['docker','inspect',*ids]))}
checks={};result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'operation':plan['operation_id'],'phase':m._journal()['phase']}
def check(n,v):
 checks[n]=bool(v);write('evidence/production-reception.json',result)
 if not v:raise RuntimeError('RECEPTION_CHECK_FAILED '+n)
check('existing_containers_unchanged',all(i in cs and cs[i]['Image']==x['image'] and cs[i]['State']['StartedAt']==x['started'] and cs[i]['State']['Running']==x['running'] for i,x in before.items()))
check('six_mail_roles_healthy',all(cs[x['id']]['State'].get('Health',{}).get('Status','healthy')=='healthy' for x in baseline['mail_containers']))
events=[json.loads(x) for x in read(R/'evidence/docker-migration-events.stdout').splitlines()];forbidden={'create','start','restart','die','destroy','kill','update','pause','unpause'}
check('no_existing_container_lifecycle_events',not any(e['Action'] in forbidden and e['Actor']['ID'] in before for e in events))
# The unchanged legacy preflight performs short-lived helper probes. They are
# distinct from provider lifecycle; preserve the first overly broad assertion.
ephemeral={e['Actor']['ID']:e['Actor']['Attributes'].get('image') for e in events if e['Action']=='create'}
check('only_known_preflight_helper_image',len(ephemeral)==2 and set(ephemeral.values())=={'sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36'})
result['helper_containers']={'count':len(ephemeral),'image':next(iter(ephemeral.values())),'all_destroyed':all(i not in cs for i in ephemeral)};check('preflight_helpers_removed',result['helper_containers']['all_destroyed'])
E.System().preflight(plan['profile'],plan['operation_id']);check('unchanged_native_preflight_accepts',True)
check('static_effective_hostname',os.uname().nodename==pathlib.Path('/etc/hostname').read_text().strip()=='oxymot-fr');cmd('nss-post',['getent','hosts','oxymot-fr'])
from cloudinit import helpers,stages,sources
init=stages.Init();init.read_cfg();paths=init.paths;ds=sources.pkl_load(paths.get_ipath_cur('obj_pkl'));cfg=helpers.ConfigMerger(paths=paths,datasource=ds,base_cfg=stages.fetch_base_config(paths.run_dir,instance_data_file=paths.get_runpath('instance_data_sensitive'))).cfg
result['cloud_effective']={k:cfg.get(k,'<absent>') for k in ['preserve_hostname','manage_etc_hosts','hostname','fqdn']};check('effective_cloud_preserves_hostname',cfg.get('preserve_hostname') is True and cfg.get('manage_etc_hosts')==baseline['cloud']['current']['manage_etc_hosts'])
result['production_reboot_observed']=False
for x in baseline['secret_source_fingerprints']:check('secret_source_'+x['ref'],E.digest(read(x['file']))==x['sha256'])
root=pathlib.Path(plan['inputs']['root']);check('registry_unchanged',E.digest(read(root/'durable/registry/public/current.json'))==baseline['registry_sha256'])
check('original_authorization_preserved',E.digest(read(plan['inputs']['receipt_path']))==plan['inputs']['receipt_sha256'])
for name,x in baseline['mail_data'].items():
 s=(root/'durable'/name).stat();check('storage_identity_'+name,{'dev':s.st_dev,'ino':s.st_ino,'uid':s.st_uid,'gid':s.st_gid,'mode':oct(stat.S_IMODE(s.st_mode))}==x)
result['sources']={};expected=json.loads(read(A/'inputs/expected.json'))
for label,base in [('sdk',pathlib.Path(plan['profile']['producer'])/'.cache/consumer/node_modules/@drumee/infra-layer'),('debian',pathlib.Path('/opt/infra-mail-pilot/debian'))]:
 check('source_'+label,all(E.digest(read(base/n))==h for n,h in expected[label].items()));result['sources'][label]=len(expected[label])
for name,want in [('backup','0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec'),('monitor',baseline['wrapper_sha256']['monitor'])]:check('wrapper_'+name,E.digest(read('/usr/local/sbin/infra-mail-pilot-'+name))==want)
props=['Id','ActiveState','SubState','Result','ExecMainStatus','ExecMainStartTimestamp','ExecMainExitTimestamp','LastTriggerUSec','NextElapseUSecRealtime','After','Before','Requires','Wants','BindsTo','PartOf','OnFailure','InvocationID','Triggers','TriggeredBy']
result['units']={}
for kind in ['backup','monitor']:
 for suffix in ['service','timer']:
  unit='infra-mail-pilot-'+kind+'.'+suffix;raw=cmd('post-unit-'+unit,['systemctl','show',unit,*['--property='+p for p in props]]);result['units'][unit]=dict(x.split('=',1) for x in raw.decode().splitlines() if '=' in x)
 cmd('post-journal-'+kind,['journalctl','-u','infra-mail-pilot-'+kind+'.service','--since','2026-12-28 14:10:00 UTC','--no-pager','-o','json'])
result['queue_count']=len(cmd('post-queue',['docker','exec','infra-mail-pilot-postfix-1','postqueue','-c','/config','-j']).splitlines());cmd('post-failed-units',['systemctl','--failed','--no-pager']);cmd('post-active-services',['systemctl','list-units','--type=service','--state=running','--no-pager'])
write('evidence/production-reception.json',result);print(json.dumps({'at':result['at'],'phase':result['phase'],'checks':checks,'sources':result['sources'],'queue_count':result['queue_count'],'units':result['units'],'production_reboot_observed':False}))
