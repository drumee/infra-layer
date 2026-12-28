#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""R5A read-only audit; only writes into the protected preparation artifact run."""
import datetime,hashlib,inspect,json,os,pathlib,re,shutil,stat,subprocess,sys,tarfile
from unittest.mock import patch
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01');assert os.getuid()==0 and os.uname().nodename=='oxymot-fr'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return pathlib.Path(p).read_bytes()
def write(n,v):
 p=R/n;p.parent.mkdir(mode=0o700,parents=True,exist_ok=True);p.write_bytes(v if isinstance(v,bytes) else json.dumps(v,indent=2).encode()+b'\n');p.chmod(0o600)
def cmd(label,args,ok=True):
 p=subprocess.run(args,capture_output=True,timeout=90);write('evidence/'+label+'.stdout',p.stdout);write('evidence/'+label+'.stderr',p.stderr)
 if ok and p.returncode:raise RuntimeError('PREFLIGHT_COMMAND_FAILED '+label)
 return p
cfg=json.loads(read('/srv/infra-mail-pilot/config.json'));root=pathlib.Path(cfg['service']['deployment']['root']);producer=pathlib.Path('/opt/infra-mail-pilot/debian/profiles/mail');op=root/'durable/operator-state';prepared=json.loads(read(op/'prepared.json'));receiptpath=pathlib.Path(cfg['professional_activation']['file']);receipt=json.loads(read(receiptpath));expected=json.loads(read(R/'inputs/expected.json'))
summary={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'R5A preparation only; no migration/grant/wrapper installation','checks':{},'blockers':[]}
def check(k,v):summary['checks'][k]=bool(v);write('evidence/preflight.json',summary)
for label,base in [('sdk',producer/'.cache/consumer/node_modules/@drumee/infra-layer'),('debian',pathlib.Path('/opt/infra-mail-pilot/debian'))]:
 bad=[]
 for n,h in expected[label].items():
  p=base/n
  if not p.is_file() or p.is_symlink() or sha(read(p))!=h:bad.append(n)
 summary[label]={'files_checked':len(expected[label]),'mismatches':bad};check(label+'_unchanged',not bad)
actualsdk={str(p.relative_to(producer/'.cache/consumer/node_modules/@drumee/infra-layer')) for p in (producer/'.cache/consumer/node_modules/@drumee/infra-layer').rglob('*') if p.is_file()};check('sdk_exact_inventory',actualsdk==set(expected['sdk']))
check('authorized_archive',sha(read(R/'inputs/authorized.tar.gz'))=='71d98b6f4e2e40270bf006668317e9f9377eeb14cd1d17b79c70d9daebefadc9')
versions={x:cmd(x+'-version',args).stdout.decode().strip() for x,args in [('docker',['docker','version','--format','{{.Server.Version}}']),('node',['node','--version'])]};summary['versions']=versions
mount=json.loads(cmd('root-mount',['findmnt','-J','-T',str(root),'-o','UUID,FSTYPE,OPTIONS,SOURCE']).stdout)['filesystems'][0];s=root.stat()
check('original_binding',receipt['machine_id']==read('/etc/machine-id').decode().strip() and receipt['docker_version']==versions['docker'] and receipt['root_dev']==s.st_dev and receipt['root_ino']==s.st_ino)
check('original_receipt',sha(read(receiptpath))==cfg['professional_activation']['sha256'] and receipt==prepared['professional_activation'] and receipt['target_hostname']=='vps-c5f4cd75')
check('original_receipt_protected',receiptpath.stat().st_uid in (0,cfg['service']['deployment']['owner_uid']) and not receiptpath.stat().st_mode&0o222 and receiptpath.stat().st_nlink==1)
check('root_qualified_storage',mount['fstype']=='ext4' and 'ro' not in mount['options'].split(',') and root.stat().st_uid==cfg['service']['deployment']['owner_uid'] and stat.S_IMODE(root.stat().st_mode)==0o700)
anchors={k:sha(read(p).decode().strip().lower().encode()) for k,p in [('machine_id_sha256','/etc/machine-id'),('provider_id_sha256','/var/lib/cloud/data/instance-id'),('dmi_uuid_sha256','/sys/class/dmi/id/product_uuid')]};anchors['filesystem_uuid_sha256']=sha(mount['uuid'].encode());summary['continuity']=anchors
check('corroborating_anchors',anchors['provider_id_sha256']==anchors['dmi_uuid_sha256']=='0288c1aca7603bf8fd3cc458aeb4cbe4cc9dda9303d0c6f4b5b0711015c5a947' and anchors['filesystem_uuid_sha256']=='fa73b8ca9dc1c8ba33a10fb59f2cec8c6619dabe03a9de6f2fcaef977c30e48c')
ns=cmd('nss-target',['getent','hosts','oxymot-fr'],False);check('nss_target',ns.returncode==0 and bool(ns.stdout.strip()));summary['hostname']={'effective':os.uname().nodename,'static':read('/etc/hostname').decode().strip(),'authorized':receipt['target_hostname']}
# Reuse the installed cloud-init merger, including cached datasource, user/vendor,
# kernel/runtime config and service-supplied configuration. No module is run.
from cloudinit import helpers,stages,sources,util
import yaml
init=stages.Init();init.read_cfg();paths=init.paths;dsfile=pathlib.Path(paths.get_ipath_cur('obj_pkl'));ds=sources.pkl_load(str(dsfile));assert ds is not None
sourcepaths=[pathlib.Path('/etc/cloud/cloud.cfg'),*sorted(pathlib.Path('/etc/cloud/cloud.cfg.d').glob('*.cfg')),dsfile]
for key in ['cloud_config','vendor_cloud_config','vendor2_cloud_config']:
 p=paths.get_ipath_cur(key)
 if p and pathlib.Path(p).is_file():sourcepaths.append(pathlib.Path(p))
sourcepaths += [p for p in [pathlib.Path(paths.run_dir)/'cloud.cfg'] if p.is_file()]
cloudbefore={str(p):sha(read(p)) for p in sourcepaths}
selected=lambda c:{k:c.get(k,'<absent>') for k in ['preserve_hostname','manage_etc_hosts','hostname','fqdn']}
summary['cloud_sources']=[{'label':str(p) if '/instances/' not in str(p) else 'instance/'+p.name,'sha256':cloudbefore[str(p)],'directives':selected(util.read_conf(str(p))) if p.suffix in ('.cfg','.txt') else {}} for p in sourcepaths]
write('evidence/cloud-merger-implementation.txt',(inspect.getsource(helpers.ConfigMerger)+inspect.getsource(stages.fetch_base_config)).encode())
extra=[];envfiles=[];unitcontexts={}
for unit in ['cloud-init-main.service','cloud-init-local.service','cloud-init-network.service','cloud-init.service','cloud-config.service','cloud-final.service']:
 p=subprocess.run(['systemctl','show',unit,'-p','LoadState','-p','ExecStart','-p','Environment','-p','EnvironmentFiles'],capture_output=True,timeout=20);kv=dict(line.split('=',1) for line in p.stdout.decode().splitlines() if '=' in line)
 unitcontexts[unit]={'loaded':kv.get('LoadState'),'extra_file_argument':bool(re.search(r'(?:--file(?:=|\s)|\s-f\s)',kv.get('ExecStart',''))),'cloud_cfg_environment':bool(re.search(r'\bCLOUD_CFG=',kv.get('Environment',''))),'environment_files':kv.get('EnvironmentFiles','')}
 if unitcontexts[unit]['extra_file_argument'] or unitcontexts[unit]['cloud_cfg_environment'] or unitcontexts[unit]['environment_files']:summary['blockers'].append('CLOUD_SERVICE_EXTRA_CONFIGURATION_REQUIRES_REVIEW:'+unit)
summary['cloud_unit_contexts']=unitcontexts
shadow=R/'work/cloud-shadow';shadow.mkdir(mode=0o700);conf=shadow/'cloud.cfg';confd=shadow/'cloud.cfg.d';confd.mkdir(mode=0o700)
main=util.read_conf('/etc/cloud/cloud.cfg');actualdir=main.get('conf_d','/etc/cloud/cloud.cfg.d');check('cloud_expected_config_directory',actualdir=='/etc/cloud/cloud.cfg.d')
for p in pathlib.Path(actualdir).glob('*.cfg'):write('work/cloud-shadow/cloud.cfg.d/'+p.name,read(p))
main['conf_d']=str(confd);write('work/cloud-shadow/cloud.cfg',yaml.safe_dump(main).encode());write('work/cloud-shadow/cloud.cfg.d/99-drumee-host-identity.cfg',b'# Managed by drumee.host-identity/1\npreserve_hostname: true\n')
orig_reader=util.read_conf_with_confd
with patch.object(util,'read_conf_with_confd',side_effect=lambda f,**kw:orig_reader(str(conf) if str(f)=='/etc/cloud/cloud.cfg' else f,**kw)):
 proposedbase=stages.fetch_base_config(paths.run_dir,instance_data_file=paths.get_runpath('instance_data_sensitive'))
current=helpers.ConfigMerger(paths=paths,datasource=ds,base_cfg=stages.fetch_base_config(paths.run_dir,instance_data_file=paths.get_runpath('instance_data_sensitive'))).cfg
future=helpers.ConfigMerger(paths=paths,datasource=ds,base_cfg=proposedbase).cfg
summary['cloud']={'current':selected(current),'prospective':selected(future),'cached_previous_hostname':read('/var/lib/cloud/data/previous-hostname').decode().strip(),'datasource_class':type(ds).__name__,'no_modules_run':True,'live_configuration_unchanged':cloudbefore=={str(p):sha(read(p)) for p in sourcepaths}}
check('cloud_prospective_preservation',future.get('preserve_hostname') is True);check('cloud_inputs_unchanged',summary['cloud']['live_configuration_unchanged']);check('cloud_target_unmanaged_conflict_absent',not pathlib.Path('/etc/cloud/cloud.cfg.d/99-drumee-host-identity.cfg').exists())
# State/journal storage is inspected before creating its dedicated directory.
for label,path in [('artifact',R),('state-parent',pathlib.Path('/var/lib'))]:
 m=json.loads(cmd(label+'-mount',['findmnt','-J','-T',str(path),'-o','UUID,FSTYPE,OPTIONS']).stdout)['filesystems'][0];st=os.statvfs(path);summary[label+'_storage']={'filesystem':m['fstype'],'uuid_sha256':sha(m['uuid'].encode()),'available_bytes':st.f_bavail*st.f_frsize,'available_inodes':st.f_favail,'writable':'ro' not in m['options'].split(',')};check(label+'_persistent_storage',m['fstype']=='ext4' and 'ro' not in m['options'].split(',') and st.f_bavail*st.f_frsize>1073741824 and st.f_favail>10000)
units=['infra-mail-pilot.service','infra-mail-pilot-firewall.service','infra-mail-pilot-backup.service','infra-mail-pilot-backup.timer','infra-mail-pilot-monitor.service','infra-mail-pilot-monitor.timer','infra-mail-production-backup-alert.service','oxymot-v2-pull.service']
props=['Id','ActiveState','SubState','Result','ExecMainStatus','LastTriggerUSec','NextElapseUSecRealtime','After','Before','Requires','Wants','BindsTo','PartOf','OnFailure','FragmentPath','DropInPaths']
summary['units']={}
for u in units:
 p=cmd('unit-'+u,['systemctl','show',u,*['--property='+v for v in props]]);summary['units'][u]=dict(line.split('=',1) for line in p.stdout.decode().splitlines() if '=' in line)
check('data_plane_unit_active',summary['units']['infra-mail-pilot.service']['ActiveState']=='active')
cmd('active-services',['systemctl','list-units','--type=service','--state=running','--no-pager','--plain']);cmd('failed-units',['systemctl','--failed','--no-pager','--plain']);cmd('listening-sockets',['ss','-lntup'])
ids=cmd('container-ids',['docker','ps','-aq']).stdout.decode().split();containers=json.loads(subprocess.check_output(['docker','inspect',*ids]));publiccontainers=[];mail=[]
for c in containers:
 row={'name':c['Name'],'id':c['Id'],'image':c['Image'],'running':c['State']['Running'],'started_at':c['State']['StartedAt'],'health':c['State'].get('Health',{}).get('Status'),'project':c['Config'].get('Labels',{}).get('com.docker.compose.project')};publiccontainers.append(row)
 if row['project']==prepared['project']:mail.append(row)
write('evidence/container-baseline.json',publiccontainers);summary['mail_containers']=mail;check('six_mail_roles_healthy',len(mail)==6 and all(c['running'] and c['health'] in (None,'healthy') for c in mail))
queue=cmd('postfix-queue',['docker','exec',prepared['project']+'-postfix-1','postqueue','-c','/config','-j']).stdout;summary['queue']={'count':len(queue.splitlines()),'sha256':sha(queue)}
summary['storage_identities']=prepared.get('storage');summary['backup_storage_identity']=prepared.get('backup_storage');summary['mail_data']={}
for name in ['mailboxes','spool']:
 p=root/'durable'/name;st=p.stat();summary['mail_data'][name]={'dev':st.st_dev,'ino':st.st_ino,'uid':st.st_uid,'gid':st.st_gid,'mode':oct(stat.S_IMODE(st.st_mode))}
# Public identity and secret source *fingerprints*, never key/message contents.
summary['smtp_public_identity']={k:cfg['service'].get(k) for k in ['hostname','domains'] if k in cfg['service']};summary['transport']={k:prepared.get(k) for k in ['revision','transport_digest','project','hostname']};summary['registry_sha256']=sha(read(root/'durable/registry/public/current.json'))
summary['secret_source_fingerprints']=[{'ref':s['ref'],'file':s['file'],'sha256':sha(read(s['file'])),'uid':pathlib.Path(s['file']).stat().st_uid,'mode':oct(stat.S_IMODE(pathlib.Path(s['file']).stat().st_mode))} for s in cfg['secret_sources']]
cert=next(s['file'] for s in cfg['secret_sources'] if s['ref']=='secret:mail-tls/certificate');cmd('public-certificate',['openssl','x509','-in',cert,'-noout','-subject','-issuer','-dates','-fingerprint','-sha256','-ext','subjectAltName'])
summary['wrapper_sha256']={name:sha(read('/usr/local/sbin/infra-mail-pilot-'+name)) for name in ['backup','monitor']};check('wrapper_preimage_exact',summary['wrapper_sha256']['backup']=='0a89947ae8e51857911f45ac6507f79db37a5d236d59d0cabc2020e3cd7a9073');check('monitor_unchanged',summary['wrapper_sha256']['monitor']=='87f32a4b10a972995daa50371323b1c4b2269bdecac2a5560ec797a1f5a9dbfb')
# Preserve failure evidence, with no reset-failed/start/stop/timer changes.
for kind in ['backup','monitor']:
 p=cmd('journal-'+kind,['journalctl','-u','infra-mail-pilot-'+kind+'.service','--since','2026-12-27','--no-pager','-o','json']);lines=[]
 for line in p.stdout.splitlines():
  v=json.loads(line);msg=v.get('MESSAGE','')
  if msg.startswith('{'):
   try:x=json.loads(msg);lines.append({k:x.get(k) for k in ['at','critical','warnings','pilot_only_stop']})
   except ValueError:pass
  elif 'backup command failed: node' in msg:lines.append({'us':v.get('__REALTIME_TIMESTAMP'),'error':'backup command failed: node'})
 summary[kind+'_retained_failures']=lines[-10:]
for k,v in summary['checks'].items():
 if not v:summary['blockers'].append(k)
write('evidence/preflight.json',summary);print(json.dumps({'at':summary['at'],'checks':summary['checks'],'blockers':summary['blockers'],'sdk':summary['sdk'],'debian':summary['debian'],'cloud':summary['cloud'],'queue_count':summary['queue']['count'],'protected_evidence':str(R/'evidence/preflight.json')},indent=2))
if summary['blockers']:raise SystemExit(2)
